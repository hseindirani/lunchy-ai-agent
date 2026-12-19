from decimal import Decimal
from collections import defaultdict
from sqlalchemy import select, func
from database import SessionLocal
from models.product import Product
from models.sale import Sale
from models.sale_item import SaleItem
from models.recipe import Recipe
from models.ingredient import Ingredient
from services.stock_operations import apply_stock_movement


def record_sale(items: list[dict]) -> dict:

    if not items:
        raise ValueError("A sale must contain at least one product.")

    with SessionLocal.begin() as session:

        sale = Sale()
        session.add(sale)
        session.flush()

        total_revenue = Decimal("0.00")
        required_ingredients = defaultdict(Decimal)
        sold_products = []

        for item in items:

            product_name = item["product_name"]
            quantity = item["quantity"]

            if type(quantity) is not int or quantity <= 0:
                raise ValueError("Quantity must be a positive integer.")

            product = session.scalar(
                select(Product).where(
                    func.lower(Product.name) == product_name.lower()
                )
            )

            if product is None:
                raise ValueError(f"Product not found: {product_name}")

            recipes = session.scalars(
                select(Recipe).where(
                    Recipe.product_id == product.id
                )
            ).all()

            if not recipes:
                raise ValueError(f"No recipe found for: {product_name}")

            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=product.price
            )

            session.add(sale_item)

            revenue = product.price * quantity
            total_revenue += revenue

            sold_products.append({
                "product": product.name,
                "quantity": quantity,
                "revenue": revenue
            })

            for recipe in recipes:
                required_ingredients[recipe.ingredient_id] += (
                    recipe.quantity * quantity
                )

        stock_movements = []

        for ingredient_id in sorted(required_ingredients):

            ingredient = session.get(Ingredient, ingredient_id)

            movement = apply_stock_movement(
                session=session,
                ingredient_name=ingredient.name,
                quantity=-required_ingredients[ingredient_id],
                movement_type="sale",
                notes=f"Sale #{sale.id}"
            )

            stock_movements.append(movement)

        return {
            "sale_id": sale.id,
            "products": sold_products,
            "total_revenue": total_revenue,
            "stock_movements": stock_movements
        }