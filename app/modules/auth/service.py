
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedException
from app.core.security import create_access_token, verify_password
from app.modules.auth.schemas import LoginRequest, TokenResponse
from app.modules.users.repository import UserRepository


class AuthService:

    def __init__(
        self,
        db: AsyncSession,
        user_repository: UserRepository,
    ):
        self.db = db
        self.user_repository = user_repository

    async def login(self, data: LoginRequest) -> TokenResponse:
        email = str(data.email).lower()

        user = await self.user_repository.get_by_email(email)

        if not user or not verify_password(
            data.password,
            user.password_hash,
        ):
            raise UnauthorizedException("Invalid email or password")

        if not user.is_active:
            raise UnauthorizedException("Account is inactive")

        access_token = create_access_token(subject=str(user.id))

        return TokenResponse(
            access_token=access_token,
        )
