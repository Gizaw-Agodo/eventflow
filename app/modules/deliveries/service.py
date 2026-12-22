from datetime import datetime, timezone, timedelta
from uuid import UUID
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictException, NotFoundException
from app.modules.deliveries.attempt_repository import (
    DeliveryAttemptRepository,
)
from app.modules.deliveries.models import (
    Delivery,
    DeliveryAttempt,
    DeliveryStatus,
)
from app.modules.deliveries.repository import DeliveryRepository
import random

MAX_ATTEMPTS = 5
INITIAL_RETRY_DELAY_SECONDS = 5
MAX_RETRY_DELAY_SECONDS = 300
RETRY_JITTER_FACTOR = 0.2


class DeliveryService:
    def __init__(
        self,
        db: AsyncSession,
        delivery_repository: DeliveryRepository,
        attempt_repository: DeliveryAttemptRepository,
    ):
        self.db = db
        self.delivery_repository = delivery_repository
        self.attempt_repository = attempt_repository

    def _calculate_retry_delay(self, attempt_number: int) -> float:
        base_delay = min(
            INITIAL_RETRY_DELAY_SECONDS * (2 ** (attempt_number - 1)),
            MAX_RETRY_DELAY_SECONDS,
        )

        jitter = random.uniform(0, base_delay * RETRY_JITTER_FACTOR)

        return base_delay + jitter

    async def claim_deliveries(
        self,
        batch_size: int = 10,
        lease_duration_seconds: int = 60,
    ) -> list[Delivery]:
        try:
            deliveries = await self.delivery_repository.claim_pending(
                batch_size=batch_size,
                lease_duration_seconds=lease_duration_seconds,
            )

            await self.db.commit()
            return deliveries

        except Exception:
            await self.db.rollback()
            raise

    async def record_attempt_result(
        self,
        delivery_id: UUID,
        response_status_code: int | None,
        lease_token: uuid.UUID,
        response_body: str | None,
        error: str | None,
        duration_ms: int,
    ) -> Delivery:
        try:
            delivery = await self.delivery_repository.get_by_id(delivery_id)

            if not delivery:
                raise NotFoundException("Delivery not found")

            if (
                delivery.status != DeliveryStatus.PROCESSING.value
                or delivery.lease_token != lease_token
            ):
                raise ConflictException(
                    "Delivery lease is no longer owned by this worker"
                )

            now = datetime.now(timezone.utc)
            attempt_number = delivery.attempt_count + 1

            attempt = DeliveryAttempt(
                delivery_id=delivery.id,
                attempt_number=attempt_number,
                response_status_code=response_status_code,
                response_body=(
                    response_body[:4096] if response_body is not None else None
                ),
                error=error,
                duration_ms=duration_ms,
            )

            await self.attempt_repository.create(attempt)

            delivery.attempt_count = attempt_number
            delivery.last_attempt_at = now
            delivery.response_status_code = response_status_code
            delivery.last_error = error

            # Successful HTTP response
            if (
                response_status_code is not None
                and 200 <= response_status_code < 300
                and error is None
            ):
                delivery.status = DeliveryStatus.SUCCEEDED.value
                delivery.completed_at = now

            # All automatic attempts exhausted
            elif attempt_number >= MAX_ATTEMPTS:
                delivery.status = DeliveryStatus.DEAD_LETTERED.value
                delivery.completed_at = now

            # Schedule another attempt
            else:
                retry_delay = self._calculate_retry_delay(attempt_number)

                delivery.status = DeliveryStatus.FAILED.value
                delivery.next_attempt_at = now + timedelta(seconds=retry_delay)
                delivery.completed_at = None

            # Release the worker lease
            delivery.locked_at = None
            delivery.lease_expires_at = None
            delivery.lease_token = None

            await self.db.commit()

            return delivery

        except Exception:
            await self.db.rollback()
            raise

    async def release_claim(
        self,
        delivery_id: uuid.UUID,
        lease_token: uuid.UUID,
    ) -> bool:
        try:
            return await self.delivery_repository.release_claim(
                delivery_id=delivery_id,
                lease_token=lease_token,
            )
        except Exception:
            await self.db.rollback()
            raise
