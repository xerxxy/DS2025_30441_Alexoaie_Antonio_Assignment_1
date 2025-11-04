import os

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+asyncpg://postgres:ovid1111@db2:5433/device_db"
)
