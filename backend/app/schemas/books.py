import re
from typing import Annotated, Any, Literal

from pydantic import ConfigDict, Field, field_validator
from pydantic.experimental.missing_sentinel import MISSING

from app.schemas.common import ApiModel, LongText, Text

type Genre = Literal["scifi", "history", "poetry", "cs", "classic"]

AuthorId = Annotated[int, Field(gt=0, description="Identifier of an existing author")]
Year = Annotated[int, Field(ge=1, le=2100, description="Publication year")]
Rating = Annotated[float, Field(ge=0, le=5, description="Catalog rating out of five")]
Isbn = Annotated[
    str, Field(min_length=13, max_length=13, description="ISBN-10 or ISBN-13, stored as ISBN-13")
]
BOOK_EXAMPLE = {
    "title": "The Awakening",
    "author_id": 1,
    "genre": "classic",
    "isbn": "9780142437230",
    "available": True,
    "year": 1899,
    "rating": None,
    "description": None,
}


def isbn13_check_digit(stem: str) -> str:
    weighted = sum(int(digit) * (1 if index % 2 == 0 else 3) for index, digit in enumerate(stem))
    return str(-weighted % 10)


class BookIsbnValidation(ApiModel):
    @field_validator("isbn", mode="before", check_fields=False, json_schema_input_type=str)
    @classmethod
    def normalize_isbn(cls, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        isbn = value.replace("-", "").replace(" ", "").upper()
        if re.fullmatch(r"[0-9]{9}[0-9X]", isbn):
            digits = [int(char) if char != "X" else 10 for char in isbn]
            if sum((10 - index) * digit for index, digit in enumerate(digits)) % 11 == 0:
                stem = "978" + isbn[:9]
                return stem + isbn13_check_digit(stem)
        elif re.fullmatch(r"(?:978|979)[0-9]{10}", isbn):
            if isbn[-1] == isbn13_check_digit(isbn[:-1]):
                return isbn
        raise ValueError("ISBN must be a valid ISBN-10 or ISBN-13 with a matching check digit")


class BookCreate(BookIsbnValidation):
    model_config = ConfigDict(json_schema_extra={"examples": [BOOK_EXAMPLE]})

    title: Text
    author_id: AuthorId
    genre: Genre
    isbn: Isbn
    available: bool = True
    year: Year | None = None
    rating: Rating | None = None
    description: LongText | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, title: str) -> str:
        if not any(char.isalnum() for char in title):
            raise ValueError("Title must contain at least one letter or number")
        return title


class BookUpdate(BookCreate):
    model_config = ConfigDict(json_schema_extra={"examples": [{"available": False}]})

    title: Text | MISSING = MISSING
    author_id: AuthorId | MISSING = MISSING
    genre: Genre | MISSING = MISSING
    isbn: Isbn | MISSING = MISSING
    available: bool | MISSING = MISSING
    year: Year | None | MISSING = MISSING
    rating: Rating | None | MISSING = MISSING
    description: LongText | None | MISSING = MISSING


class BookRead(BookCreate):
    author_name: str
    genres: list[Genre]
    enabled: bool
    id: Annotated[int, Field(gt=0, description="Book identifier")]

    model_config = ConfigDict(
        frozen=True, json_schema_extra={"examples": [{"id": 5, **BOOK_EXAMPLE}]}
    )
