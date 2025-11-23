"""add payment_instrument column

Revision ID: 002
Revises: 001
Create Date: 2024-11-22
"""

from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "offers", sa.Column("payment_instrument", sa.String(50), nullable=True)
    )
    op.create_index("idx_payment_instrument", "offers", ["payment_instrument"])


def downgrade() -> None:
    op.drop_index("idx_payment_instrument", table_name="offers")
    op.drop_column("offers", "payment_instrument")
