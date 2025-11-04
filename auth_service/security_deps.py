from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import UUID4, BaseModel
from typing import Optional

from config import settings


class TokenData(BaseModel):
    username: Optional[str] = None
    uuid: Optional[UUID4] = None
    role: Optional[str] = None


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user_data(token: str = Depends(oauth2_scheme)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalid or expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        username: str = payload.get("sub")
        user_uuid: UUID4 = payload.get("uuid")
        role: str = payload.get("role")

        if username is None or user_uuid is None or role is None:
            raise credentials_exception

        return TokenData(username=username, uuid=user_uuid, role=role)

    except JWTError:
        raise credentials_exception


async def is_admin(user_data: TokenData = Depends(get_current_user_data)):
    if user_data.role.lower() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have admin privileges",
        )
    return True
