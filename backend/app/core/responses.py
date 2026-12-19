from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class Page[T](BaseModel):
    items: list[T]
    total: int = Field(ge=0, description="Number of matching resources before pagination")
    page: int = Field(ge=1, description="Requested page")
    size: int = Field(ge=1, description="Requested page size")


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: list[dict]
    request_id: str


def failure(scope, status, detail=None, headers=None):
    codes = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        422: "VALIDATION_ERROR",
        500: "INTERNAL_ERROR",
    }
    issues = []
    if isinstance(detail, list):
        for item in detail:
            loc = item.get("loc", [])
            issues.append({"loc": loc, "type": item["type"], "msg": "Проверьте значение поля."})
    message = (
        detail
        if isinstance(detail, str) and status < 500
        else ("Проверьте введённые данные." if status == 422 else "Не удалось выполнить запрос.")
    )
    data = ErrorDetail(
        code=codes.get(status, "HTTP_ERROR"),
        message=message,
        details=issues,
        request_id=scope["request_id"],
    )
    return JSONResponse(data.model_dump(), status_code=status, headers=headers)


def error_response(message: str) -> dict[str, object]:
    return {
        "model": ErrorDetail,
        "description": message,
    }


PROTECTED = {
    401: error_response("Authentication required"),
    403: error_response("Insufficient permissions"),
}
