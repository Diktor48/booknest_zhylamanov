"""Disable legacy accounts until credentials are provisioned."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"


def upgrade():
    op.add_column("users", sa.Column("password_hash", sa.Text()))
    op.add_column(
        "users", sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.false())
    )
    op.create_check_constraint(
        "users_active_hash", "users", "NOT is_active OR password_hash IS NOT NULL"
    )
    op.drop_constraint("users_role_allowed", "users")
    op.execute("UPDATE users SET role='member' WHERE role IN ('reader','admin')")
    op.alter_column("users", "role", server_default="member")
    op.create_check_constraint("users_role_allowed", "users", "role IN ('member','librarian')")


def downgrade():
    op.drop_constraint("users_role_allowed", "users")
    op.execute("UPDATE users SET role='reader' WHERE role='member'")
    op.alter_column("users", "role", server_default="reader")
    op.create_check_constraint(
        "users_role_allowed", "users", "role IN ('reader','librarian','admin')"
    )
    op.drop_constraint("users_active_hash", "users")
    op.drop_column("users", "is_active")
    op.drop_column("users", "password_hash")
