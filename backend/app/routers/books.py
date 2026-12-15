from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.core.pagination import PageParams
from app.core.responses import Page, error_response
from app.repositories.books import BookSort, books
from app.repositories.catalog import DuplicateIsbn, MissingAuthor, MissingBook
from app.schemas.books import BookCreate, BookRead, BookUpdate, Genre

router = APIRouter(prefix="/books", tags=["Books"])
BookId = Annotated[int, Path(gt=0, description="Book identifier")]
BOOK_NOT_FOUND = "Book not found"
ISBN_CONFLICT = "A book with this ISBN already exists"
UNKNOWN_AUTHOR = "Author does not exist"
UNKNOWN_AUTHOR_DETAIL = [
    {"loc": ["body", "author_id"], "msg": UNKNOWN_AUTHOR, "type": "value_error"}
]


@router.get("", response_model=Page[BookRead], status_code=200, summary="List books")
def list_books(
    pagination: PageParams,
    q: Annotated[str | None, Query(max_length=160, description="Search title, author, or ISBN")] = (
        None
    ),
    genre: Annotated[Genre | None, Query(description="Limit results to this genre")] = None,
    available_only: Annotated[bool, Query(description="Only return available books")] = False,
    sort: Annotated[
        BookSort, Query(description="Sort by ID, title, descending year, or descending rating")
    ] = "id",
) -> Page[BookRead]:
    """Search and filter the catalog, sort matches, and return the requested page."""
    return pagination.slice(books.search((q or "").strip().casefold(), genre, available_only, sort))


@router.get(
    "/{id}",
    response_model=BookRead,
    status_code=200,
    responses={404: error_response(BOOK_NOT_FOUND)},
    summary="Get a book",
)
def get_book(id: BookId) -> BookRead:
    """Look up one book by its identifier."""
    try:
        return books.get(id)
    except MissingBook as error:
        raise HTTPException(404, BOOK_NOT_FOUND) from error


@router.post(
    "",
    response_model=BookRead,
    status_code=201,
    responses={409: error_response(ISBN_CONFLICT)},
    summary="Create a book",
)
def create_book(data: BookCreate) -> BookRead:
    """Add a book with a unique ISBN and an existing author."""
    try:
        return books.create(data)
    except DuplicateIsbn as error:
        raise HTTPException(409, ISBN_CONFLICT) from error
    except MissingAuthor as error:
        raise HTTPException(422, UNKNOWN_AUTHOR_DETAIL) from error


@router.patch(
    "/{id}",
    response_model=BookRead,
    status_code=200,
    responses={404: error_response(BOOK_NOT_FOUND), 409: error_response(ISBN_CONFLICT)},
    summary="Update a book",
)
def update_book(id: BookId, data: BookUpdate) -> BookRead:
    """Apply the supplied fields and retain the values of omitted fields."""
    try:
        return books.update(id, data)
    except MissingBook as error:
        raise HTTPException(404, BOOK_NOT_FOUND) from error
    except DuplicateIsbn as error:
        raise HTTPException(409, ISBN_CONFLICT) from error
    except MissingAuthor as error:
        raise HTTPException(422, UNKNOWN_AUTHOR_DETAIL) from error


@router.delete(
    "/{id}",
    status_code=204,
    response_class=Response,
    responses={404: error_response(BOOK_NOT_FOUND)},
    summary="Delete a book",
)
def delete_book(id: BookId) -> None:
    """Remove the book from the catalog."""
    try:
        books.delete(id)
    except MissingBook as error:
        raise HTTPException(404, BOOK_NOT_FOUND) from error
