from sqlalchemy import func, select

from app.models import Author


def listing(db, page, q, sort):
    stmt = select(Author)
    if q:
        stmt = stmt.where(Author.name.icontains(q, autoescape=True))
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    if sort == "name":
        stmt = stmt.order_by(func.lower(Author.name))
    return db.scalars(stmt.order_by(Author.id).limit(page.size).offset(page.offset)).all(), total
