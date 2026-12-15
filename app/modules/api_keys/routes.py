from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.responses import Response

from app.modules.api_keys.dependecies import get_api_key_service
from app.modules.api_keys.schemas import (
    APIKeyCreate,
    APIKeyCreateResponse,
    APIKeyResponse,
)
from app.modules.api_keys.service import APIKeyService

router = APIRouter(
    prefix=(
        "/organizations/{organization_id}"
        "/projects/{project_id}"
        "/environments/{environment_id}/api-keys"
    ),
    tags=["API Keys"],
)


@router.post(
    "",
    response_model=APIKeyCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_api_key(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    payload: APIKeyCreate,
    service: Annotated[APIKeyService, Depends(get_api_key_service)],
) -> APIKeyCreateResponse:
    result = await service.create(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        data=payload,
    )

    return APIKeyCreateResponse.model_validate(result)


@router.get("", response_model=list[APIKeyResponse])
async def get_api_keys(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    service: Annotated[APIKeyService, Depends(get_api_key_service)],
) -> list[APIKeyResponse]:
    result = await service.get_all(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
    )

    return [APIKeyResponse.model_validate(item) for item in result]


@router.delete(
    "/{api_key_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_api_key(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    api_key_id: UUID,
    service: Annotated[APIKeyService, Depends(get_api_key_service)],
) -> Response:
    await service.revoke(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        api_key_id=api_key_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
