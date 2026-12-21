"""add provider type to ai providers

Revision ID: b8d4f02a6c31
Revises: a7c3e91d5b20
Create Date: 2026-12-21 13:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "b8d4f02a6c31"
down_revision: str | None = "a7c3e91d5b20"
branch_labels: str | tuple[str, ...] | None = None
depends_on: str | tuple[str, ...] | None = None


def upgrade():
    with op.batch_alter_table("ai_providers", schema=None) as batch_op:
        batch_op.add_column(sa.Column("provider_type", sa.String(), nullable=False, server_default="openai"))


def downgrade():
    with op.batch_alter_table("ai_providers", schema=None) as batch_op:
        batch_op.drop_column("provider_type")
