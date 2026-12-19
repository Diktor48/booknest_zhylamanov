from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.pagination import PageParams
from app.core.responses import PROTECTED, Page, error_response
from app.database import DB
from app.dependencies import librarian
from app.models import Author
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead
from app.services import catalog

router = APIRouter(prefix="/authors", tags=["Authors"])
AuthorId = Annotated[int, Path(gt=0, description="Author identifier")]
AUTHOR_NOT_FOUND = "Author not found"
AUTHOR_LINKED = "Author still has books in the catalog"


@router.get("", response_model=Page[AuthorRead], status_code=200, summary="List authors")
def list_authors(
    db: DB,
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=160, description="Search author names")] = None,
    sort: Annotated[Literal["id", "name"], Query(description="Sort by ID or name")] = "id",
) -> Page[AuthorRead]:
    """Search names case-insensitively and return the requested page."""
    return catalog.list_authors(db, pagination, q, sort)


@router.get(
    "/{id}",
    response_model=AuthorRead,
    status_code=200,
    responses={404: error_response(AUTHOR_NOT_FOUND)},
    summary="Get an author",
)
def get_author(db: DB, id: AuthorId) -> AuthorRead:
    """Look up one author by identifier."""
    return catalog.get_author(db, id)


@router.post(
    "",
    dependencies=[Depends(librarian)],
    responses=PROTECTED,
    response_model=AuthorRead,
    status_code=201,
    summary="Create an author",
)
def create_author(db: DB, data: AuthorCreate) -> AuthorRead:
    """Add an author to the catalog."""
    return catalog.save_author(db, data)


@router.patch(
    "/{id}",
    dependencies=[Depends(librarian)],
    response_model=AuthorRead,
    status_code=200,
    responses={**PROTECTED, 404: error_response(AUTHOR_NOT_FOUND)},
    summary="Update an author",
)
def update_author(db: DB, id: AuthorId, data: AuthorUpdate) -> AuthorRead:
    """Apply the supplied fields and retain the values of omitted fields."""
    return catalog.save_author(db, data, id)


@router.delete(
    "/{id}",
    dependencies=[Depends(librarian)],
    status_code=204,
    response_class=Response,
    responses={
        **PROTECTED,
        404: error_response(AUTHOR_NOT_FOUND),
        409: error_response(AUTHOR_LINKED),
    },
    summary="Delete an author",
)
def delete_author(db: DB, id: AuthorId) -> None:
    """Delete the author if the catalog has no books linked to that author."""
    catalog.delete(db, Author, id)


@router.get(
    "/{id}/books",
    response_model=Page[BookRead],
    status_code=200,
    responses={404: error_response(AUTHOR_NOT_FOUND)},
    summary="List an author's books",
)
def list_author_books(
    db: DB,
    id: AuthorId,
    pagination: PageParams,
) -> Page[BookRead]:
    """Return a page of books by this author, in ascending ID order."""
    return catalog.list_books(db, pagination, author_id=id)
