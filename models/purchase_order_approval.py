from datetime import datetime

from sqlalchemy import (
    ForeignKey,
    String,
    DateTime,
    CheckConstraint,
    UniqueConstraint,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class PurchaseOrderApproval(Base):

    __tablename__ = "purchase_order_approvals"

    __table_args__ = (
        CheckConstraint(
            "reviewer_role IN ('manager', 'owner')",
            name="ck_purchase_order_approval_role"
        ),
        CheckConstraint(
            "decision IN ('approved', 'rejected')",
            name="ck_purchase_order_approval_decision"
        ),
        UniqueConstraint(
            "purchase_order_id",
            "reviewer_role",
            name="uq_purchase_order_approval_role"
        ),
        UniqueConstraint(
            "purchase_order_id",
            "reviewer_id",
            name="uq_purchase_order_approval_reviewer"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id"),
        nullable=False
    )

    reviewer_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    reviewer_role: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    decision: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    comment: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )