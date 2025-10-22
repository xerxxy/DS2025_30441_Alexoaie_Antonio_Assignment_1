from sqlalchemy import Column, Integer, String, Float, Enum
from schemas import UserRole
from db.database import Base

class DeviceModel(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    max_consumption = Column(Float, nullable=False)
    user_id = Column(Integer, nullable=True)
