"""patient auth fields

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-26

"""
from typing import Union
from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("patients", sa.Column("email", sa.String(length=150), nullable=True))
    op.add_column("patients", sa.Column("password_hash", sa.String(length=255), nullable=True))
    op.create_index("ix_patients_email", "patients", ["email"], unique=False)
    op.create_unique_constraint("uq_patients_email", "patients", ["email"])


def downgrade() -> None:
    op.drop_constraint("uq_patients_email", "patients", type_="unique")
    op.drop_index("ix_patients_email", table_name="patients")
    op.drop_column("patients", "password_hash")
    op.drop_column("patients", "email")
