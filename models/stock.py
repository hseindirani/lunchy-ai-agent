from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric , CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.ingredient import Ingredient


class Stock(Base):
    __tablename__ = "stocks"
    __table_args__ = (
    CheckConstraint(
        "quantity >= 0",
        name="ck_stock_quantity"
    ),
    CheckConstraint(
        "minimum_quantity >= 0",
        name="ck_stock_minimum_quantity"
    ),
)

    id: Mapped[int] = mapped_column(primary_key=True)

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"),
        nullable=False,
        unique=True
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False,
        default=0
    )

    minimum_quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    ingredient: Mapped[Ingredient] = relationship()