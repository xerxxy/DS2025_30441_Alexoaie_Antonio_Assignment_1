from pydantic import BaseModel
from typing import List, Optional
from enum import Enum as PyEnum

class UserRole(str, PyEnum):
    ADMIN = "Administrator"
    CLIENT = "Client"

class DeviceBase(BaseModel):
    name: str
    max_consumption: float
    user_id: Optional[int] = None

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    max_consumption: Optional[float] = None
    user_id: Optional[int] = None

class Device(DeviceBase):
    id: int
    class Config:
        from_attributes = True