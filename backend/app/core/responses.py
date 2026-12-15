from pydantic import BaseModel, Field


class Page[T](BaseModel):
    items: list[T]
    total: int = Field(ge=0, description="Number of matching resources before pagination")
    page: int = Field(ge=1, description="Requested page")
    size: int = Field(ge=1, description="Requested page size")


def paginate[T](items: list[T], page: int, size: int) -> Page[T]:
    start = (page - 1) * size
    return Page[T](items=items[start : start + size], total=len(items), page=page, size=size)


class ErrorDetail(BaseModel):
    detail: str


def error_response(message: str) -> dict[str, object]:
    return {
        "model": ErrorDetail,
        "description": message,
        "content": {"application/json": {"example": {"detail": message}}},
    }
