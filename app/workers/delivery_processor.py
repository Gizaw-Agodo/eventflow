import json
import logging
import time
import uuid

import httpx

from app.database.session import AsyncSessionLocal
from app.modules.deliveries.repository import DeliveryRepository
from app.modules.deliveries.attempt_repository import (
    DeliveryAttemptRepository,
)
from app.core.exceptions import NotFoundException
from app.modules.deliveries.service import DeliveryService
from app.modules.events.repository import EventRepository
from app.workers.http_client import DeliveryHTTPClient
from app.workers.signing import sign_payload

logger = logging.getLogger(__name__)


async def process_delivery(
    delivery_id: uuid.UUID,
    lease_token: uuid.UUID,
    endpoint_url: str,
    event_id: uuid.UUID,
    http_client: DeliveryHTTPClient,
) -> None:
    # 1. Load event using a short-lived database session.
    async with AsyncSessionLocal() as db:
        event_repository = EventRepository(db)
        event = await event_repository.get_by_id(event_id)

    if event is None:
        logger.error("Event %s not found", event_id)
        raise NotFoundException("Event not found")

    # 2. Serialize the event into exact request bytes.
    payload = json.dumps(
        {
            "id": str(event.id),
            "event_type": event.event_type,
            "payload": event.payload,
            "metadata": event.metadata_,
            "created_at": event.created_at.isoformat(),
        },
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    timestamp, signature = sign_payload(payload)

    headers = {
        "Content-Type": "application/json",
        "X-EventFlow-Event-ID": str(event.id),
        "X-EventFlow-Event-Type": event.event_type,
        "X-EventFlow-Timestamp": timestamp,
        "X-EventFlow-Signature": signature,
    }

    # 3. Send the HTTP request without holding a DB session.
    started_at = time.perf_counter()

    response_status_code = None
    response_body = None
    error = None

    try:
        response = await http_client.send(
            url=endpoint_url,
            payload=payload,
            headers=headers,
        )

        response_status_code = response.status_code
        response_body = response.text[:4096]

        if not 200 <= response.status_code < 300:
            error = f"HTTP {response.status_code}"

    except httpx.TimeoutException:
        error = "Request timed out"

    except httpx.RequestError as exc:
        error = f"HTTP request failed: {type(exc).__name__}"

    duration_ms = int((time.perf_counter() - started_at) * 1000)

    # 4. Record the attempt using a new DB session.
    async with AsyncSessionLocal() as db:
        service = DeliveryService(
            db=db,
            delivery_repository=DeliveryRepository(db),
            attempt_repository=DeliveryAttemptRepository(db),
        )

        await service.record_attempt_result(
            delivery_id=delivery_id,
            lease_token=lease_token,
            response_status_code=response_status_code,
            response_body=response_body,
            error=error,
            duration_ms=duration_ms,
        )
