from app.repositories.catalog import Catalog, DuplicateIsbn, MissingAuthor, MissingBook, catalog
from app.schemas.books import BookCreate, BookRead, BookUpdate


class BookRepository:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    def list(self) -> list[BookRead]:
        with self.catalog.lock:
            return list(self.catalog.books.values())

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
