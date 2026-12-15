from fastapi import APIRouter, FastAPI

from app.config import API_PREFIX, API_TITLE, API_VERSION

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
api = APIRouter(prefix=API_PREFIX)


@app.get("/health", tags=["System"], summary="Check service health")
def health() -> dict[str, str]:
    """Return the status of the running application."""
    return {"status": "ok"}


app.include_router(api)
