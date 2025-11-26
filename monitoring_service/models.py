from sqlalchemy import Column, Integer, String, Float, BigInteger
from database import Base, engine

class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(BigInteger)
    device_id = Column(String, index=True)
    measurement_value = Column(Float)

class MonitoredDevice(Base):
    __tablename__ = "monitored_devices"
    
    id = Column(String, primary_key=True)
    user_id = Column(String, nullable=True)
    max_consumption = Column(Float, default=0.0)

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)

Base.metadata.create_all(bind=engine)