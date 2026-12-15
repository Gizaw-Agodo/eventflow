import hashlib
import secrets
from app.core.config import settings



def generate_api_key(environment: str) -> tuple[str, str, str]:
    """
    Generate an API key.

    Returns:
        raw_key: The complete API key, shown only once.
        key_prefix: A short identifier safe to display.
        key_hash: SHA-256 hash stored in the database.
    """
    random_part = secrets.token_urlsafe(settings.API_KEY_BYTES)

    raw_key = f"{settings.API_KEY_PREFIX}_{environment}_{random_part}"

    key_prefix = raw_key[:24]

    key_hash = hash_api_key(raw_key)

    return raw_key, key_prefix, key_hash


def hash_api_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


def verify_api_key(api_key: str, stored_hash: str) -> bool:
    import hmac

    calculated_hash = hash_api_key(api_key)

    return hmac.compare_digest(calculated_hash, stored_hash)