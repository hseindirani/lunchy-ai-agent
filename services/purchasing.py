from decimal import Decimal
from math import ceil

from services.inventory import (
    get_inventory,
    get_ingredient_consumption
)

from services.suppliers import get_supplier_ingredients



def get_purchasing_requirements(
    start_date: str,
    end_date: str
) -> list[dict]:

    consumption = get_ingredient_consumption(
        start_date,
        end_date
    )

    if not consumption:
        raise ValueError(
            "No historical ingredient consumption found "
            "for the selected period."
        )

    inventory = get_inventory()

    consumption_by_ingredient = {
        item["ingredient"]: item
        for item in consumption
    }

    inventory_names = {
        item["ingredient"]
        for item in inventory
    }

    missing_stock = (
        consumption_by_ingredient.keys() - inventory_names
    )

    if missing_stock:
        raise ValueError(
            "Missing stock records for: "
            + ", ".join(sorted(missing_stock))
        )

    requirements = []

    for item in inventory:

        ingredient = item["ingredient"]
        current_stock = item["quantity"]
        safety_stock = item["minimum_quantity"]

        historical_consumption = (
            consumption_by_ingredient.get(
                ingredient, {}
            ).get("estimated_consumption", Decimal("0"))
        )

        estimated_demand = historical_consumption

        target_stock = estimated_demand + safety_stock

        required_purchase = max(
            Decimal("0"),
            target_stock - current_stock
        )

        requirements.append({
            "ingredient": ingredient,
            "unit": item["unit"],
            "historical_consumption": historical_consumption,
            "estimated_demand": estimated_demand,
            "current_stock": current_stock,
            "safety_stock": safety_stock,
            "target_stock": target_stock,
            "required_purchase": required_purchase,
            "purchase_needed": required_purchase > 0
        })

    return requirements
def get_purchasing_recommendations(
    start_date: str,
    end_date: str
) -> dict:

    requirements = get_purchasing_requirements(
        start_date,
        end_date
    )

    supplier_ingredients = get_supplier_ingredients()

    suppliers_by_ingredient = {}

    for item in supplier_ingredients:

        suppliers_by_ingredient.setdefault(
            item["ingredient"], []
        ).append(item)

    supplier_orders = {}
    unresolved_ingredients = []

    for requirement in requirements:

        if not requirement["purchase_needed"]:
            continue

        ingredient = requirement["ingredient"]

        available_suppliers = suppliers_by_ingredient.get(
            ingredient, []
        )

        if len(available_suppliers) != 1:

            unresolved_ingredients.append({
                "ingredient": ingredient,
                "required_purchase": requirement["required_purchase"],
                "unit": requirement["unit"],
                "reason": (
                    "No supplier configured."
                    if not available_suppliers
                    else "Multiple suppliers configured."
                )
            })

            continue

        supplier = available_suppliers[0]

        required_purchase = requirement["required_purchase"]

        adjusted_quantity = max(
            required_purchase,
            supplier["minimum_order_quantity"]
        )

        package_count = ceil(
            adjusted_quantity / supplier["package_quantity"]
        )

        order_quantity = (
            package_count * supplier["package_quantity"]
        )

        estimated_cost = (
            package_count * supplier["package_price"]
        )

        supplier_id = supplier["supplier_id"]

        if supplier_id not in supplier_orders:

            supplier_orders[supplier_id] = {
                "supplier_id": supplier_id,
                "supplier": supplier["supplier"],
                "minimum_order_value": supplier["minimum_order_value"],
                "items": [],
                "estimated_cost": Decimal("0")
            }

        order = supplier_orders[supplier_id]

        order["items"].append({
            "ingredient": ingredient,
            "unit": requirement["unit"],
            "required_purchase": required_purchase,
            "minimum_order_quantity": supplier["minimum_order_quantity"],
            "package_quantity": supplier["package_quantity"],
            "package_price": supplier["package_price"],
            "package_count": package_count,
            "order_quantity": order_quantity,
            "additional_quantity": order_quantity - required_purchase,
            "estimated_cost": estimated_cost
        })

        order["estimated_cost"] += estimated_cost

    orders = sorted(
        supplier_orders.values(),
        key=lambda order: order["supplier"]
    )

    for order in orders:

        order["minimum_order_met"] = (
            order["estimated_cost"] >= order["minimum_order_value"]
        )

        order["minimum_order_shortfall"] = max(
            Decimal("0"),
            order["minimum_order_value"] - order["estimated_cost"]
        )

    total_estimated_cost = sum(
        (order["estimated_cost"] for order in orders),
        Decimal("0")
    )

    return {
        "historical_start_date": start_date,
        "historical_end_date": end_date,
        "currency": "DKK",
        "supplier_orders": orders,
        "unresolved_ingredients": unresolved_ingredients,
        "total_estimated_cost": total_estimated_cost,
        "all_requirements_resolved": not unresolved_ingredients,
        "all_minimum_orders_met": all(
            order["minimum_order_met"]
            for order in orders
        )
    }