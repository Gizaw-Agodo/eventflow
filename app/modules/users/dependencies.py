
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.modules.users.repository import UserRepository
from app.modules.users.service import UserService


def get_user_service(
    db: AsyncSession = Depends(get_db),
) -> UserService:
    repository = UserRepository(db)

    return UserService(
        db=db,
        repository=repository,
    )
