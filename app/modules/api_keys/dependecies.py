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