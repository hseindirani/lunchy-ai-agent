from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models.ingredient import Ingredient
from models.supplier import Supplier
from models.purchase_order import PurchaseOrder
from models.purchase_order_item import PurchaseOrderItem

from services.purchasing import get_purchasing_recommendations


def create_purchase_order_drafts(
    start_date: str,
    end_date: str
) -> dict:

    recommendations = get_purchasing_recommendations(
        start_date,
        end_date
    )

    if not recommendations["all_requirements_resolved"]:
        raise ValueError(
            "Cannot create drafts: some ingredient "
            "requirements are unresolved."
        )

    if not recommendations["all_minimum_orders_met"]:
        raise ValueError(
            "Cannot create drafts: some supplier "
            "minimum order values are not met."
        )

    orders = recommendations["supplier_orders"]

    if not orders:
        return {
            "created_orders": [],
            "total_estimated_cost": Decimal("0"),
            "message": "No purchasing is required."
        }

    historical_start = date.fromisoformat(start_date)
    historical_end = date.fromisoformat(end_date)

    created_orders = []

    try:

        with SessionLocal.begin() as session:

            ingredients = {
                ingredient.name: ingredient.id
                for ingredient in session.scalars(
                    select(Ingredient)
                ).all()
            }

            for recommendation in orders:

                existing_order = session.scalar(
                    select(PurchaseOrder).where(
                        PurchaseOrder.supplier_id
                        == recommendation["supplier_id"],

                        PurchaseOrder.historical_start_date
                        == historical_start,

                        PurchaseOrder.historical_end_date
                        == historical_end
                    )
                )

                if existing_order is not None:
                    raise ValueError(
                        f"A purchase order already exists for "
                        f"{recommendation['supplier']} "
                        f"and the selected period."
                    )

                calculated_total = sum(
                    (
                        item["estimated_cost"]
                        for item in recommendation["items"]
                    ),
                    Decimal("0")
                )

                if calculated_total != recommendation["estimated_cost"]:
                    raise ValueError(
                        "Purchase order total is inconsistent."
                    )

                order = PurchaseOrder(
                    supplier_id=recommendation["supplier_id"],
                    status="draft",
                    historical_start_date=historical_start,
                    historical_end_date=historical_end,
                    estimated_cost=calculated_total,
                    expected_delivery_date=None
                )

                session.add(order)
                session.flush()

                for item in recommendation["items"]:

                    ingredient_id = ingredients.get(
                        item["ingredient"]
                    )

                    if ingredient_id is None:
                        raise ValueError(
                            f"Ingredient not found: "
                            f"{item['ingredient']}"
                        )

                    order_item = PurchaseOrderItem(
                        purchase_order_id=order.id,
                        ingredient_id=ingredient_id,
                        required_quantity=item["required_purchase"],
                        package_quantity=item["package_quantity"],
                        package_count=item["package_count"],
                        package_price=item["package_price"],
                        order_quantity=item["order_quantity"],
                        estimated_cost=item["estimated_cost"]
                    )

                    session.add(order_item)

                created_orders.append({
                    "order_id": order.id,
                    "supplier": recommendation["supplier"],
                    "status": order.status,
                    "estimated_cost": calculated_total,
                    "item_count": len(recommendation["items"])
                })

    except IntegrityError as error:

        constraint_name = getattr(
            getattr(error.orig, "diag", None),
            "constraint_name",
            None
        )

        if constraint_name == "uq_purchase_order_supplier_period":
            raise ValueError(
                "A purchase order already exists "
                "for the supplier and selected period."
            ) from error

        raise

    return {
        "created_orders": created_orders,
        "total_estimated_cost": sum(
            (
                order["estimated_cost"]
                for order in created_orders
            ),
            Decimal("0")
        ),
        "message": "Purchase order drafts created successfully."
    }


def get_purchase_orders() -> list[dict]:

    with SessionLocal() as session:

        statement = (
            select(
                PurchaseOrder,
                Supplier.name.label("supplier")
            )
            .join(
                Supplier,
                PurchaseOrder.supplier_id == Supplier.id
            )
            .order_by(
                PurchaseOrder.created_at.desc(),
                PurchaseOrder.id.desc()
            )
        )

        results = session.execute(statement).all()

        return [
            {
                "order_id": order.id,
                "supplier": supplier,
                "status": order.status,
                "historical_start_date": order.historical_start_date,
                "historical_end_date": order.historical_end_date,
                "estimated_cost": order.estimated_cost,
                "expected_delivery_date": order.expected_delivery_date,
                "created_at": order.created_at
            }
            for order, supplier in results
        ]


def get_purchase_order(order_id: int) -> dict:

    with SessionLocal() as session:

        statement = (
            select(
                PurchaseOrder,
                Supplier.name.label("supplier")
            )
            .join(
                Supplier,
                PurchaseOrder.supplier_id == Supplier.id
            )
            .where(PurchaseOrder.id == order_id)
        )

        result = session.execute(statement).one_or_none()

        if result is None:
            raise ValueError(
                f"Purchase order not found: {order_id}"
            )

        order, supplier = result

        item_statement = (
            select(
                PurchaseOrderItem,
                Ingredient.name.label("ingredient"),
                Ingredient.unit
            )
            .join(
                Ingredient,
                PurchaseOrderItem.ingredient_id == Ingredient.id
            )
            .where(
                PurchaseOrderItem.purchase_order_id == order_id
            )
            .order_by(Ingredient.name)
        )

        items = session.execute(item_statement).all()

        return {
            "order_id": order.id,
            "supplier": supplier,
            "status": order.status,
            "historical_start_date": order.historical_start_date,
            "historical_end_date": order.historical_end_date,
            "estimated_cost": order.estimated_cost,
            "expected_delivery_date": order.expected_delivery_date,
            "created_at": order.created_at,
            "items": [
                {
                    "ingredient": ingredient,
                    "unit": unit,
                    "required_quantity": item.required_quantity,
                    "package_quantity": item.package_quantity,
                    "package_count": item.package_count,
                    "package_price": item.package_price,
                    "order_quantity": item.order_quantity,
                    "estimated_cost": item.estimated_cost
                }
                for item, ingredient, unit in items
            ]
        }