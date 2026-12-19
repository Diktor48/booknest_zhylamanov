from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from app.models import Author, Book, BookGenre, Genre, Loan


def borrowed(book_id):
    return (
        select(func.coalesce(func.sum(Loan.copies), 0))
        .where(Loan.book_id == book_id, Loan.returned_at.is_(None))
        .scalar_subquery()
    )


def listing(db, page, term, genre, available_only, sort, author_id):
    available = Book.enabled & (borrowed(Book.id) < Book.total_copies)
    stmt = select(Book, available)
    if author_id is not None:
        stmt = stmt.where(Book.author_id == author_id)
    if term:
        isbn = term.replace("-", "").replace(" ", "")
        matches = Book.title.icontains(term, autoescape=True) | Author.name.icontains(
            term, autoescape=True
        )
        if isbn:
            matches |= Book.isbn.contains(isbn, autoescape=True)
        stmt = stmt.join(Book.author).where(matches)
    if genre:
        stmt = stmt.where(Book.genres.any(Genre.code == genre))
    if available_only:
        stmt = stmt.where(available)
    total = db.scalar(stmt.with_only_columns(func.count(), maintain_column_froms=True))
    order = {
        "title": func.lower(Book.title),
        "year": Book.year.desc().nullslast(),
        "rating": Book.rating.desc().nullslast(),
    }
    if sort in order:
        stmt = stmt.order_by(order[sort])
    stmt = stmt.options(
        joinedload(Book.author), selectinload(Book.genre_links).selectinload(BookGenre.genre)
    )
    return db.execute(stmt.order_by(Book.id).limit(page.size).offset(page.offset)).all(), total


def in_use(db, key):
    return db.scalar(select(borrowed(key)))


def assign_genre(db, book, code):
    genre = db.scalar(select(Genre).where(Genre.code == code))
    if genre is None:
        return False
    for link in book.genre_links:
        if link.is_primary and link.genre_id != genre.id:
            link.is_primary = False
    db.flush()
    existing = next((link for link in book.genre_links if link.genre_id == genre.id), None)
    if existing:
        existing.is_primary = True
    else:
        book.genre_links.append(BookGenre(genre=genre, is_primary=True))
    db.flush()
    return True
