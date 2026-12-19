import hashlib
import hmac
import time

from app.core.config import settings


def sign_payload(payload: bytes) -> tuple[str, str]:
    timestamp = str(int(time.time()))

    signed_content = (
        timestamp.encode("utf-8")
        + b"."
        + payload
    )

    signature = hmac.new(
        settings.WEBHOOK_SIGNING_SECRET.encode("utf-8"),
        signed_content,
        hashlib.sha256,
    ).hexdigest()

    return timestamp, f"sha256={signature}"