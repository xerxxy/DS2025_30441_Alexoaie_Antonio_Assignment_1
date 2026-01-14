from fastapi import FastAPI, HTTPException, status, Depends, Header
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from pydantic import UUID4
from db.database import get_db, create_db_tables
from schemas import Device, DeviceCreate, DeviceUpdate, DeviceAssign
import db.crud as crud

from rabbitmq_producer import send_device_event

async def get_current_user_role(x_user_role: Optional[str] = Header(None)) -> str:
    if not x_user_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Header X-User-Role lipsă"
        )
    return x_user_role


async def get_current_user_uuid(x_user_uuid: Optional[str] = Header(None)) -> UUID4:
    if not x_user_uuid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Header X-User-Uuid lipsă"
        )
    try:
        return UUID4(x_user_uuid)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header X-User-Uuid invalid",
        )


async def is_admin(role: str = Depends(get_current_user_role)):
    if role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="nu sunteti admin la naiba",
        )
    return True

async def is_client(role: str = Depends(get_current_user_role)):
    if role.lower() != "client":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Nu aveți permisiunea de client",
        )
    return True


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("DEVICE-SERVICE: startup")
    await create_db_tables()
    print("DEVICE-SERVICE: tables created")
    yield
    print("DEVICE-SERVICE: stop")


app = FastAPI(
    title="Device Management Microservice",
    description="Provides CRUD operations for devices using PostgreSQL.",
    version="1.0",
    docs_url="/api-docs",
    lifespan=lifespan,
)

@app.put(
    "/deassign-by-user/{user_uuid}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Device CRUD (Admin)"],
)
async def deassign_devices_by_user_endpoint(
    user_uuid: UUID4,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):
    await crud.deassign_devices_by_user(db, user_uuid)
    return

@app.get("/my-devices", response_model=List[Device], tags=["Device Read (Client)"])
async def read_my_devices_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user_uuid: UUID4 = Depends(get_current_user_uuid),
    client_check: bool = Depends(is_client),
):
    print(f"Received request with role: {client_check}")
    print(f"User UUID: {current_user_uuid}")
    
    devices = await crud.get_devices_by_user_uuid(db, current_user_uuid)
    if not devices:
        return []
    return devices

@app.post(
    "/",
    response_model=Device,
    status_code=status.HTTP_201_CREATED,
    tags=["Device CRUD (Admin)"],
)
async def create_device_endpoint(
    device: DeviceCreate,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):
    new_device = await crud.create_device(db, device.model_dump())
    
    # send_device_event(
    #     device_id=new_device.uuid, 
    #     user_id=new_device.user_uuid, 
    #     action="CREATE",
    #     max_consumption=new_device.max_consumption
    # )

    return new_device

@app.get("/all", response_model=List[Device], tags=["Device CRUD (Admin)"])
async def read_all_devices_endpoint(
    db: AsyncSession = Depends(get_db), admin_check: bool = Depends(is_admin)
):
    return await crud.get_devices(db)


@app.put("/{device_uuid}/assign", response_model=Device, tags=["Device CRUD (Admin)"])
async def assign_device_endpoint(
    device_uuid: UUID4,
    assignment: DeviceAssign,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):  
    print("Received assignment request:")
    updated_device = await crud.assign_device_to_user(
        db, device_uuid, assignment.user_uuid
    )
    if not updated_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Dispozitivul nu a fost găsit"
        )
    print(f" [x] Device {device_uuid} assigned to User {assignment.user_uuid}")
    send_device_event(
        device_id=updated_device.uuid,
        user_id=updated_device.user_uuid,
        action="CREATE", 
        max_consumption=updated_device.max_consumption
    )
    print(f" [x] Sent SYNC update for assignment: Dev {updated_device.uuid} -> User {updated_device.user_uuid}")

    return updated_device

@app.get("/{device_uuid}", response_model=Device, tags=["Device CRUD (Admin)"])
async def read_device_endpoint(
    device_uuid: UUID4,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):
    device = await crud.get_device_by_uuid(db, device_uuid)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Device not found"
        )
    return device


@app.put("/{device_uuid}", response_model=Device, tags=["Device CRUD (Admin)"])
async def update_device_endpoint(
    device_uuid: UUID4,
    device_update: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):
    update_data = device_update.model_dump(exclude_unset=True)
    updated_device = await crud.update_device(db, device_uuid, update_data)
    if not updated_device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Device not found"
        )
    return updated_device


@app.delete(
    "/{device_uuid}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Device CRUD (Admin)"],
)
async def delete_device_endpoint(
    device_uuid: UUID4,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):
    if not await crud.delete_device(db, device_uuid):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Device not found"
        )
    
    send_device_event(
        device_id=device_uuid, 
        user_id=None, 
        action="DELETE"
    )
    
    return