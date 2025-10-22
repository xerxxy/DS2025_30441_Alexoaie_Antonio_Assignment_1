
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update as sa_update, delete as sa_delete
from db.models import UserModel

async def get_users(db: AsyncSession) -> List[UserModel]:
    result = await db.execute(select(UserModel))
    return result.scalars().all()

async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[UserModel]:
    result = await db.execute(select(UserModel).where(UserModel.id == user_id))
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

async def update_user(db: AsyncSession, user_id: int, update_data: Dict[str, Any]) -> Optional[UserModel]:
    if not await get_user_by_id(db, user_id):
        return None

    stmt = sa_update(UserModel).where(UserModel.id == user_id).values(**update_data)
    await db.execute(stmt)
    await db.commit()
    return await get_user_by_id(db, user_id)

async def delete_user(db: AsyncSession, user_id: int) -> bool:
    if not await get_user_by_id(db, user_id):
        return False
        
    stmt = sa_delete(UserModel).where(UserModel.id == user_id)
    await db.execute(stmt)
    await db.commit()
    return True
