from fastapi import APIRouter, FastAPI
from pydantic import BaseModel, Field

from app.config import API_PREFIX, API_TITLE, API_VERSION
from app.core.logging import RequestLoggingMiddleware
from app.routers import authors, books, loans

app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description="Browse and manage the BookNest catalog of books and authors.",
    openapi_tags=[
        {"name": "System", "description": "Service health"},
        {"name": "Books", "description": "Book catalog operations"},
        {"name": "Authors", "description": "Author and bibliography operations"},
    ],
)
app.add_middleware(RequestLoggingMiddleware)
api = APIRouter(prefix=API_PREFIX)


class HealthRead(BaseModel):
    status: str = Field(examples=["ok"])


@app.get("/health", tags=["System"], summary="Check service health", status_code=200)
def health() -> HealthRead:
    """Return the status of the running application."""
    return HealthRead(status="ok")


api.include_router(books.router)
api.include_router(authors.router)
api.include_router(loans.router)
app.include_router(api)
