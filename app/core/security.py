import asyncio
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import InvalidTokenException, TokenExpiredException


def _hash_password_sync(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def _verify_password_sync(plain_password: str, hashed_password: str) -> bool:
    raw = plain_password.encode("utf-8")
    if len(raw) > 72:
        return False
    try:
        return bcrypt.checkpw(raw, hashed_password.encode("utf-8"))
    except ValueError:
        return False


async def hash_password(password: str) -> str:
    return await asyncio.to_thread(_hash_password_sync, password)


async def verify_password(plain_password: str, hashed_password: str) -> bool:
    return await asyncio.to_thread(_verify_password_sync, plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.TOKEN_ALGORITHM)


def create_refresh_token(data: dict) -> tuple[str, str, datetime]:
    to_encode = data.copy()
    jti = uuid4().hex
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    to_encode.update({"exp": expire, "type": "refresh", "jti": jti})
    token = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.TOKEN_ALGORITHM)
    return token, jti, expire


def _decode_token(token: str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.TOKEN_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise TokenExpiredException("Срок действия токена истёк")
    except jwt.InvalidTokenError:
        raise InvalidTokenException("Невалидный токен")

    if payload.get("type") != expected_type:
        raise InvalidTokenException("Неверный тип токена")
    return payload


def decode_access_token(token: str) -> dict:
    return _decode_token(token, expected_type="access")


def decode_refresh_token(token: str) -> dict:
    payload = _decode_token(token, expected_type="refresh")
    if not payload.get("jti") or payload.get("user_id") is None:
        raise InvalidTokenException("Невалидный refresh-токен")
    return payload
