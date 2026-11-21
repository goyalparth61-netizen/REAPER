"""Add unique usernames while preserving existing user records.

Revision ID: 002_usernames
Revises: 001_initial_schema
"""
from alembic import op
import sqlalchemy as sa

revision = "002_usernames"
down_revision = "001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("username", sa.String(length=100), nullable=True))
    bind = op.get_bind()
    rows = bind.execute(sa.text("SELECT id, email FROM users")).mappings().all()
    for row in rows:
        base = (row["email"].split("@", 1)[0] or "user").lower()[:80]
        suffix = str(row["id"]).replace("-", "")[:8].lower()
        bind.execute(
            sa.text("UPDATE users SET username = :username WHERE id = :id"),
            {"username": f"{base}-{suffix}", "id": row["id"]},
        )
    op.create_index("ix_users_username", "users", ["username"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_users_username", table_name="users")
    op.drop_column("users", "username")
