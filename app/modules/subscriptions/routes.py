from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from app.modules.subscriptions.dependencies import get_subscription_service
from app.modules.subscriptions.schemas import (
    SubscriptionCreate,
    SubscriptionResponse,
)
from app.modules.subscriptions.service import SubscriptionService


router = APIRouter(
    prefix=(
        "/organizations/{organization_id}"
        "/projects/{project_id}"
        "/environments/{environment_id}"
        "/endpoints/{endpoint_id}/subscriptions"
    ),
    tags=["Subscriptions"],
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
async def create_subscription(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    payload: SubscriptionCreate,
    service: Annotated[
        SubscriptionService,
        Depends(get_subscription_service),
    ],
) -> SubscriptionResponse:
    result = await service.create(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
        payload=payload,
    )

    return SubscriptionResponse.model_validate(result)


@router.get("")
async def get_subscriptions(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    service: Annotated[
        SubscriptionService,
        Depends(get_subscription_service),
    ],
) -> list[SubscriptionResponse]:
    result = await service.get_all(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
    )

    return [
        SubscriptionResponse.model_validate(item)
        for item in result
    ]


@router.delete(
    "/{subscription_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_subscription(
    organization_id: UUID,
    project_id: UUID,
    environment_id: UUID,
    endpoint_id: UUID,
    subscription_id: UUID,
    service: Annotated[
        SubscriptionService,
        Depends(get_subscription_service),
    ],
) -> Response:
    await service.delete(
        organization_id=organization_id,
        project_id=project_id,
        environment_id=environment_id,
        endpoint_id=endpoint_id,
        subscription_id=subscription_id,
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)