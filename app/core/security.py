from datetime import datetime, timedelta, timezone
from uuid import uuid4
from typing import Any
from jose import jwt
from jose.exceptions import JWTError
from pwdlib import PasswordHash
from app.core.config import settings
from app.core.exceptions import UnauthorizedException
import hashlib
import secrets

import logging

logger = logging.getLogger(__name__)

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(subject: str):
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload: dict[str, Any] = {
        "sub": subject,
        "exp": expires_at,
        "type": "access",
        "iat": now,
        "jti": str(uuid4()),
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token


def create_refresh_token():
    return secrets.token_urlsafe(64)

def hash_refresh_token(token : str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def decode_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=settings.ALGORITHM,
            options={
                "require_sub": True,
                "require_exp": True,
                "require_iat": True,
            },
        )
        if payload.get("type") != "access":
            raise UnauthorizedException("Invalid token type")
        return payload
    except JWTError:
        raise UnauthorizedException("Invalid token provided")

