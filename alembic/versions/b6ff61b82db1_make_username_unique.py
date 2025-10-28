"""make username unique

Revision ID: b6ff61b82db1
Revises: 7d99302ca99e
Create Date: 2025-04-21 16:54:58.066534

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'b6ff61b82db1'
down_revision: Union[str, None] = '7d99302ca99e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # First ensure no duplicates exist
    op.execute("""
        WITH duplicates AS (
            SELECT username, COUNT(*) 
            FROM users 
            GROUP BY username 
            HAVING COUNT(*) > 1
        )
        UPDATE users 
        SET username = email  -- or another unique value
        WHERE username IN (SELECT username FROM duplicates)
    """)

    # Then add the unique constraint
    op.create_unique_constraint('uq_users_username', 'users', ['username'])


def downgrade():
    op.drop_constraint('uq_users_username', 'users', type_='unique')
