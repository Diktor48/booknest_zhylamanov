from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.core.responses import Page, error_response, paginate
from app.repositories.books import books
from app.repositories.catalog import DuplicateIsbn, MissingAuthor, MissingBook
from app.schemas.books import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["Books"])
BookId = Annotated[int, Path(gt=0, description="Book identifier")]
BOOK_NOT_FOUND = "Book not found"
ISBN_CONFLICT = "A book with this ISBN already exists"
UNKNOWN_AUTHOR = "Author does not exist"


@router.get("", response_model=Page[BookRead], status_code=200, summary="List books")
def list_books(
    page: Annotated[int, Query(ge=1, description="Page number, starting at 1")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 20,
) -> Page[BookRead]:
    """Return a page from the catalog."""
    return paginate(books.list(), page, size)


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
        raise HTTPException(422, UNKNOWN_AUTHOR) from error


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
        raise HTTPException(422, UNKNOWN_AUTHOR) from error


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
