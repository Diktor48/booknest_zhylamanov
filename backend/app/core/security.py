from datetime import UTC, datetime, timedelta
from typing import Literal

import bcrypt
import jwt
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class SigningSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    access_seconds: int = Field(default=900, ge=1, le=900)
    secret_key: SecretStr = Field(min_length=32)


_settings = SigningSettings()
_key = _settings.secret_key.get_secret_value()
type TokenKind = Literal["access", "refresh"]
LIFETIME = {"access": timedelta(seconds=_settings.access_seconds), "refresh": timedelta(days=7)}
CLAIMS = {"sub", "role", "exp", "iat", "type"}


def validate_password(value: str) -> str:
    if not (
        len(value) >= 8
        and len(value.encode()) <= 72
        and any(c.isalpha() for c in value)
        and any(c.isdigit() for c in value)
    ):
        raise ValueError("Use letters and digits, at least 8 characters, at most 72 UTF-8 bytes")
    return value


def hash_password(value: str) -> str:
    return bcrypt.hashpw(validate_password(value).encode(), bcrypt.gensalt(rounds=12)).decode()


def verify_password(value: str, digest: str) -> bool:
    try:
        return len(value.encode()) <= 72 and bcrypt.checkpw(value.encode(), digest.encode())
    except ValueError:
        return False


def issue_token(user_id: int, role: str, kind: TokenKind) -> str:
    now = datetime.now(UTC)
    return jwt.encode(
        {"sub": str(user_id), "role": role, "iat": now, "exp": now + LIFETIME[kind], "type": kind},
        _key,
        algorithm="HS256",
    )


def subject(token: str, kind: TokenKind) -> int:
    try:
        data = jwt.decode(token, _key, algorithms=["HS256"], options={"require": list(CLAIMS)})
        if (
            set(data) != CLAIMS
            or data["type"] != kind
            or data["role"] not in ("member", "librarian")
            or type(data["exp"]) is not int
            or type(data["iat"]) is not int
            or data["exp"] - data["iat"] != int(LIFETIME[kind].total_seconds())
            or not isinstance(data["sub"], str)
            or not data["sub"].isdecimal()
            or not 0 < int(data["sub"]) <= 2147483647
        ):
            raise jwt.InvalidTokenError()
        return int(data["sub"])
    except (TypeError, ValueError, OverflowError) as exc:
        raise jwt.InvalidTokenError() from exc
