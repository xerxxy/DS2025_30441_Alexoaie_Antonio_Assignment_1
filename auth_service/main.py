# auth_service/main.py

from typing import Optional
import httpx
import uuid
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager

from config import settings
from db.database import get_db, create_db_tables
import db.crud as crud
import security
from schemas import (
    RegisterRequest,
    UserCreateInternal,
    UserResponse,
    Token,
    LoginResponse,
)

from security_deps import is_admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("AUTH-SERVICE: start")
    await create_db_tables()
    yield
    print("AUTH-SERVICE: stop")


app = FastAPI(
    title="Authentication Microservice",
    description="Gestionează înregistrarea, logarea și emiterea de token-uri.",
    version="1.0",
    lifespan=lifespan,
)


async def get_user_by_username(username: str) -> Optional[UserResponse]:

    url = f"{settings.USER_SERVICE_URL}/by-username/{username}"

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url)
            if response.status_code == 200:
                return UserResponse(**response.json())
            return None
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"User service not available {e}",
            )


@app.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
    admin_check: bool = Depends(is_admin),
):

    existing_user = await get_user_by_username(request.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The username is already in use",
        )

    new_uuid = uuid.uuid4()
    hashed_password = security.get_password_hash(request.password)

    user_data = UserCreateInternal(
        uuid=new_uuid, username=request.username, role=request.role
    )

    async with httpx.AsyncClient() as client:
        try:
            url = f"{settings.USER_SERVICE_URL}/"

            response = await client.post(url, json=user_data.model_dump(mode="json"))

            if response.status_code != 201:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Error creating user {response.text}",
                )

        except httpx.RequestError as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"User service not available {e}",
            )

    try:
        await crud.create_credential(db, uuid=new_uuid, hashed_password=hashed_password)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"User created but failed to create credentials: {e}",
        )

    return {"message": "User successfully registered", "uuid": new_uuid}


@app.post("/login", response_model=LoginResponse)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)
):

    user = await get_user_by_username(form_data.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    credential = await crud.get_credential_by_uuid(db, user.uuid)
    if not credential:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User credentials not found",
        )

    if not security.verify_password(form_data.password, credential.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token_data = {"sub": user.username, "uuid": str(user.uuid), "role": user.role}
    access_token = security.create_access_token(data=token_data)

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_uuid": user.uuid,
        "username": user.username,
        "role": user.role,
    }
