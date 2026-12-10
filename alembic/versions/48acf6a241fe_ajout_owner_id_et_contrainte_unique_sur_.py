"""ajout owner_id et contrainte unique sur machines

Revision ID: 48acf6a241fe
Revises: 11d49150e0d5
Create Date: 2026-12-10 17:39:21.077525

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "48acf6a241fe"
down_revision: Union[str, Sequence[str], None] = "11d49150e0d5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("machine", schema=None) as batch_op:
        batch_op.add_column(sa.Column("owner_id", sa.Integer(), nullable=False))
        batch_op.create_unique_constraint("uq_machine_owner_name", ["owner_id", "name"])
        batch_op.create_foreign_key(
            "fk_machine_owner_id", "users", ["owner_id"], ["id"]
        )


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("machine", schema=None) as batch_op:
        batch_op.drop_constraint("fk_machine_owner_id", type_="foreignkey")
        batch_op.drop_constraint("uq_machine_owner_name", type_="unique")
        batch_op.drop_column("owner_id")
