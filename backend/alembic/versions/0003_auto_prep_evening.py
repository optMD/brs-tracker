"""автоопределение подготовки, вечернее напоминание, «что нового»

Revision ID: 0003
Revises: 0002
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '0003'
down_revision: Union[str, Sequence[str], None] = '0002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # обычный ADD COLUMN без batch: пересоздание таблицы при включённых внешних ключах стёрло бы связи
    op.add_column('users', sa.Column('seen_version', sa.String(16), nullable=False, server_default=''))
    op.add_column('notif_prefs', sa.Column('evening', sa.Boolean(), nullable=False, server_default=sa.text('1')))
    op.add_column('notif_prefs', sa.Column('evening_time', sa.String(5), nullable=False, server_default='20:00'))
    # «normal» раньше ставился по умолчанию, теперь по умолчанию «auto». Явные big и class не трогаем.
    op.execute("UPDATE kms SET prep = 'auto' WHERE prep = 'normal'")
    op.execute("UPDATE tasks SET prep = 'auto' WHERE prep = 'normal'")


def downgrade() -> None:
    op.execute("UPDATE tasks SET prep = 'normal' WHERE prep = 'auto'")
    op.execute("UPDATE kms SET prep = 'normal' WHERE prep = 'auto'")
    op.drop_column('notif_prefs', 'evening_time')
    op.drop_column('notif_prefs', 'evening')
    op.drop_column('users', 'seen_version')
