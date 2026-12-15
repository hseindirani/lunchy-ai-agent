from decimal import Decimal

from sqlalchemy import  ForeignKey, Numeric, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base
from models.product import Product
from models.ingredient import Ingredient


class Recipe(Base):
    __tablename__ = "recipes"

    __table_args__ = (
    UniqueConstraint("product_id", "ingredient_id"),
    CheckConstraint(
        "quantity > 0",
        name="ck_recipe_quantity"
    ),
)

    id: Mapped[int] = mapped_column(primary_key=True)

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False
    )

    ingredient_id: Mapped[int] = mapped_column(
        ForeignKey("ingredients.id"),
        nullable=False
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(10, 3),
        nullable=False
    )

    product: Mapped[Product] = relationship()
    ingredient: Mapped[Ingredient] = relationship()