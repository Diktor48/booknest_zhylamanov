from fastapi import APIRouter, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError

from app.config import API_PREFIX, API_TITLE, API_VERSION
from app.core.logging import RequestLoggingMiddleware
from app.database import settings
from app.routers import auth, authors, books, loans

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
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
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
app.include_router(auth.router)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # Never echo request bodies, rejected passwords or token values.
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {"loc": e["loc"], "msg": "Invalid input", "type": e["type"]} for e in exc.errors()
            ]
        },
    )


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    return JSONResponse(status_code=500, content={"detail": "Database operation failed"})
