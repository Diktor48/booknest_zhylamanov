from fastapi import APIRouter, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from app.config import API_PREFIX, API_TITLE, API_VERSION
from app.core.logging import RequestLoggingMiddleware
from app.core.responses import ErrorDetail, failure
from app.database import settings
from app.routers import auth, authors, books, loans

app = FastAPI(
    responses={422: {"model": ErrorDetail}, 500: {"model": ErrorDetail}},
    title=API_TITLE,
    version=API_VERSION,
    description="Browse and manage the BookNest catalog of books and authors.",
    openapi_tags=[
        {"name": "System", "description": "Service health"},
        {"name": "Books", "description": "Book catalog operations"},
        {"name": "Authors", "description": "Author and bibliography operations"},
    ],
)
app.add_middleware(
    CORSMiddleware,
    expose_headers=["X-Request-ID"],
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
app.add_middleware(RequestLoggingMiddleware)
api = APIRouter(prefix=API_PREFIX)


class HealthRead(BaseModel):
    status: str = Field(examples=["ok"])
    version: str = API_VERSION


@app.get("/health", tags=["System"], summary="Check service health", status_code=200)
def health() -> HealthRead:
    """Return the status of the running application."""
    return HealthRead(status="ok")


api.include_router(books.router)
api.include_router(authors.router)
api.include_router(loans.router)
app.include_router(api)
app.include_router(auth.router)


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return failure(request.scope, exc.status_code, exc.detail, exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return failure(request.scope, 422, exc.errors())


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    return failure(request.scope, 500)
