from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.modules.authorization.dependencies import get_authorization_service
from app.modules.authorization.service import AuthorizationService
from app.modules.api_keys.repository import APIKeyRepository
from app.modules.api_keys.service import APIKeyService
from app.modules.projects.repository import ProjectRepository
from app.modules.users.models import User


import hashlib
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedException
from app.database.session import get_db
from app.modules.api_keys.models import APIKey
from app.modules.api_keys.repository import APIKeyRepository


def get_api_key_service(
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    authorization_service: Annotated[
        AuthorizationService,
        Depends(get_authorization_service),
    ],
) -> APIKeyService:
    return APIKeyService(
        db=db,
        repository=APIKeyRepository(db),
        project_repository=ProjectRepository(db),
        authorization_service=authorization_service,
        current_user=current_user,
    )


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_api_key(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> APIKey:
    if not credentials:
        raise UnauthorizedException("API key is required")

    raw_key = credentials.credentials

    key_hash = hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    repository = APIKeyRepository(db)

    api_key = await repository.get_by_hash(key_hash)

    if not api_key or api_key.revoked_at is not None:
        raise UnauthorizedException("Invalid or revoked API key")

    return api_key
