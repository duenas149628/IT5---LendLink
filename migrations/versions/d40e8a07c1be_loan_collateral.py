"""Optional collateral supplied at application confirmation."""
from alembic import op
import sqlalchemy as sa

revision = "d40e8a07c1be"
down_revision = "9a41c7e2d5b8"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("loans", sa.Column("collateral_description", sa.Text()))
    op.add_column("loans", sa.Column("collateral_photo", sa.String(255)))


def downgrade():
    with op.batch_alter_table("loans") as batch:
        batch.drop_column("collateral_photo")
        batch.drop_column("collateral_description")
