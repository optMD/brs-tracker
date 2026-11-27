"""уведомления: поля напоминаний и таблицы push

Revision ID: 0002
Revises: 0001
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '0002'
down_revision: Union[str, Sequence[str], None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # обычный ADD COLUMN без batch: пересоздание таблицы при включённых внешних ключах стёрло бы связи
    op.add_column('kms', sa.Column('prep', sa.String(8), nullable=False, server_default='normal'))
    op.add_column('kms', sa.Column('lead', sa.Integer(), nullable=True))
    op.add_column('tasks', sa.Column('prep', sa.String(8), nullable=False, server_default='normal'))
    op.add_column('tasks', sa.Column('lead', sa.Integer(), nullable=True))
    op.add_column('tasks', sa.Column('remind_at', sa.String(16), nullable=True))
    op.create_table('push_subs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('endpoint', sa.String(1000), nullable=False),
        sa.Column('p256dh', sa.String(200), nullable=False),
        sa.Column('auth', sa.String(100), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('endpoint'),
    )
    op.create_index('ix_push_subs_user_id', 'push_subs', ['user_id'])
    op.create_table('notif_prefs',
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False),
        sa.Column('digest_time', sa.String(5), nullable=False),
        sa.Column('tz', sa.String(64), nullable=False),
        sa.Column('weekends', sa.Boolean(), nullable=False),
        sa.Column('skip_secured', sa.Boolean(), nullable=False),
        sa.Column('big_lead', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('user_id'),
    )
    op.create_table('notif_log',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(100), nullable=False),
        sa.Column('sent_at', sa.DateTime(), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_notif_log_user_id', 'notif_log', ['user_id'])
    op.create_table('secrets',
        sa.Column('key', sa.String(50), nullable=False),
        sa.Column('value', sa.String(2000), nullable=False),
        sa.PrimaryKeyConstraint('key'),
    )


def downgrade() -> None:
    op.drop_table('secrets')
    op.drop_table('notif_log')
    op.drop_table('notif_prefs')
    op.drop_table('push_subs')
    op.drop_column('tasks', 'remind_at')
    op.drop_column('tasks', 'lead')
    op.drop_column('tasks', 'prep')
    op.drop_column('kms', 'lead')
    op.drop_column('kms', 'prep')
