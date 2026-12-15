from typing import Literal

from app.repositories.catalog import Catalog, DuplicateIsbn, MissingAuthor, MissingBook, catalog
from app.schemas.books import BookCreate, BookRead, BookUpdate, Genre

type BookSort = Literal["id", "title", "year", "rating"]


class BookRepository:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    def search(
        self, query: str, genre: Genre | None, available_only: bool, sort: BookSort
    ) -> list[BookRead]:
        isbn_term = query.replace("-", "").replace(" ", "")
        with self.catalog.lock:
            matches = [
                book
                for book in self.catalog.books.values()
                if (genre is None or book.genre == genre)
                and (not available_only or book.available)
                and (
                    query in book.title.casefold()
                    or query in self.catalog.authors[book.author_id].name.casefold()
                    or (isbn_term and isbn_term in book.isbn)
                )
            ]
        match sort:
            case "title":
                matches.sort(key=lambda book: (book.title.casefold(), book.id))
            case "year":
                matches.sort(key=lambda book: (-(book.year or 0), book.id))
            case "rating":
                matches.sort(key=lambda book: (book.rating is None, -(book.rating or 0), book.id))
        return matches

    def get(self, book_id: int) -> BookRead:
        with self.catalog.lock:
            try:
                return self.catalog.books[book_id]
            except KeyError as error:
                raise MissingBook(book_id) from error

    def create(self, data: BookCreate) -> BookRead:
        with self.catalog.lock:
            self._validate_links(data.author_id, data.isbn)
            book = BookRead(id=next(self.catalog.book_ids), **data.model_dump())
            self.catalog.books[book.id] = book
            return book

    def update(self, book_id: int, data: BookUpdate) -> BookRead:
        with self.catalog.lock:
            current = self.get(book_id)
            updated = current.model_copy(update=data.model_dump(exclude_unset=True))
            self._validate_links(updated.author_id, updated.isbn, book_id)
            self.catalog.books[book_id] = updated
            return updated

    def delete(self, book_id: int) -> None:
        with self.catalog.lock:
            try:
                del self.catalog.books[book_id]
            except KeyError as error:
                raise MissingBook(book_id) from error

    def _validate_links(self, author_id: int, isbn: str, book_id: int | None = None) -> None:
        if author_id not in self.catalog.authors:
            raise MissingAuthor(author_id)
        if any(book.isbn == isbn and book.id != book_id for book in self.catalog.books.values()):
            raise DuplicateIsbn(isbn)


books = BookRepository(catalog)
