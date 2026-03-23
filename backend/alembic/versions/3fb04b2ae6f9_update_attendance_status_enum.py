"""update_attendance_status_enum

Revision ID: 3fb04b2ae6f9
Revises: b7f81c3feabb
Create Date: 2026-03-23 07:09:19.020353

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3fb04b2ae6f9'
down_revision: Union[str, Sequence[str], None] = 'b7f81c3feabb'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add new enum values to AttendanceStatus
    op.execute("ALTER TYPE attendancestatus ADD VALUE IF NOT EXISTS 'HalfDay'")
    op.execute("ALTER TYPE attendancestatus ADD VALUE IF NOT EXISTS 'Leave'")


def downgrade() -> None:
    """Downgrade schema."""
    # Note: PostgreSQL doesn't support removing enum values directly
    # This would require recreating the enum type
    pass
