from pydantic import BaseModel, UUID4
from typing import List, Optional


class DeviceBase(BaseModel):
    name: str
    max_consumption: float
    user_uuid: Optional[UUID4] = None


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    max_consumption: Optional[float] = None


class Device(DeviceBase):
    uuid: UUID4

    class Config:
        from_attributes = True


class DeviceAssign(BaseModel):
    user_uuid: UUID4
