"""initial_tables

Revision ID: adb4192fc461
Revises: b50c7f83bd1c
Create Date: 2025-10-04 14:09:39.380731

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'adb4192fc461'
down_revision: Union[str, Sequence[str], None] = 'b50c7f83bd1c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
