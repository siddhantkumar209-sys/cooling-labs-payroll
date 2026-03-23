"""Drop legacy global trade name unique index

Revision ID: 8c1f4db1b22f
Revises: 6731a8d69e10
Create Date: 2026-03-23 08:30:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '8c1f4db1b22f'
down_revision: Union[str, Sequence[str], None] = '6731a8d69e10'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute('DROP INDEX IF EXISTS ix_trades_name')
    op.execute('CREATE INDEX IF NOT EXISTS ix_trades_name ON trades (name)')


def downgrade() -> None:
    """Downgrade schema."""
    op.execute('DROP INDEX IF EXISTS ix_trades_name')
    op.execute('CREATE UNIQUE INDEX IF NOT EXISTS ix_trades_name ON trades (name)')