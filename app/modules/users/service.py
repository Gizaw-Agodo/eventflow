
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException
from app.core.security import hash_password
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate


class UserService:

    def __init__(
        self,
        db: AsyncSession,
        repository: UserRepository,
    ):
        self.db = db
        self.repository = repository

    async def register(self, data: UserCreate) -> User:
        email = str(data.email).lower()

        existing_user = await self.repository.get_by_email(email)

        if existing_user:
            raise ConflictException("Email is already registered")

        user = User(
            email=email,
            password_hash=hash_password(data.password),
        )

        try:
            user = await self.repository.create(user)

            await self.db.commit()
            await self.db.refresh(user)

            return user

        except IntegrityError as exc:
            await self.db.rollback()

            raise ConflictException(
                "Email is already registered"
            ) from exc

        except Exception:
            await self.db.rollback()
            raise
