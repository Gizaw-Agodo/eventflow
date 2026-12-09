from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from app.database.session import get_db
from app.modules.users.repository import UserRepository
from app.modules.users.models import User

from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.core.exceptions import (
    UnauthorizedException,
    ForbiddenException,
)
from app.core.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None:
        raise UnauthorizedException("Authentication required")

    payload = decode_access_token(credentials.credentials)
    user_id = payload.get("sub")

    if not user_id:
        raise UnauthorizedException("Invalid access token")

    user_repository = UserRepository(db)

    user = await user_repository.get_by_id(user_id)

    if user is None:
        raise UnauthorizedException("User not found.")

    return user


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise ForbiddenException("Your account is inactive")

    return current_user

