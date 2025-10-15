from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from db_mock import (
    get_devices, get_device_by_id, create_device, update_device, 
    delete_device, get_devices_by_user
)
app = FastAPI(
    title="Device Management Microservice",
    description="Provides CRUD operations for devices and user assignment by calling DB methods.",
    version="1.0"
)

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

@app.post("/devices", response_model=Device, status_code=status.HTTP_201_CREATED, tags=["Device CRUD (Admin)"])
def create_device_endpoint(device: DeviceCreate):
    new_device_dict = create_device(device.model_dump())
    return new_device_dict

@app.get("/devices/all", response_model=List[Device], tags=["Device CRUD (Admin)"])
def read_all_devices_endpoint():
    return get_devices()

@app.get("/devices/{device_id}", response_model=Device, tags=["Device CRUD (Admin)"])
def read_device_endpoint(device_id: int):
    device = get_device_by_id(device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device

@app.put("/devices/{device_id}", response_model=Device, tags=["Device CRUD (Admin)"])
def update_device_endpoint(device_id: int, device_update: DeviceUpdate):
    update_data = device_update.model_dump(exclude_unset=True)
    
    updated_device = update_device(device_id, update_data)
    
    if not updated_device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return updated_device

@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Device CRUD (Admin)"])
def delete_device_endpoint(device_id: int):
    if not delete_device(device_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return


@app.get("/devices/user/{user_id}", response_model=List[Device], tags=["Device Read (Client)"])
def read_devices_for_user_endpoint(user_id: int):
    
    return get_devices_by_user(user_id)