import uuid
from sqlalchemy import Column, String, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from db.database import Base


class DeviceModel(Base):
    __tablename__ = "devices"

    uuid = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    name = Column(String, index=True, nullable=False)
    max_consumption = Column(Float, nullable=False)
    user_uuid = Column(UUID(as_uuid=True), index=True, nullable=True)
