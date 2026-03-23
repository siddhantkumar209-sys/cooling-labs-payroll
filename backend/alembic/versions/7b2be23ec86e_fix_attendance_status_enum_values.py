"""fix_attendance_status_enum_values

Revision ID: 7b2be23ec86e
Revises: 3fb04b2ae6f9
Create Date: 2026-03-23 07:11:09.218157

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7b2be23ec86e'
down_revision: Union[str, Sequence[str], None] = '3fb04b2ae6f9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add the new enum values that SQLAlchemy expects
    # These need to be in separate transactions
    op.execute("ALTER TYPE attendancestatus ADD VALUE IF NOT EXISTS 'HALF_DAY'")
    op.execute("ALTER TYPE attendancestatus ADD VALUE IF NOT EXISTS 'LEAVE'")


def downgrade() -> None:
    """Downgrade schema."""
    # Note: PostgreSQL doesn't support removing enum values directly
    pass
