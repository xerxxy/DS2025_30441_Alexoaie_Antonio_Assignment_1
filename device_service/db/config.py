import os
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:ovid1111@localhost:5432/energy_management")
