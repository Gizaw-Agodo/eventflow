import asyncio
import logging
from typing import Any
from app.database.session import AsyncSessionLocal
from app.modules.deliveries.repository import DeliveryRepository
from app.modules.deliveries.attempt_repository import (
    DeliveryAttemptRepository,
)
from app.modules.deliveries.service import DeliveryService
from app.workers.http_client import DeliveryHTTPClient
from app.workers.delivery_processor import process_delivery


from app.workers.http_client import DeliveryHTTPClient

logger = logging.getLogger(__name__)

POLL_INTERVAL_SECONDS = 2
WORKER_CONCURRENCY = 10
BATCH_SIZE = WORKER_CONCURRENCY
LEASE_DURATION_SECONDS = 60


async def process_claimed_delivery(
    delivery: dict[Any, Any],
    http_client: DeliveryHTTPClient,
) -> None:
    try:
        await process_delivery(
            delivery_id=delivery["delivery_id"],
            lease_token=delivery["lease_token"],
            endpoint_url=delivery["endpoint_url"],
            event_id=delivery["event_id"],
            http_client=http_client,
        )

    except asyncio.CancelledError:
        raise

    except Exception:
        logger.exception(
            "Unexpected error processing delivery %s",
            delivery["delivery_id"],
        )

        async with AsyncSessionLocal() as db:
            service = DeliveryService(
                db=db,
                delivery_repository=DeliveryRepository(db),
                attempt_repository=DeliveryAttemptRepository(db),
            )

            await service.release_claim(
                delivery_id=delivery["delivery_id"],
                lease_token=delivery["lease_token"],
            )


async def claim_deliveries() -> list[dict[Any, Any]]:
    async with AsyncSessionLocal() as db:
        service = DeliveryService(
            db=db,
            delivery_repository=DeliveryRepository(db),
            attempt_repository=DeliveryAttemptRepository(db),
        )

        deliveries = await service.claim_deliveries(
            batch_size=BATCH_SIZE,
            lease_duration_seconds=LEASE_DURATION_SECONDS,
        )

        return [
            {
                "delivery_id": delivery.id,
                "lease_token": delivery.lease_token,
                "event_id": delivery.event_id,
                "endpoint_url": delivery.endpoint_url,
            }
            for delivery in deliveries
        ]


async def run_worker() -> None:
    logger.info("EventFlow delivery worker started")

    http_client = DeliveryHTTPClient()

    try:
        while True:
            try:
                deliveries = await claim_deliveries()

                if not deliveries:
                    await asyncio.sleep(POLL_INTERVAL_SECONDS)
                    continue

                logger.info(
                    "Claimed %s deliveries",
                    len(deliveries),
                )

                results = await asyncio.gather(
                    *[
                        process_claimed_delivery(
                            delivery=delivery,
                            http_client=http_client,
                        )
                        for delivery in deliveries
                    ],
                    return_exceptions=True,
                )

                for delivery, result in zip(deliveries, results):
                    if isinstance(result, Exception):
                        logger.error(
                            "Failed to process delivery %s: %s",
                            delivery["delivery_id"],
                            result,
                            exc_info=(
                                type(result),
                                result,
                                result.__traceback__,
                            ),
                        )

            except asyncio.CancelledError:
                raise

            except Exception:
                logger.exception("Worker iteration failed")
                await asyncio.sleep(POLL_INTERVAL_SECONDS)

    finally:
        await http_client.close()
        logger.info("EventFlow delivery worker stopped")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(run_worker())
