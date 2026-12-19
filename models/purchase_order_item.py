from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"

    __table_args__ = (
        UniqueConstraint(
            "purchase_order_id",
            "ingredient_id",
            name="uq_purchase_order_ingredient"
        ),
        CheckConstraint(
            "required_quantity > 0",
            name="ck_purchase_order_item_required_quantity"
        ),
        CheckConstraint(
            "package_quantity > 0",
            name="ck_purchase_order_item_package_quantity"
        ),
        CheckConstraint(
            "package_count > 0",
            name="ck_purchase_order_item_package_count"
        ),
        CheckConstraint(
            "package_price > 0",
            name="ck_purchase_order_item_package_price"
        ),
        CheckConstraint(
            "order_quantity = package_count * package_quantity",
            name="ck_purchase_order_item_order_quantity"
        ),
        CheckConstraint(
            "order_quantity >= required_quantity",
            name="ck_purchase_order_item_required_coverage"
        ),
        CheckConstraint(
            "estimated_cost = package_count * package_price",
            name="ck_purchase_order_item_estimated_cost"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    purchase_order_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_orders.id"),
        nullable=False
    )

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"),
        nullable=False
    )

    required_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    package_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    package_count: Mapped[int] = mapped_column(
        nullable=False
    )

    package_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    order_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )