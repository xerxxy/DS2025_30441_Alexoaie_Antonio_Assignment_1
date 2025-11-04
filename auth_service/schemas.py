from pydantic import BaseModel, UUID4
from typing import Optional


class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str


class UserCreateInternal(BaseModel):
    uuid: UUID4
    username: str
    role: str


class UserResponse(BaseModel):
    uuid: UUID4
    username: str
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None
    uuid: Optional[UUID4] = None
    role: Optional[str] = None


class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user_uuid: UUID4
    username: str
    role: str
