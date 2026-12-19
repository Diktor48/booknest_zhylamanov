from datetime import date
from typing import Self
from uuid import UUID

from pydantic import Field, model_validator

from app.schemas.common import ApiModel


class LoanCreate(ApiModel):
    user_id: int | None = Field(default=None, gt=0)
    book_id: int = Field(gt=0)
    issued_at: date = Field(default_factory=date.today)
    due_date: date
    copies: int = Field(default=1, ge=1, le=3, strict=True)
    note: str | None = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.issued_at > date.today() or self.due_date <= self.issued_at:
            raise ValueError("Issue date cannot be in the future and must precede due date")
        return self


class LoanRead(LoanCreate):
    user_id: int
    id: UUID
    returned_at: date | None
