# auth_service/db/crud.py

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from db.models import CredentialModel
from pydantic import UUID4
from typing import Optional


async def create_credential(
    db: AsyncSession, uuid: UUID4, hashed_password: str
) -> CredentialModel:
    db_credential = CredentialModel(uuid=uuid, hashed_password=hashed_password)
    db.add(db_credential)
    await db.commit()
    await db.refresh(db_credential)
    return db_credential


async def get_credential_by_uuid(
    db: AsyncSession, uuid: UUID4
) -> Optional[CredentialModel]:
    result = await db.execute(
        select(CredentialModel).where(CredentialModel.uuid == uuid)
    )
    return result.scalar_one_or_none()
