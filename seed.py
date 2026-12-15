from sqlalchemy import select
from database import SessionLocal
from models.category import Category
from decimal import Decimal
from models.product import Product
import random
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from models.sale import Sale
from models.sale_item import SaleItem
from models.ingredient import Ingredient
from models.recipe import Recipe
from models.stock import Stock
from models.stock_movement import StockMovement

def seed_categories():
    category_names = [
        "Sandwiches",
        "Juices",
        "Smoothies",
        "Milkshakes",
        "Coffee"
    ]

    with SessionLocal() as session:
        for name in category_names:
            existing = session.scalar(
                select(Category).where(Category.name == name)
            )

            if existing is None:
                session.add(Category(name=name))

        session.commit()

    print("Categories seeded successfully.")

def seed_products():
    products = [
        ("House Chicken", "65.00", "Sandwiches"),
        ("Fresh Tuna", "65.00", "Sandwiches"),
        ("Nordic Lax", "75.00", "Sandwiches"),
        ("Green Vegan", "60.00", "Sandwiches"),
        ("Orange", "35.00", "Juices"),
        ("Mango", "45.00", "Smoothies"),
        ("Oreo", "45.00", "Milkshakes"),
        ("KitKat", "45.00", "Milkshakes"),
        ("Espresso", "25.00", "Coffee"),
        ("Latte", "35.00", "Coffee")
    ]

    with SessionLocal() as session:
        for name, price, category_name in products:
            category = session.scalars(
                select(Category).where(
                    Category.name == category_name
                )
            ).one()

            existing = session.scalar(
                select(Product).where(
                    Product.name == name,
                    Product.category_id == category.id
                )
            )

            if existing is None:
                session.add(
                    Product(
                        name=name,
                        price=Decimal(price),
                        category_id=category.id
                    )
                )

        session.commit()

    print("Products seeded successfully.")

def seed_sales():
    with SessionLocal() as session:
        existing_sale = session.scalar(
            select(Sale.id).limit(1)
        )

        if existing_sale is not None:
            print("Sales already exist. Skipping sales seeding.")
            return

        products = session.scalars(select(Product)).all()

        now = datetime.now(ZoneInfo("Europe/Copenhagen"))

        for day in range(30):
            sale_date = now - timedelta(days=day)

            for _ in range(random.randint(30, 80)):
                created_at = sale_date.replace(
                    hour=random.randint(10, 18),
                    minute=random.randint(0, 59),
                    second=0,
                    microsecond=0
                )

                if created_at > now:
                    continue

                sale = Sale(created_at=created_at)
                session.add(sale)
                session.flush()

                selected_products = random.sample(
                    products,
                    random.randint(1, 3)
                )

                for product in selected_products:
                    sale_item = SaleItem(
                        sale_id=sale.id,
                        product_id=product.id,
                        quantity=random.randint(1, 3),
                        unit_price=product.price
                    )

                    session.add(sale_item)

        session.commit()

    print("Sales seeded successfully.")

def seed_ingredients():
    ingredients = [
        ("Bread", "pcs"),
        ("Chicken", "g"),
        ("Tuna", "g"),
        ("Salmon", "g"),
        ("Lettuce", "g"),
        ("Tomato", "g"),
        ("Avocado", "g"),
        ("Sauce", "g"),
        ("Orange", "g"),
        ("Mango", "g"),
        ("Milk", "ml"),
        ("Vanilla Ice Cream", "g"),
        ("Oreo", "g"),
        ("KitKat", "g"),
        ("Coffee Beans", "g")
    ]

    with SessionLocal() as session:
        for name, unit in ingredients:
            existing = session.scalar(
                select(Ingredient).where(
                    Ingredient.name == name
                )
            )

            if existing is None:
                session.add(
                    Ingredient(name=name, unit=unit)
                )

        session.commit()

    print("Ingredients seeded successfully.")
def seed_recipes():
    recipes = {
        "House Chicken": {
            "Bread": 1,
            "Chicken": 150,
            "Lettuce": 30,
            "Tomato": 40,
            "Sauce": 20
        },
        "Fresh Tuna": {
            "Bread": 1,
            "Tuna": 120,
            "Lettuce": 30,
            "Sauce": 20
        },
        "Nordic Lax": {
            "Bread": 1,
            "Salmon": 100,
            "Lettuce": 30,
            "Sauce": 20
        },
        "Green Vegan": {
            "Bread": 1,
            "Avocado": 100,
            "Lettuce": 30,
            "Tomato": 40
        },
        "Orange": {
            "Orange": 400
        },
        "Mango": {
            "Mango": 200,
            "Milk": 150
        },
        "Oreo": {
            "Oreo": 50,
            "Milk": 200,
            "Vanilla Ice Cream": 100
        },
        "KitKat": {
            "KitKat": 50,
            "Milk": 200,
            "Vanilla Ice Cream": 100
        },
        "Espresso": {
            "Coffee Beans": 18
        },
        "Latte": {
            "Coffee Beans": 18,
            "Milk": 200
        }
    }

    with SessionLocal() as session:
        for product_name, ingredients in recipes.items():
            product = session.scalars(
                select(Product).where(
                    Product.name == product_name
                )
            ).one()

            for ingredient_name, quantity in ingredients.items():
                ingredient = session.scalars(
                    select(Ingredient).where(
                        Ingredient.name == ingredient_name
                    )
                ).one()

                existing = session.scalar(
                    select(Recipe).where(
                        Recipe.product_id == product.id,
                        Recipe.ingredient_id == ingredient.id
                    )
                )

                if existing is None:
                    session.add(
                        Recipe(
                            product_id=product.id,
                            ingredient_id=ingredient.id,
                            quantity=Decimal(str(quantity))
                        )
                    )

        session.commit()

    print("Recipes seeded successfully.")
def seed_stock():
    stock_data = [
        ("Bread", 150, 40),
        ("Chicken", 15000, 5000),
        ("Tuna", 8000, 3000),
        ("Salmon", 1500, 2000),
        ("Lettuce", 4000, 1000),
        ("Tomato", 5000, 1500),
        ("Avocado", 800, 1500),
        ("Sauce", 3000, 1000),
        ("Orange", 20000, 5000),
        ("Mango", 10000, 3000),
        ("Milk", 4000, 5000),
        ("Vanilla Ice Cream", 10000, 3000),
        ("Oreo", 3000, 1000),
        ("KitKat", 2500, 1000),
        ("Coffee Beans", 5000, 1500)
    ]

    with SessionLocal() as session:
        for name, quantity, minimum in stock_data:
            ingredient = session.scalars(
                select(Ingredient).where(
                    Ingredient.name == name
                )
            ).one()

            existing = session.scalar(
                select(Stock).where(
                    Stock.ingredient_id == ingredient.id
                )
            )

            if existing is None:
                session.add(
                    Stock(
                        ingredient_id=ingredient.id,
                        quantity=Decimal(str(quantity)),
                        minimum_quantity=Decimal(str(minimum))
                    )
                )

                session.add(
                    StockMovement(
                        ingredient_id=ingredient.id,
                        quantity=Decimal(str(quantity)),
                        movement_type="adjustment",
                        notes="Initial inventory balance"
                    )
                )

        session.commit()

    print("Stock and initial movements seeded successfully.")


if __name__ == "__main__":
    seed_categories()
    seed_products()
    seed_sales()
    seed_ingredients()
    seed_recipes()
    seed_stock()
