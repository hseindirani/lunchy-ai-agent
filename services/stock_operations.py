from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from database import SessionLocal
from models.ingredient import Ingredient
from models.stock import Stock
from models.stock_movement import StockMovement


def record_stock_movement(
    ingredient_name: str,
    quantity: Decimal,
    movement_type: str,
    notes: str | None = None
) -> dict:

    with SessionLocal.begin() as session:
        return apply_stock_movement(
            session,
            ingredient_name,
            quantity,
            movement_type,
            notes
        )


def apply_stock_movement(
    session: Session,
    ingredient_name: str,
    quantity: Decimal,
    movement_type: str,
    notes: str | None = None
) -> dict:

    quantity = Decimal(str(quantity))

    valid_types = {"delivery", "sale", "waste", "adjustment"}

    if movement_type not in valid_types:
        raise ValueError("Invalid movement type.")

    if not quantity.is_finite() or quantity == 0:
        raise ValueError("Quantity must be finite and non-zero.")

    if quantity != quantity.quantize(Decimal("0.001")):
        raise ValueError("Quantity supports up to three decimal places.")

    if movement_type == "delivery" and quantity < 0:
        raise ValueError("Delivery quantity must be positive.")

    if movement_type in {"sale", "waste"} and quantity > 0:
        raise ValueError("Sale and waste quantities must be negative.")

    ingredient = session.scalar(
        select(Ingredient).where(
            func.lower(Ingredient.name) == ingredient_name.lower()
        )
    )

    if ingredient is None:
        raise ValueError(f"Ingredient not found: {ingredient_name}")

    stock = session.scalar(
        select(Stock)
        .where(Stock.ingredient_id == ingredient.id)
        .with_for_update()
    )

    if stock is None:
        raise ValueError(f"No stock record found for: {ingredient_name}")

    previous_quantity = stock.quantity
    new_quantity = previous_quantity + quantity

    if new_quantity < 0:
        raise ValueError("Insufficient stock.")

    stock.quantity = new_quantity

    movement = StockMovement(
        ingredient_id=ingredient.id,
        quantity=quantity,
        movement_type=movement_type,
        notes=notes
    )

    session.add(movement)

    return {
        "ingredient": ingredient.name,
        "unit": ingredient.unit,
        "movement_type": movement_type,
        "previous_quantity": previous_quantity,
        "quantity_change": quantity,
        "new_quantity": new_quantity
    }


def get_stock_movements(
    ingredient_name: str | None = None
) -> list[dict]:

    with SessionLocal() as session:

        statement = (
            select(
                Ingredient.name,
                Ingredient.unit,
                StockMovement.quantity,
                StockMovement.movement_type,
                StockMovement.notes,
                StockMovement.created_at
            )
            .select_from(StockMovement)
            .join(
                Ingredient,
                StockMovement.ingredient_id == Ingredient.id
            )
            .order_by(
                StockMovement.created_at.desc(),
                StockMovement.id.desc()
            )
        )

        if ingredient_name is not None:
            statement = statement.where(
                func.lower(Ingredient.name) == ingredient_name.lower()
            )

        results = session.execute(statement).all()

        return [
            {
                "ingredient": row.name,
                "unit": row.unit,
                "quantity": row.quantity,
                "movement_type": row.movement_type,
                "notes": row.notes,
                "created_at": row.created_at.isoformat()
            }
            for row in results
        ]