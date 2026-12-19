from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    database_url: SecretStr
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    @field_validator("cors_origins")
    @classmethod
    def explicit_origins(cls, values):
        if any("*" in item or not item.startswith(("http://", "https://")) for item in values):
            raise ValueError("Use explicit HTTP origins")
        return values


settings = Settings()
engine = create_engine(
    settings.database_url.get_secret_value(), pool_pre_ping=True, hide_parameters=True
)
SessionFactory = sessionmaker(engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    with SessionFactory() as session:
        yield session


DB = Annotated[Session, Depends(get_db)]
