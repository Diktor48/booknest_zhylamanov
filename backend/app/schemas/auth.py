from typing import Literal

from pydantic import EmailStr, SecretStr, field_validator

from app.core.security import validate_password
from app.schemas.common import ApiModel


class Register(ApiModel):
    email: EmailStr
    password: SecretStr

    @field_validator("password")
    @classmethod
    def validate(cls, value: SecretStr) -> SecretStr:
        validate_password(value.get_secret_value())
        return value


class UserRead(ApiModel):
    id: int
    email: str
    role: Literal["member", "librarian"]


class Refresh(ApiModel):
    refresh_token: SecretStr


class Access(ApiModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class Tokens(Access):
    refresh_token: str
