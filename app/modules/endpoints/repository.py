from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.endpoints.models import Endpoint


class EndpointRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, endpoint: Endpoint) -> Endpoint:
        self.db.add(endpoint)
        await self.db.flush()
        await self.db.refresh(endpoint)
        return endpoint

    async def get_by_id(self, endpoint_id: UUID) -> Endpoint | None:
        result = await self.db.execute(
            select(Endpoint).where(Endpoint.id == endpoint_id)
        )
        return result.scalar_one_or_none()

    async def get_by_environment(
        self, environment_id: UUID
    ) -> list[Endpoint]:
        result = await self.db.execute(
            select(Endpoint)
            .where(Endpoint.environment_id == environment_id)
            .order_by(Endpoint.created_at.desc())
        )
        return list(result.scalars().all())

    async def update(self, endpoint: Endpoint) -> Endpoint:
        await self.db.flush()
        await self.db.refresh(endpoint)
        return endpoint

    async def delete(self, endpoint: Endpoint) -> None:
        await self.db.delete(endpoint)
        await self.db.flush()