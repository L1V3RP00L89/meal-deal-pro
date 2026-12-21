"""add nutrition fields to ingredient food

Revision ID: a7c3e91d5b20
Revises: f42d1151e92f
Create Date: 2026-12-21 12:00:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "a7c3e91d5b20"
down_revision: str | None = "f42d1151e92f"
branch_labels: str | tuple[str, ...] | None = None
depends_on: str | tuple[str, ...] | None = None


def upgrade():
    with op.batch_alter_table("ingredient_foods", schema=None) as batch_op:
        batch_op.add_column(sa.Column("calories_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("protein_g_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("carbs_g_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("fat_g_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("fiber_g_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("sugar_g_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("salt_mg_per_100g", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("grams_per_cup", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("grams_per_piece", sa.Float(), nullable=True))


def downgrade():
    with op.batch_alter_table("ingredient_foods", schema=None) as batch_op:
        batch_op.drop_column("grams_per_piece")
        batch_op.drop_column("grams_per_cup")
        batch_op.drop_column("salt_mg_per_100g")
        batch_op.drop_column("sugar_g_per_100g")
        batch_op.drop_column("fiber_g_per_100g")
        batch_op.drop_column("fat_g_per_100g")
        batch_op.drop_column("carbs_g_per_100g")
        batch_op.drop_column("protein_g_per_100g")
        batch_op.drop_column("calories_per_100g")
