from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from fastapi.responses import Response
from app.modules.authorization.schemas import OrganizationAccess

from app.modules.endpoints.dependencies import get_endpoint_service
from app.modules.endpoints.schemas import (
    EndpointCreate,
    EndpointResponse,
    EndpointUpdate,
)
from app.modules.endpoints.service import EndpointService
from app.modules.authorization.dependencies import require_organization_roles

router = APIRouter(
    prefix=(
        "/organizations/{organization_id}"
        "/projects/{project_id}"
        "/environments/{environment_id}/endpoints"
    ),
    tags=["Endpoints"],
)


@router.post(
    "",
    response_model=EndpointResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    payload: EndpointCreate,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
    _: OrganizationAccess = Depends(
        require_organization_roles("owner", "admin", "developer")
    ),
) -> EndpointResponse:
    result = await service.create(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        payload=payload,
    )

    return EndpointResponse.model_validate(result)


@router.get(
    "",
    response_model=list[EndpointResponse],
)
async def get_endpoints(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> list[EndpointResponse]:
    result = await service.get_all(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
    )

    return [EndpointResponse.model_validate(item) for item in result]


@router.get(
    "/{endpoint_id}",
    response_model=EndpointResponse,
)
async def get_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> EndpointResponse:
    result = await service.get_by_id(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
    )

    return EndpointResponse.model_validate(result)


@router.patch(
    "/{endpoint_id}",
    response_model=EndpointResponse,
)
async def update_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    payload: EndpointUpdate,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> EndpointResponse:
    result = await service.update(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
        payload=payload,
    )

    return EndpointResponse.model_validate(result)


@router.patch(
    "/{endpoint_id}/activate",
    response_model=EndpointResponse,
)
async def activate_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> EndpointResponse:
    result = await service.set_active(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
        is_active=True,
    )

    return EndpointResponse.model_validate(result)


@router.patch(
    "/{endpoint_id}/deactivate",
    response_model=EndpointResponse,
)
async def deactivate_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> EndpointResponse:
    result = await service.set_active(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
        is_active=False,
    )

    return EndpointResponse.model_validate(result)


@router.delete(
    "/{endpoint_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_endpoint(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    service: Annotated[EndpointService, Depends(get_endpoint_service)],
) -> Response:
    await service.delete(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
