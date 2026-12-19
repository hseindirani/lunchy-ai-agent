from sqlalchemy import select

from database import SessionLocal
from models.supplier import Supplier
from models.supplier_ingredient import SupplierIngredient
from models.ingredient import Ingredient


def get_supplier_ingredients() -> list[dict]:

    with SessionLocal() as session:

        statement = (
            select(
                Supplier.id.label("supplier_id"),
                Supplier.name.label("supplier"),
                Supplier.minimum_order_value,
                Ingredient.name.label("ingredient"),
                Ingredient.unit,
                SupplierIngredient.package_quantity,
                SupplierIngredient.package_price,
                SupplierIngredient.minimum_order_quantity
            )
            .select_from(SupplierIngredient)
            .join(
                Supplier,
                SupplierIngredient.supplier_id == Supplier.id
            )
            .join(
                Ingredient,
                SupplierIngredient.ingredient_id == Ingredient.id
            )
            .order_by(
                Supplier.name,
                Ingredient.name
            )
        )

        results = session.execute(statement).all()

        return [
            {
                "supplier_id": row.supplier_id,
                "supplier": row.supplier,
                "minimum_order_value": row.minimum_order_value,
                "ingredient": row.ingredient,
                "unit": row.unit,
                "package_quantity": row.package_quantity,
                "package_price": row.package_price,
                "minimum_order_quantity": row.minimum_order_quantity
            }
            for row in results
        ]