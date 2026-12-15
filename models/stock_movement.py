from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    ForeignKey, Numeric, String, DateTime, func,
    CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.ingredient import Ingredient


class StockMovement(Base):
    __tablename__ = "stock_movements"
    __table_args__ = (
    CheckConstraint(
        """
        (movement_type = 'delivery' AND quantity > 0)
        OR
        (movement_type IN ('sale', 'waste') AND quantity < 0)
        OR
        (movement_type = 'adjustment' AND quantity != 0)
        """,
        name="ck_stock_movement_valid"
    ),
)

    id: Mapped[int] = mapped_column(primary_key=True)

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"),
        nullable=False
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(12, 3),
        nullable=False
    )

    movement_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    notes: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    ingredient: Mapped[Ingredient] = relationship()