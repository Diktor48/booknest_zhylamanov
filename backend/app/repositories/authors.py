from app.repositories.catalog import Catalog, MissingAuthor, catalog
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead


class AuthorHasBooks(ValueError):
    pass


class AuthorRepository:
    def __init__(self, catalog: Catalog) -> None:
        self.catalog = catalog

    def list_authors(self) -> list[AuthorRead]:
        with self.catalog.lock:
            return list(self.catalog.authors.values())

    def get(self, author_id: int) -> AuthorRead:
        with self.catalog.lock:
            try:
                return self.catalog.authors[author_id]
            except KeyError as error:
                raise MissingAuthor(author_id) from error

    def create(self, data: AuthorCreate) -> AuthorRead:
        with self.catalog.lock:
            author = AuthorRead(id=next(self.catalog.author_ids), **data.model_dump())
            self.catalog.authors[author.id] = author
            return author

    def update(self, author_id: int, data: AuthorUpdate) -> AuthorRead:
        with self.catalog.lock:
            current = self.get(author_id)
            updated = current.model_copy(update=data.model_dump(exclude_unset=True))
            self.catalog.authors[author_id] = updated
            return updated

    def delete(self, author_id: int) -> None:
        with self.catalog.lock:
            self.get(author_id)
            if any(book.author_id == author_id for book in self.catalog.books.values()):
                raise AuthorHasBooks(author_id)
            del self.catalog.authors[author_id]

    def list_books(self, author_id: int) -> list[BookRead]:
        with self.catalog.lock:
            self.get(author_id)
            return [book for book in self.catalog.books.values() if book.author_id == author_id]


authors = AuthorRepository(catalog)
