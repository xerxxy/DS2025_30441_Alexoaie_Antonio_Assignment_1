from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
from db.database import Base
import uuid


class CredentialModel(Base):
    __tablename__ = "credentials"

    uuid = Column(UUID(as_uuid=True), primary_key=True, index=True)

    hashed_password = Column(String, nullable=False)
