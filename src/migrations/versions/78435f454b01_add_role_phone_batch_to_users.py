"""add role phone batch to users

Revision ID: 78435f454b01
Revises: 3d1b333d1ca4
Create Date: 2026-03-27 12:07:55.309954

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '78435f454b01'
down_revision: Union[str, Sequence[str], None] = '3d1b333d1ca4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create Enum Type safely
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'user_role_enum') THEN CREATE TYPE user_role_enum AS ENUM ('admin', 'super_admin', 'organization_admin', 'instructor', 'learner'); END IF; END $$;")

    # 2. Add Columns
    op.add_column('users', sa.Column('phone_number', sa.String(length=15), nullable=True))
    op.add_column('users', sa.Column('batch', sa.Integer(), nullable=True))
    # Add role column using the existing enum type
    op.add_column('users', sa.Column('role', postgresql.ENUM('admin', 'super_admin', 'organization_admin', 'instructor', 'learner', name='user_role_enum', create_type=False), nullable=False, server_default='learner'))

    # 3. Create Indexes
    op.create_index('idx_users_role', 'users', ['role'])
    op.create_index('idx_users_phone', 'users', ['phone_number'])


def downgrade() -> None:
    # 1. Drop Indexes
    op.drop_index('idx_users_role', table_name='users')
    op.drop_index('idx_users_phone', table_name='users')

    # 2. Drop Columns
    op.drop_column('users', 'role')
    op.drop_column('users', 'batch')
    op.drop_column('users', 'phone_number')

    # 3. Drop Enum Type (optional, but keep it for cleanliness if possible)
    # op.execute("DROP TYPE IF EXISTS user_role_enum;")
