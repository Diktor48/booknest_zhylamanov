from itertools import count
from threading import RLock

from app.schemas.authors import AuthorRead
from app.schemas.books import BookRead

AUTHORS = (
    AuthorRead(id=1, name="Isaac Asimov", bio="Science fiction writer"),
    AuthorRead(id=2, name="Jane Austen", bio="English novelist"),
    AuthorRead(id=3, name="Ursula K. Le Guin", bio="American author"),
)

BOOKS = (
    BookRead(
        id=1,
        title="Foundation",
        author_id=1,
        genre="scifi",
        isbn="9780553293357",
        year=1951,
        rating=4.2,
    ),
    BookRead(
        id=2,
        title="Pride and Prejudice",
        author_id=2,
        genre="classic",
        isbn="9780141439518",
        year=1813,
        rating=4.4,
    ),
    BookRead(
        id=3,
        title="Second Foundation",
        author_id=1,
        genre="scifi",
        isbn="9780553293364",
        available=False,
        year=1953,
        rating=4.1,
    ),
    BookRead(
        id=4,
        title="A Wizard of Earthsea",
        author_id=3,
        genre="classic",
        isbn="9780547773742",
        year=1968,
        rating=4.0,
    ),
)


class MissingBook(LookupError):
    pass


class MissingAuthor(LookupError):
    pass


class DuplicateIsbn(ValueError):
    pass


class Catalog:
    def __init__(self) -> None:
        self.lock = RLock()
        self.authors = {author.id: author for author in AUTHORS}
        self.books = {book.id: book for book in BOOKS}
        self.author_ids = count(max(self.authors, default=0) + 1)
        self.book_ids = count(max(self.books, default=0) + 1)


catalog = Catalog()
