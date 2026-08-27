from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )


def create_access_token(
    data: dict,
    expires_minutes: int | None = None,
) -> str:

    payload = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=(
            expires_minutes
            if expires_minutes is not None
            else settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
        )
    )

    payload["exp"] = expire

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict:

    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )

    except JWTError as exc:
        raise ValueError(
            "Token không hợp lệ hoặc đã hết hạn"
        ) from exc




def create_refresh_token(
    data: dict,
    expires_days: int | None = None,
) -> str:

    payload = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        days=(
            expires_days
            if expires_days is not None
            else settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
    )

    payload["exp"] = expire
    payload["token_type"] = "refresh"

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_refresh_token(token: str) -> dict:

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )


        if payload.get("token_type") != "refresh":
            raise ValueError("Không phải Refresh Token")

        return payload

    except JWTError as exc:
        raise ValueError(
            "Refresh token không hợp lệ hoặc đã hết hạn"
        ) from exc