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


if __name__ == "__main__":
    seed_categories()
    seed_products()
    seed_sales()
