"""Extend purchase order lifecycle statuses

Revision ID: 4851107dd8e2
Revises: a0ecf4bc06f3
Create Date: 2026-12-20 00:47:23.780361

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = '4851107dd8e2'
down_revision: Union[str, Sequence[str], None] = 'a0ecf4bc06f3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    op.drop_constraint(
        "ck_purchase_order_status",
        "purchase_orders",
        type_="check"
    )

    op.create_check_constraint(
        "ck_purchase_order_status",
        "purchase_orders",
        "status IN ('draft', 'pending_approval', 'approved', 'rejected')"
    )


def downgrade() -> None:

    op.drop_constraint(
        "ck_purchase_order_status",
        "purchase_orders",
        type_="check"
    )

    op.create_check_constraint(
        "ck_purchase_order_status",
        "purchase_orders",
        "status IN ('draft')"
    )