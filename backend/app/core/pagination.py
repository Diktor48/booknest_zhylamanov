from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query

from app.core.responses import Page


@dataclass(frozen=True)
class Pagination:
    page: int
    size: int

    @property
    def offset(self):
        return min((self.page - 1) * self.size, 2**63 - 1)

    def result[T](self, items: list[T], total: int) -> Page[T]:
        return Page[T](items=items, total=total, page=self.page, size=self.size)


def pagination(
    page: Annotated[int, Query(ge=1, description="Page number, starting at 1")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page (maximum 100)")] = 20,
) -> Pagination:
    return Pagination(page, size)


PageParams = Annotated[Pagination, Depends(pagination)]
