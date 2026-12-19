from pydantic import BaseModel, Field


class Page[T](BaseModel):
    items: list[T]
    total: int = Field(ge=0, description="Number of matching resources before pagination")
    page: int = Field(ge=1, description="Requested page")
    size: int = Field(ge=1, description="Requested page size")


class ErrorDetail(BaseModel):
    detail: str


def error_response(message: str) -> dict[str, object]:
    return {
        "model": ErrorDetail,
        "description": message,
        "content": {"application/json": {"example": {"detail": message}}},
    }


PROTECTED = {
    401: error_response("Authentication required"),
    403: error_response("Insufficient permissions"),
}
