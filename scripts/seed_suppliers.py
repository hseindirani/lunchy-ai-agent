from decimal import Decimal

from sqlalchemy import select

from database import SessionLocal
from models.ingredient import Ingredient
from models.supplier import Supplier
from models.supplier_ingredient import SupplierIngredient


SUPPLIERS = [
    {
        "name": "Nordic Dairy Supply",
        "minimum_order_value": "0",
        "ingredients": [
            ("Milk", "10000", "85", "20000"),
            ("Vanilla Ice Cream", "5000", "200", "5000"),
        ]
    },
    {
        "name": "Copenhagen Fresh Produce",
        "minimum_order_value": "500",
        "ingredients": [
            ("Avocado", "4000", "180", "0"),
            ("Lettuce", "2000", "60", "0"),
            ("Tomato", "5000", "100", "0"),
            ("Orange", "10000", "150", "0"),
            ("Mango", "5000", "175", "0"),
        ]
    },
    {
        "name": "Nordic Food Wholesale",
        "minimum_order_value": "0",
        "ingredients": [
            ("Chicken", "5000", "325", "0"),
            ("Tuna", "2000", "180", "0"),
            ("Salmon", "5000", "650", "0"),
            ("Sauce", "2000", "90", "0"),
        ]
    },
    {
        "name": "Copenhagen Bakery Supply",
        "minimum_order_value": "0",
        "ingredients": [
            ("Bread", "50", "200", "0"),
        ]
    },
    {
        "name": "Nordic Beverage Supply",
        "minimum_order_value": "0",
        "ingredients": [
            ("Coffee Beans", "1000", "150", "0"),
            ("Oreo", "1000", "80", "0"),
            ("KitKat", "1000", "100", "0"),
        ]
    }
]


def seed_suppliers():

    supplier_count = 0
    ingredient_count = 0

    with SessionLocal.begin() as session:

        ingredients = {
            ingredient.name: ingredient
            for ingredient in session.scalars(
                select(Ingredient)
            ).all()
        }

        for data in SUPPLIERS:

            supplier = session.scalar(
                select(Supplier).where(
                    Supplier.name == data["name"]
                )
            )

            if supplier is None:
                supplier = Supplier(
                    name=data["name"]
                )

                session.add(supplier)

            supplier.minimum_order_value = Decimal(
                data["minimum_order_value"]
            )

            session.flush()

            supplier_count += 1

            for (
                name,
                package_quantity,
                package_price,
                minimum_quantity
            ) in data["ingredients"]:

                ingredient = ingredients.get(name)

                if ingredient is None:
                    raise ValueError(
                        f"Ingredient not found: {name}"
                    )

                supplier_ingredient = session.scalar(
                    select(SupplierIngredient).where(
                        SupplierIngredient.supplier_id == supplier.id,
                        SupplierIngredient.ingredient_id == ingredient.id
                    )
                )

                if supplier_ingredient is None:

                    supplier_ingredient = SupplierIngredient(
                        supplier_id=supplier.id,
                        ingredient_id=ingredient.id
                    )

                    session.add(supplier_ingredient)

                supplier_ingredient.package_quantity = Decimal(
                    package_quantity
                )

                supplier_ingredient.package_price = Decimal(
                    package_price
                )

                supplier_ingredient.minimum_order_quantity = Decimal(
                    minimum_quantity
                )

                ingredient_count += 1

    print("Supplier seed completed successfully.")
    print(f"Suppliers processed: {supplier_count}")
    print(f"Supplier ingredients processed: {ingredient_count}")


if __name__ == "__main__":
    seed_suppliers()