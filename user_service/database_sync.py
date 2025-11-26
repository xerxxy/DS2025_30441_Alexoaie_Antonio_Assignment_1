import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from db.database import Base 

DATABASE_URL = os.environ.get("DATABASE_URL").replace("+asyncpg", "")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_sync_db():
    return SessionLocal()