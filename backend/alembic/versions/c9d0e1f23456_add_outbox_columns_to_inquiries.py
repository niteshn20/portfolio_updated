"""add_outbox_columns_to_inquiries

Revision ID: c9d0e1f23456
Revises: b7c8e9d01234
Create Date: 2026-11-23 17:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c9d0e1f23456'
down_revision: Union[str, Sequence[str], None] = 'b7c8e9d01234'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add retry_count, last_attempt_at, and locked_until columns to inquiries table."""
    op.add_column(
        'inquiries',
        sa.Column('retry_count', sa.Integer(), server_default='0', nullable=False)
    )
    op.add_column(
        'inquiries',
        sa.Column('last_attempt_at', sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        'inquiries',
        sa.Column('locked_until', sa.DateTime(timezone=True), nullable=True)
    )
    op.create_index('ix_inquiries_locked_until', 'inquiries', ['locked_until'])


def downgrade() -> None:
    """Drop outbox columns and index from inquiries table."""
    op.drop_index('ix_inquiries_locked_until', table_name='inquiries')
    op.drop_column('inquiries', 'locked_until')
    op.drop_column('inquiries', 'last_attempt_at')
    op.drop_column('inquiries', 'retry_count')
