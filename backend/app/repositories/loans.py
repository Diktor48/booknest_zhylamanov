from sqlalchemy import select

from app.models import Loan


def visible(db, owner_id, loan_id=None, *, lock=False):
    stmt = select(Loan)
    if owner_id is not None:
        stmt = stmt.where(Loan.user_id == owner_id)
    if loan_id is None:
        return db.scalars(stmt.order_by(Loan.issued_at.desc(), Loan.id)).all()
    stmt = stmt.where(Loan.id == loan_id)
    return db.scalar(stmt.with_for_update() if lock else stmt)
