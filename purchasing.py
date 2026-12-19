from decimal import Decimal

from inventory import (
    get_inventory,
    get_ingredient_consumption
)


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