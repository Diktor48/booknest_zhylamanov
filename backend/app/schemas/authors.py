from typing import Annotated, Any

from pydantic import BeforeValidator, ConfigDict, Field
from pydantic.experimental.missing_sentinel import MISSING

from app.schemas.common import ApiModel, LongText, Text


def collapse_name_whitespace(value: Any) -> Any:
    if isinstance(value, str):
        return " ".join(value.split())
    return value


AuthorName = Annotated[
    Text, BeforeValidator(collapse_name_whitespace), Field(description="Author's display name")
]


class AuthorCreate(ApiModel):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"name": "Kate Chopin", "bio": "American writer"}]}
    )

    name: AuthorName
    bio: LongText | None = Field(None, description="Short biography")


class AuthorUpdate(ApiModel):
    model_config = ConfigDict(json_schema_extra={"examples": [{"bio": "American novelist"}]})

    name: AuthorName | MISSING = MISSING
    bio: Annotated[LongText | None, Field(description="Biography; null clears it")] | MISSING = (
        MISSING
    )


class AuthorRead(AuthorCreate):
    id: Annotated[int, Field(gt=0, description="Author identifier")]

    model_config = ConfigDict(
        frozen=True,
        json_schema_extra={
            "examples": [{"id": 1, "name": "Isaac Asimov", "bio": "Science fiction writer"}]
        },
    )
