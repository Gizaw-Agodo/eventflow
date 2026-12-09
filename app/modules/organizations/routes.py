from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.modules.organizations.dependencies import get_organization_service
from app.modules.organizations.schemas import (
    OrganizationCreate,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.modules.organizations.service import OrganizationService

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
    owner_id: UUID,
    service: OrganizationService = Depends(get_organization_service),
):
    return await service.create(
        data=data,
        owner_id=owner_id,
    )


@router.get(
    "",
    response_model=list[OrganizationResponse],
)
async def list_organizations(
    service: OrganizationService = Depends(get_organization_service),
):
    return await service.get_all()


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def get_organization(
    organization_id: UUID,
    service: OrganizationService = Depends(get_organization_service),
):
    return await service.get_by_id(organization_id)


@router.patch(
    "/{organization_id}",
    response_model=OrganizationResponse,
)
async def update_organization(
    organization_id: UUID,
    data: OrganizationUpdate,
    service: OrganizationService = Depends(get_organization_service),
):
    return await service.update(
        organization_id=organization_id,
        data=data,
    )


@router.delete(
    "/{organization_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_organization(
    organization_id: UUID,
    service: OrganizationService = Depends(get_organization_service),
):
    await service.delete(organization_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
