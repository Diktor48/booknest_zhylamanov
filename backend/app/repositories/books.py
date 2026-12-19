from sqlalchemy import func, select

from app.models import Book, BookGenre, Genre, Loan


def borrowed(book_id):
    return (
        select(func.coalesce(func.sum(Loan.copies), 0))
        .where(Loan.book_id == book_id, Loan.returned_at.is_(None))
        .scalar_subquery()
    )


def listing(db, author_id=None):
    stmt = select(Book).order_by(Book.id)
    if author_id is not None:
        stmt = stmt.where(Book.author_id == author_id)
    return db.scalars(stmt).all()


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
