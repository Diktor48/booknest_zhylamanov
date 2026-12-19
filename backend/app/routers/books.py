from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.pagination import PageParams
from app.core.responses import PROTECTED, Page, error_response
from app.database import DB
from app.dependencies import librarian
from app.models import Book
from app.schemas.books import BookCreate, BookRead, BookUpdate, Genre
from app.services import catalog
from app.services.catalog import BookSort

router = APIRouter(prefix="/books", tags=["Books"])
BookId = Annotated[int, Path(gt=0, description="Book identifier")]
BOOK_NOT_FOUND = "Book not found"
ISBN_CONFLICT = "A book with this ISBN already exists"


@router.get("", response_model=Page[BookRead], status_code=200, summary="List books")
def list_books(
    db: DB,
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
    return catalog.list_books(db, pagination, q, genre, available_only, sort)


@router.get(
    "/{id}",
    response_model=BookRead,
    status_code=200,
    responses={404: error_response(BOOK_NOT_FOUND)},
    summary="Get a book",
)
def get_book(db: DB, id: BookId) -> BookRead:
    """Look up one book by its identifier."""
    return catalog.get_book(db, id)


@router.post(
    "",
    dependencies=[Depends(librarian)],
    response_model=BookRead,
    status_code=201,
    responses={**PROTECTED, 409: error_response(ISBN_CONFLICT)},
    summary="Create a book",
)
def create_book(db: DB, data: BookCreate) -> BookRead:
    """Add a book with a unique ISBN and an existing author."""
    return catalog.save_book(db, data)


@router.patch(
    "/{id}",
    dependencies=[Depends(librarian)],
    response_model=BookRead,
    status_code=200,
    responses={
        **PROTECTED,
        404: error_response(BOOK_NOT_FOUND),
        409: error_response(ISBN_CONFLICT),
    },
    summary="Update a book",
)
def update_book(db: DB, id: BookId, data: BookUpdate) -> BookRead:
    """Apply the supplied fields and retain the values of omitted fields."""
    return catalog.save_book(db, data, id)


@router.delete(
    "/{id}",
    dependencies=[Depends(librarian)],
    status_code=204,
    response_class=Response,
    responses={
        **PROTECTED,
        404: error_response(BOOK_NOT_FOUND),
        409: error_response("Book has loan history"),
    },
    summary="Delete a book",
)
def delete_book(db: DB, id: BookId) -> None:
    """Remove the book from the catalog."""
    catalog.delete(db, Book, id)
