from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.modules.projects.dependencies import get_project_service
from app.modules.projects.schemas import (
    EnvironmentResponse,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from app.modules.projects.service import ProjectService

router = APIRouter(
    prefix="/organizations/{organization_id}/projects",
    tags=["Projects"],
)


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project(
    organization_id: UUID,
    data: ProjectCreate,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    result = await service.create(
        organization_id=organization_id,
        data=data,
    )
    return ProjectResponse.model_validate(result)


@router.get(
    "",
    response_model=list[ProjectResponse],
)
async def get_projects(
    organization_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> list[ProjectResponse]:
    result = await service.get_all(
        organization_id=organization_id,
    )
    return [ProjectResponse.model_validate(project) for project in result]


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
)
async def get_project(
    organization_id: UUID,
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    result = await service.get_by_id(
        organization_id=organization_id,
        project_id=project_id,
    )
    return ProjectResponse.model_validate(result)


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
)
async def update_project(
    organization_id: UUID,
    project_id: UUID,
    data: ProjectUpdate,
    service: ProjectService = Depends(get_project_service),
) -> ProjectResponse:
    result = await service.update(
        organization_id=organization_id,
        project_id=project_id,
        data=data,
    )
    return ProjectResponse.model_validate(result)


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_project(
    organization_id: UUID,
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> Response:
    await service.delete(
        organization_id=organization_id,
        project_id=project_id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/{project_id}/environments",
    response_model=list[EnvironmentResponse],
)
async def get_project_environments(
    organization_id: UUID,
    project_id: UUID,
    service: ProjectService = Depends(get_project_service),
) -> list[EnvironmentResponse]:
    result = await service.get_environments(
        organization_id=organization_id,
        project_id=project_id,
    )
    return [EnvironmentResponse.model_validate(environment) for environment in result]
