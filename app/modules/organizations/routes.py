from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import get_current_user
from app.modules.organizations.dependencies import get_organization_service
from app.modules.organizations.schemas import (
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.modules.organizations.service import OrganizationService
from app.modules.users.models import User

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"],
)


@router.post(
    "",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
) -> OrganizationResponse:
    result = await service.create(
        data=data,
        owner_id=current_user.id,
    )
    return OrganizationResponse.model_validate(result)


@router.get(
    "",
    response_model=list[OrganizationResponse],
)
async def list_organizations(
    _: User = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
) -> list[OrganizationResponse]:
    result = await service.get_all()

    return [OrganizationResponse.model_validate(val) for val in result]


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def get_organization(
    organization_id: UUID,
    _: User = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
) -> OrganizationResponse:
    result = await service.get_by_id(organization_id=organization_id)
    return OrganizationResponse.model_validate(result)


@router.patch(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def update_organization(
    organization_id: UUID,
    data: OrganizationUpdate,
    _: User = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
) -> OrganizationResponse:
    result = await service.update(organization_id=organization_id, data=data)
    return OrganizationResponse.model_validate(result)


@router.delete(
    "/{organization_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_organization(
    organization_id: UUID,
    _: User = Depends(get_current_user),
    service: OrganizationService = Depends(get_organization_service),
) -> Response:
    await service.delete(organization_id=organization_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
