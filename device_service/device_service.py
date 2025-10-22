
from fastapi import FastAPI, HTTPException, status, Depends
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from db.database import get_db
from schemas import Device, DeviceCreate, DeviceUpdate
import db.crud as crud
app = FastAPI(
    title="Device Management Microservice",
    description="Provides CRUD operations for devices using PostgreSQL.",
    version="1.0"
)

@app.post("/devices", response_model=Device, status_code=status.HTTP_201_CREATED, tags=["Device CRUD (Admin)"])
async def create_device_endpoint(device: DeviceCreate, db: AsyncSession = Depends(get_db)):
    new_device = await crud.create_device(db, device.model_dump())
    return new_device

@app.get("/devices/all", response_model=List[Device], tags=["Device CRUD (Admin)"])
async def read_all_devices_endpoint(db: AsyncSession = Depends(get_db)):
    return await crud.get_devices(db)

@app.get("/devices/{device_id}", response_model=Device, tags=["Device CRUD (Admin)"])
async def read_device_endpoint(device_id: int, db: AsyncSession = Depends(get_db)):
    device = await crud.get_device_by_id(db, device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return device

@app.put("/devices/{device_id}", response_model=Device, tags=["Device CRUD (Admin)"])
async def update_device_endpoint(device_id: int, device_update: DeviceUpdate, db: AsyncSession = Depends(get_db)):
    update_data = device_update.model_dump(exclude_unset=True)
    
    updated_device = await crud.update_device(db, device_id, update_data)
    
    if not updated_device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return updated_device

@app.delete("/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Device CRUD (Admin)"])
async def delete_device_endpoint(device_id: int, db: AsyncSession = Depends(get_db)):
    if not await crud.delete_device(db, device_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return

@app.get("/devices/user/{user_id}", response_model=List[Device], tags=["Device Read (Client)"])
async def read_devices_for_user_endpoint(user_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.get_devices_by_user(db, user_id)