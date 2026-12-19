from sqlalchemy import select, func

from database import SessionLocal
from models.ingredient import Ingredient
from models.stock import Stock
from models.recipe import Recipe
from models.product import Product
from models.sale import Sale
from models.sale_item import SaleItem
from services.sales import get_date_range


def get_inventory() -> list[dict]:
    with SessionLocal() as session:
        statement = (
            select(
                Ingredient.name,
                Ingredient.unit,
                Stock.quantity,
                Stock.minimum_quantity
            )
            .join(Stock, Stock.ingredient_id == Ingredient.id)
            .order_by(Ingredient.name)
        )

        results = session.execute(statement).all()

        return [
            {
                "ingredient": row.name,
                "unit": row.unit,
                "quantity": row.quantity,
                "minimum_quantity": row.minimum_quantity,
                "is_low_stock": row.quantity <= row.minimum_quantity
            }
            for row in results
        ]


def get_ingredient_stock(ingredient_name: str) -> dict:
    for ingredient in get_inventory():
        if ingredient["ingredient"].lower() == ingredient_name.lower():
            return ingredient

    raise ValueError(
        f"No stock record found for: {ingredient_name}"
    )


def get_low_stock() -> list[dict]:
    return [
        ingredient
        for ingredient in get_inventory()
        if ingredient["is_low_stock"]
    ]


def get_product_availability(product_name: str) -> dict:
    with SessionLocal() as session:
        product = session.scalar(
            select(Product).where(
                func.lower(Product.name) == product_name.lower()
            )
        )

        if product is None:
            raise ValueError(f"Product not found: {product_name}")

        statement = (
            select(
                Ingredient.name,
                Ingredient.unit,
                Recipe.quantity.label("required_quantity"),
                Stock.quantity.label("available_quantity")
            )
            .select_from(Recipe)
            .join(
                Ingredient,
                Recipe.ingredient_id == Ingredient.id
            )
            .outerjoin(
                Stock,
                Stock.ingredient_id == Ingredient.id
            )
            .where(Recipe.product_id == product.id)
        )

        results = session.execute(statement).all()

        if not results:
            raise ValueError(
                f"No recipe found for: {product_name}"
            )

        ingredients = []

        for row in results:
            if row.available_quantity is None:
                raise ValueError(
                    f"No stock record found for: {row.name}"
                )

            possible_units = int(
                row.available_quantity // row.required_quantity
            )

            ingredients.append({
                "ingredient": row.name,
                "unit": row.unit,
                "required_quantity": row.required_quantity,
                "available_quantity": row.available_quantity,
                "possible_units": possible_units
            })

        max_units = min(
            ingredient["possible_units"]
            for ingredient in ingredients
        )

        limiting_ingredients = [
            ingredient["ingredient"]
            for ingredient in ingredients
            if ingredient["possible_units"] == max_units
        ]

        return {
            "product": product.name,
            "possible_units": max_units,
            "limiting_ingredients": limiting_ingredients,
            "ingredients": ingredients
        }


def get_ingredient_consumption(
    start_date: str,
    end_date: str
) -> list[dict]:

    start, end = get_date_range(start_date, end_date)

    with SessionLocal() as session:
        statement = (
            select(
                Ingredient.name,
                Ingredient.unit,
                func.sum(
                    SaleItem.quantity * Recipe.quantity
                ).label("consumed_quantity")
            )
            .select_from(SaleItem)
            .join(Sale, SaleItem.sale_id == Sale.id)
            .join(
                Recipe,
                SaleItem.product_id == Recipe.product_id
            )
            .join(
                Ingredient,
                Recipe.ingredient_id == Ingredient.id
            )
            .where(
                Sale.created_at >= start,
                Sale.created_at < end
            )
            .group_by(
                Ingredient.id,
                Ingredient.name,
                Ingredient.unit
            )
            .order_by(Ingredient.name)
        )

        results = session.execute(statement).all()

        return [
            {
                "ingredient": row.name,
                "unit": row.unit,
                "estimated_consumption": row.consumed_quantity
            }
            for row in results
        ]