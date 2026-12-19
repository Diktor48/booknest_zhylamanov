from contextlib import contextmanager
from typing import Literal

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.models import Author, Book
from app.repositories import authors, books, catalog
from app.schemas.authors import AuthorRead
from app.schemas.books import BookRead

type BookSort = Literal["id", "title", "year", "rating"]


def unknown_author():
    return HTTPException(
        422, [{"loc": ["body", "author_id"], "msg": "Author does not exist", "type": "value_error"}]
    )


@contextmanager
def transaction(db, *, deleting=False):
    try:
        with db.get_transaction() or db.begin():
            yield
    except IntegrityError as exc:
        name = exc.orig.diag.constraint_name
        if name == "books_author_fk" and not deleting:
            raise unknown_author() from None
        message = {
            "books_isbn_key": "A book with this ISBN already exists",
            "books_author_fk": "Author still has books in the catalog",
            "loans_book_fk": "Book has loan history",
        }.get(name, "Data conflict")
        raise HTTPException(409, message) from None


def require(db, model, key, *, lock=False):
    obj = catalog.fetch(db, model, key, lock=lock)
    if obj is None:
        raise HTTPException(404, f"{model.__name__} not found")
    return obj


def author_read(author):
    return AuthorRead.model_validate(author, from_attributes=True)


def book_read(db, book, available=None):
    primary = next((link for link in book.genre_links if link.is_primary), None)
    if primary is None:
        raise HTTPException(409, "Book has no primary genre")
    return BookRead(
        id=book.id,
        title=book.title,
        author_id=book.author_id,
        isbn=book.isbn,
        year=book.year,
        rating=book.rating,
        description=book.description,
        genre=primary.genre.code,
        genres=sorted(link.genre.code for link in book.genre_links),
        author_name=book.author.name,
        enabled=book.enabled,
        available=available
        if available is not None
        else book.enabled and books.in_use(db, book.id) < book.total_copies,
    )


def get_author(db, key):
    return author_read(require(db, Author, key))


def get_book(db, key):
    return book_read(db, require(db, Book, key))


def save_author(db, data, key=None):
    with transaction(db):
        obj = Author() if key is None else require(db, Author, key, lock=True)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(obj, field, value)
        catalog.save(db, obj)
        return author_read(obj)


def save_book(db, data, key=None):
    with transaction(db):
        obj = Book() if key is None else require(db, Book, key, lock=True)
        fields = data.model_dump(exclude_unset=True)
        if "author_id" in fields and catalog.fetch(db, Author, fields["author_id"]) is None:
            raise unknown_author()
        genre = fields.pop("genre", None)
        if "available" in fields:
            obj.enabled = fields.pop("available")
        for field, value in fields.items():
            setattr(obj, field, value)
        catalog.save(db, obj)
        if genre and not books.assign_genre(db, obj, genre):
            raise HTTPException(409, "Genre catalog is not initialized")
        return book_read(db, obj)


def delete(db, model, key):
    with transaction(db, deleting=True):
        catalog.remove(db, require(db, model, key, lock=True))


def list_authors(db, pagination, q, sort):
    rows, total = authors.listing(db, pagination, (q or "").strip(), sort)
    return pagination.result([author_read(a) for a in rows], total)


def list_books(db, pagination, q=None, genre=None, available_only=False, sort="id", author_id=None):
    if author_id:
        require(db, Author, author_id)
    rows, total = books.listing(
        db, pagination, (q or "").strip(), genre, available_only, sort, author_id
    )
    return pagination.result([book_read(db, b, available) for b, available in rows], total)
