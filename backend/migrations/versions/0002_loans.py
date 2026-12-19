"""Index overdue loans and reader history."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.create_index(
        "loans_open_due_idx",
        "loans",
        ["due_date", "id"],
        postgresql_where=sa.text("returned_at IS NULL"),
    )
    op.create_index(
        "loans_reader_history_idx", "loans", ["user_id", sa.text("issued_at DESC"), "id"]
    )


def downgrade():
    op.drop_index("loans_reader_history_idx")
    op.drop_index("loans_open_due_idx")
