from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column 


from database import Base


class Ingredient(Base):
    __tablename__ = "ingredients"
    __table_args__ = (
    CheckConstraint(
        "unit IN ('g', 'ml', 'pcs')",
        name="ck_ingredient_unit"
    ),
)

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )

    unit: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )