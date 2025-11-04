from sqlalchemy import Column, Integer, String, Float, Enum
from schemas import UserRole
from db.database import Base
from sqlalchemy.dialects.postgresql import UUID
import uuid


class UserModel(Base):
    __tablename__ = "users"
    uuid = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
