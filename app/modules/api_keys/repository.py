from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.api_keys.models import APIKey


class APIKeyRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, api_key: APIKey) -> APIKey:
        self.db.add(api_key)
        await self.db.flush()
        await self.db.refresh(api_key)
        return api_key

    async def get_by_id(self, api_key_id: UUID) -> APIKey | None:
        result = await self.db.execute(
            select(APIKey).where(APIKey.id == api_key_id)
        )
        return result.scalar_one_or_none()

    async def get_by_hash(self, key_hash: str) -> APIKey | None:
        result = await self.db.execute(
            select(APIKey).where(APIKey.key_hash == key_hash)
        )
        return result.scalar_one_or_none()

    async def get_by_environment(
        self,
        environment_id: UUID,
    ) -> list[APIKey]:
        result = await self.db.execute(
            select(APIKey)
            .where(APIKey.environment_id == environment_id)
            .order_by(APIKey.created_at.desc())
        )
        return list(result.scalars().all())

    async def revoke(self, api_key: APIKey) -> APIKey:
        api_key.revoked_at = datetime.now(timezone.utc)

        await self.db.flush()
        await self.db.refresh(api_key)

        return api_key

    async def update_last_used(self, api_key: APIKey) -> None:
        api_key.last_used_at = datetime.now(timezone.utc)
        await self.db.flush()