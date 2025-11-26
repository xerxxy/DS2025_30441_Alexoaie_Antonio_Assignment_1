from fastapi import FastAPI, HTTPException, status, Depends
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db, create_db_tables
from schemas import User, UserCreate, UserUpdate, UUID4
import db.crud as crud
from contextlib import asynccontextmanager
import threading
from listener import start_consuming

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("USER-SERVICE: start")
    await create_db_tables()
    
    t = threading.Thread(target=start_consuming, daemon=True)
    t.start()
    
    print("USER-SERVICE: tables created & listener started")
    yield
    print("USER-SERVICE: stop")

app = FastAPI(
    title="User Management Microservice",
    description="Provides CRUD operations for user accounts.",
    version="1.0",
    lifespan=lifespan,
    docs_url="/api-docs"
)


@app.post(
    "/", response_model=User, status_code=status.HTTP_201_CREATED, tags=["User CRUD"]
)
async def create_user_endpoint(user: UserCreate, db: AsyncSession = Depends(get_db)):
    user_data = user.model_dump()
    new_user = await crud.create_user(db, user_data)
    return new_user


@app.get("/", response_model=List[User], tags=["User CRUD"])
async def read_users_endpoint(db: AsyncSession = Depends(get_db)):
    return await crud.get_users(db)


@app.get("/by-username/{username}", response_model=User, tags=["User CRUD (Internal)"])
async def read_user_by_username_endpoint(
    username: str, db: AsyncSession = Depends(get_db)
):
    user = await crud.get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@app.get("/{user_uuid}", response_model=User, tags=["User CRUD"])
async def read_user_endpoint(user_uuid: UUID4, db: AsyncSession = Depends(get_db)):
    user = await crud.get_user_by_uuid(db, user_uuid)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@app.put("/{user_uuid}", response_model=User, tags=["User CRUD"])
async def update_user_endpoint(
    user_uuid: UUID4, user_update: UserUpdate, db: AsyncSession = Depends(get_db)
):
    update_data = user_update.model_dump(exclude_unset=True)
    updated_user = await crud.update_user(db, user_uuid, update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return updated_user


@app.delete("/{user_uuid}", status_code=status.HTTP_204_NO_CONTENT, tags=["User CRUD"])
async def delete_user_endpoint(user_uuid: UUID4, db: AsyncSession = Depends(get_db)):
    if not await crud.delete_user(db, user_uuid):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return
