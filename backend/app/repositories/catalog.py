from sqlalchemy import select
from sqlalchemy.orm import Session


def fetch[T](db: Session, model: type[T], key: int, *, lock=False) -> T | None:
    query = select(model).where(model.id == key)
    return db.scalar(query.with_for_update() if lock else query)


def save(db: Session, item):
    db.add(item)
    db.flush()


def remove(db: Session, item):
    db.delete(item)
    db.flush()
