from decimal import Decimal

from sqlalchemy import String, Numeric, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    __table_args__ = (
        CheckConstraint(
            "minimum_order_value >= 0",
            name="ck_supplier_minimum_order_value"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        unique=True
    )

    minimum_order_value: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0")
    )