from pydantic import BaseModel, UUID4
from typing import List, Optional
from enum import Enum as PyEnum


class UserRole(str, PyEnum):
    ADMIN = "admin"
    CLIENT = "client"


class UserBase(BaseModel):
    username: str
    role: UserRole


class UserCreate(UserBase):
    uuid: UUID4


class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[UserRole] = None


class User(UserBase):
    uuid: UUID4

    class Config:
        from_attributes = True
