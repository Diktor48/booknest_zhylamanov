from sqlalchemy import select

from app.models import Author


def listing(db):
    return db.scalars(select(Author).order_by(Author.id)).all()
