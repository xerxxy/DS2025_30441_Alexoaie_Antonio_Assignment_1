from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update as sa_update, delete as sa_delete
from pydantic import UUID4

from db.models import UserModel


async def get_users(db: AsyncSession) -> List[UserModel]:
    result = await db.execute(select(UserModel))
    return result.scalars().all()


async def get_user_by_uuid(db: AsyncSession, user_uuid: UUID4) -> Optional[UserModel]:
    result = await db.execute(select(UserModel).where(UserModel.uuid == user_uuid))
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> Optional[UserModel]:
    result = await db.execute(select(UserModel).where(UserModel.username == username))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user_data: Dict[str, Any]) -> UserModel:
    db_user = UserModel(**user_data)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def update_user(
    db: AsyncSession, user_uuid: UUID4, update_data: Dict[str, Any]
) -> Optional[UserModel]:
    db_user = await get_user_by_uuid(db, user_uuid)
    if not db_user:
        return None

    stmt = sa_update(UserModel).where(UserModel.uuid == user_uuid).values(**update_data)
    await db.execute(stmt)
    await db.commit()

    await db.refresh(db_user)
    return db_user


async def delete_user(db: AsyncSession, user_uuid: UUID4) -> bool:
    db_user = await get_user_by_uuid(db, user_uuid)
    if not db_user:
        return False

    stmt = sa_delete(UserModel).where(UserModel.uuid == user_uuid)
    await db.execute(stmt)
    await db.commit()
    return True
