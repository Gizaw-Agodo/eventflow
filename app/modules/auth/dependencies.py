
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.auth.service import AuthService
from app.modules.users.repository import UserRepository


def get_auth_service(
    db: AsyncSession = Depends(get_db),
) -> AuthService:
    user_repository = UserRepository(db)

    return AuthService(
        db=db,
        user_repository=user_repository,
    )
