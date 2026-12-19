from decimal import Decimal

from sqlalchemy import (
    ForeignKey,
    Numeric,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class SupplierIngredient(Base):
    __tablename__ = "supplier_ingredients"

    __table_args__ = (
        UniqueConstraint(
            "supplier_id",
            "ingredient_id",
            name="uq_supplier_ingredient"
        ),
        CheckConstraint(
            "package_quantity > 0",
            name="ck_supplier_ingredient_package_quantity"
        ),
        CheckConstraint(
            "package_price > 0",
            name="ck_supplier_ingredient_package_price"
        ),
        CheckConstraint(
            "minimum_order_quantity >= 0",
            name="ck_supplier_ingredient_minimum_quantity"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    supplier_id: Mapped[int] = mapped_column(
        ForeignKey("suppliers.id"),
        nullable=False
    )

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"),
        nullable=False
    )

    package_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    package_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    minimum_order_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        default=Decimal("0")
    )