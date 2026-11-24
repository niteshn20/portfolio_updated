"""add_availability_status_to_site_settings

Revision ID: f1a8c90342b7
Revises: e9d4fd962dd9
Create Date: 2026-11-19 21:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f1a8c90342b7'
down_revision: Union[str, Sequence[str], None] = 'e9d4fd962dd9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: Add availability_status column to site_settings with default 'Available'."""
    op.add_column(
        'site_settings',
        sa.Column('availability_status', sa.String(length=50), server_default='Available', nullable=False)
    )


def downgrade() -> None:
    """Downgrade schema: Remove availability_status column from site_settings."""
    op.drop_column('site_settings', 'availability_status')
