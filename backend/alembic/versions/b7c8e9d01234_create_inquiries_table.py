"""create_inquiries_table

Revision ID: b7c8e9d01234
Revises: f1a8c90342b7
Create Date: 2026-11-23 14:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'b7c8e9d01234'
down_revision: Union[str, Sequence[str], None] = 'f1a8c90342b7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create inquiries table with indexes and constraints."""
    op.create_table(
        'inquiries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('subject', sa.String(length=255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('is_read', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('email_status', sa.String(length=50), server_default='PENDING', nullable=False),
        sa.Column('email_error', sa.Text(), nullable=True),
        sa.Column('idempotency_key', sa.String(length=64), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_inquiries_email', 'inquiries', ['email'])
    op.create_index('ix_inquiries_is_read', 'inquiries', ['is_read'])
    op.create_index('ix_inquiries_email_status', 'inquiries', ['email_status'])
    op.create_index('ix_inquiries_idempotency_key', 'inquiries', ['idempotency_key'], unique=True)
    op.create_index('ix_inquiries_created_at', 'inquiries', ['created_at'])


def downgrade() -> None:
    """Drop inquiries table and indexes."""
    op.drop_index('ix_inquiries_created_at', table_name='inquiries')
    op.drop_index('ix_inquiries_idempotency_key', table_name='inquiries')
    op.drop_index('ix_inquiries_email_status', table_name='inquiries')
    op.drop_index('ix_inquiries_is_read', table_name='inquiries')
    op.drop_index('ix_inquiries_email', table_name='inquiries')
    op.drop_table('inquiries')
