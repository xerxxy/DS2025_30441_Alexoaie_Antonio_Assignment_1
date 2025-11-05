from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update as sa_update, delete as sa_delete
from pydantic import UUID4

from db.models import DeviceModel


async def get_devices(db: AsyncSession) -> List[DeviceModel]:
    result = await db.execute(select(DeviceModel))
    return result.scalars().all()


async def get_device_by_uuid(
    db: AsyncSession, device_uuid: UUID4
) -> Optional[DeviceModel]:
    """Obține un dispozitiv specific după UUID-ul său."""
    result = await db.execute(
        select(DeviceModel).where(DeviceModel.uuid == device_uuid)
    )
    return result.scalar_one_or_none()


async def create_device(db: AsyncSession, device_data: Dict[str, Any]) -> DeviceModel:
    db_device = DeviceModel(**device_data)
    db.add(db_device)
    await db.commit()
    await db.refresh(db_device)
    return db_device


async def update_device(
    db: AsyncSession, device_uuid: UUID4, update_data: Dict[str, Any]
) -> Optional[DeviceModel]:
    db_device = await get_device_by_uuid(db, device_uuid)
    if not db_device:
        return None

    stmt = (
        sa_update(DeviceModel)
        .where(DeviceModel.uuid == device_uuid)
        .values(**update_data)
    )
    await db.execute(stmt)
    await db.commit()
    await db.refresh(db_device)
    return db_device


async def delete_device(db: AsyncSession, device_uuid: UUID4) -> bool:
    db_device = await get_device_by_uuid(db, device_uuid)
    if not db_device:
        return False

    stmt = sa_delete(DeviceModel).where(DeviceModel.uuid == device_uuid)
    await db.execute(stmt)
    await db.commit()
    return True

async def deassign_devices_by_user(db: AsyncSession, user_uuid: UUID4) -> bool:
    stmt = (
        sa_update(DeviceModel)
        .where(DeviceModel.user_uuid == user_uuid)
        .values(user_uuid=None)
    )
    
    result = await db.execute(stmt)
    await db.commit()
    
    return result.rowcount > 0

async def get_devices_by_user_uuid(
    db: AsyncSession, user_uuid: UUID4
) -> List[DeviceModel]:
    result = await db.execute(
        select(DeviceModel).where(DeviceModel.user_uuid == user_uuid)
    )
    return result.scalars().all()


async def assign_device_to_user(
    db: AsyncSession, device_uuid: UUID4, user_uuid: UUID4
) -> Optional[DeviceModel]:
    db_device = await get_device_by_uuid(db, device_uuid)
    if not db_device:
        return None

    # TODO: verifica daca user_uuid există
    # apeland user-service

    db_device.user_uuid = user_uuid
    await db.commit()
    await db.refresh(db_device)
    return db_device
