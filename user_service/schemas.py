from pydantic import BaseModel
from typing import List, Optional
from enum import Enum as PyEnum

class UserRole(str, PyEnum):
    ADMIN = "Administrator"
    CLIENT = "Client"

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
