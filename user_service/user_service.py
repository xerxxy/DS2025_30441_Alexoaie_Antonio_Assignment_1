from fastapi import FastAPI, HTTPException, status, Depends
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from schemas import User, UserCreate, UserUpdate
import db.crud as crud
from db.database import create_db_tables

app = FastAPI(
    title="User Management Microservice",
    description="Provides CRUD operations for user accounts using PostgreSQL.",
    version="1.0"
)
@app.on_event("startup")
async def on_startup():
    print("Running startup logic...")
    await create_db_tables()
    print("Startup logic complete.")

@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED, tags=["User CRUD"])
async def create_user_endpoint(user: UserCreate, db: AsyncSession = Depends(get_db)):
    if await crud.get_user_by_username(db, user.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    new_user = await crud.create_user(db, user.model_dump())
    return new_user

@app.get("/users", response_model=List[User], tags=["User CRUD"])
async def read_users_endpoint(db: AsyncSession = Depends(get_db)):
    return await crud.get_users(db)

@app.get("/users/{user_id}", response_model=User, tags=["User CRUD"])
async def read_user_endpoint(user_id: int, db: AsyncSession = Depends(get_db)):
    user = await crud.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=User, tags=["User CRUD"])
async def update_user_endpoint(user_id: int, user_update: UserUpdate, db: AsyncSession = Depends(get_db)):
    update_data = user_update.model_dump(exclude_unset=True)
    
    updated_user = await crud.update_user(db, user_id, update_data)
    
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return updated_user

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["User CRUD"])
async def delete_user_endpoint(user_id: int, db: AsyncSession = Depends(get_db)):
    if not await crud.delete_user(db, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return