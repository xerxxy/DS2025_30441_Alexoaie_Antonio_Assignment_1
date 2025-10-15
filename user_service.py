from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from db_mock import UserRole, get_users, get_user_by_id, get_user_by_username, create_user, update_user, delete_user

app = FastAPI(
    title="User Management Microservice",
    description="Provides CRUD operations for user accounts by calling DB methods.",
    version="1.0"
)

class UserBase(BaseModel):
    username: str
    role: UserRole

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None

class User(UserBase):
    id: int
    class Config:
        from_attributes = True

@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED, tags=["User CRUD"])
def create_user_endpoint(user: UserCreate):
    
    if get_user_by_username(user.username):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    new_user_dict = create_user(user.model_dump())
    return new_user_dict

@app.get("/users", response_model=List[User], tags=["User CRUD"])
def read_users_endpoint():
    return get_users()

@app.get("/users/{user_id}", response_model=User, tags=["User CRUD"])
def read_user_endpoint(user_id: int):
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=User, tags=["User CRUD"])
def update_user_endpoint(user_id: int, user_update: UserUpdate):
    update_data = user_update.model_dump(exclude_unset=True)
    
    updated_user = update_user(user_id, update_data)
    
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return updated_user

@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["User CRUD"])
def delete_user_endpoint(user_id: int):
    if not delete_user(user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return