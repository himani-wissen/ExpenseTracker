"""add production indexes and unique constraints

Revision ID: a1b2c3d4e5f6
Revises: 9e594cfde681
Create Date: 2026-08-10 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = '9e594cfde681'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Indexes to support filtering and sorted queries at scale.
    op.create_index('ix_transactions_user_id', 'transactions', ['user_id'], unique=False)
    op.create_index('ix_transactions_category_id', 'transactions', ['category_id'], unique=False)
    op.create_index('ix_transactions_transaction_date', 'transactions', ['transaction_date'], unique=False)
    op.create_index('ix_transactions_user_date', 'transactions', ['user_id', 'transaction_date'], unique=False)

    op.create_index('ix_categories_user_id', 'categories', ['user_id'], unique=False)

    # Unique constraint on (user_id, name, type) to prevent duplicate categories.
    op.create_unique_constraint(
        'uq_categories_user_name_type',
        'categories',
        ['user_id', 'name', 'type'],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint('uq_categories_user_name_type', 'categories', type_='unique')

    op.drop_index('ix_categories_user_id', table_name='categories')

    op.drop_index('ix_transactions_user_date', table_name='transactions')
    op.drop_index('ix_transactions_transaction_date', table_name='transactions')
    op.drop_index('ix_transactions_category_id', table_name='transactions')
    op.drop_index('ix_transactions_user_id', table_name='transactions')
