from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.core.responses import Page, error_response, paginate
from app.repositories.authors import AuthorHasBooks, authors
from app.repositories.catalog import MissingAuthor
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead

router = APIRouter(prefix="/authors", tags=["Authors"])
AuthorId = Annotated[int, Path(gt=0, description="Author identifier")]
AUTHOR_NOT_FOUND = "Author not found"
AUTHOR_LINKED = "Author still has books in the catalog"


@router.get("", response_model=Page[AuthorRead], status_code=200, summary="List authors")
def list_authors(
    q: Annotated[str | None, Query(max_length=160, description="Search author names")] = None,
    sort: Annotated[Literal["id", "name"], Query(description="Sort by ID or name")] = "id",
    page: Annotated[int, Query(ge=1, description="Page number, starting at 1")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
) -> Page[AuthorRead]:
    """Search names case-insensitively and return the requested page."""
    term = q.strip().casefold() if q else ""
    matches = [author for author in authors.list_authors() if term in author.name.casefold()]
    if sort == "name":
        matches.sort(key=lambda author: (author.name.casefold(), author.id))
    return paginate(matches, page, size)


@router.get(
    "/{id}",
    response_model=AuthorRead,
    status_code=200,
    responses={404: error_response(AUTHOR_NOT_FOUND)},
    summary="Get an author",
)
def get_author(id: AuthorId) -> AuthorRead:
    """Look up one author by identifier."""
    try:
        return authors.get(id)
    except MissingAuthor as error:
        raise HTTPException(404, AUTHOR_NOT_FOUND) from error


@router.post("", response_model=AuthorRead, status_code=201, summary="Create an author")
def create_author(data: AuthorCreate) -> AuthorRead:
    """Add an author to the catalog."""
    return authors.create(data)


@router.patch(
    "/{id}",
    response_model=AuthorRead,
    status_code=200,
    responses={404: error_response(AUTHOR_NOT_FOUND)},
    summary="Update an author",
)
def update_author(id: AuthorId, data: AuthorUpdate) -> AuthorRead:
    """Apply the supplied fields and retain the values of omitted fields."""
    try:
        return authors.update(id, data)
    except MissingAuthor as error:
        raise HTTPException(404, AUTHOR_NOT_FOUND) from error


@router.delete(
    "/{id}",
    status_code=204,
    response_class=Response,
    responses={404: error_response(AUTHOR_NOT_FOUND), 409: error_response(AUTHOR_LINKED)},
    summary="Delete an author",
)
def delete_author(id: AuthorId) -> None:
    """Delete the author if the catalog has no books linked to that author."""
    try:
        authors.delete(id)
    except MissingAuthor as error:
        raise HTTPException(404, AUTHOR_NOT_FOUND) from error
    except AuthorHasBooks as error:
        raise HTTPException(409, AUTHOR_LINKED) from error


@router.get(
    "/{id}/books",
    response_model=Page[BookRead],
    status_code=200,
    responses={404: error_response(AUTHOR_NOT_FOUND)},
    summary="List an author's books",
)
def list_author_books(
    id: AuthorId,
    page: Annotated[int, Query(ge=1, description="Page number, starting at 1")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
) -> Page[BookRead]:
    """Return a page of books by this author, in ascending ID order."""
    try:
        return paginate(authors.list_books(id), page, size)
    except MissingAuthor as error:
        raise HTTPException(404, AUTHOR_NOT_FOUND) from error
