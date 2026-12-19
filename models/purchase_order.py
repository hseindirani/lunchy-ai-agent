from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    String,
    Numeric,
    Date,
    DateTime,
    CheckConstraint,
    func,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'pending_approval', 'approved', 'rejected')",
            name="ck_purchase_order_status"
        ),
        CheckConstraint(
            "estimated_cost > 0",
            name="ck_purchase_order_estimated_cost"
        ),
        CheckConstraint(
            "historical_end_date >= historical_start_date",
            name="ck_purchase_order_historical_dates"
        ),
        UniqueConstraint(
            "supplier_id",
            "historical_start_date",
            "historical_end_date",
            name="uq_purchase_order_supplier_period"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft"
    )

    historical_start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    historical_end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    expected_delivery_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )