from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update as sa_update, delete as sa_delete
from db.models import DeviceModel

async def get_devices(db: AsyncSession) -> List[DeviceModel]:
    result = await db.execute(select(DeviceModel))
    return result.scalars().all()

async def get_device_by_id(db: AsyncSession, device_id: int) -> Optional[DeviceModel]:
    result = await db.execute(select(DeviceModel).where(DeviceModel.id == device_id))
    return result.scalar_one_or_none()

async def create_device(db: AsyncSession, device_data: Dict[str, Any]) -> DeviceModel:
    db_device = DeviceModel(**device_data)
    db.add(db_device)
    await db.commit()
    await db.refresh(db_device)
    return db_device

async def update_device(db: AsyncSession, device_id: int, update_data: Dict[str, Any]) -> Optional[DeviceModel]:
    if not await get_device_by_id(db, device_id):
        return None

    stmt = sa_update(DeviceModel).where(DeviceModel.id == device_id).values(**update_data)
    await db.execute(stmt)
    await db.commit()
    return await get_device_by_id(db, device_id)

async def delete_device(db: AsyncSession, device_id: int) -> bool:
    if not await get_device_by_id(db, device_id):
        return False

    stmt = sa_delete(DeviceModel).where(DeviceModel.id == device_id)
    await db.execute(stmt)
    await db.commit()
    return True

async def get_devices_by_user(db: AsyncSession, user_id: int) -> List[DeviceModel]:
    result = await db.execute(select(DeviceModel).where(DeviceModel.user_id == user_id))
    return result.scalars().all()