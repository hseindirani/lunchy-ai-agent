from decimal import Decimal
from unittest.mock import patch

from services.purchasing import get_purchasing_recommendations


def create_requirement(quantity: str) -> dict:

    required_purchase = Decimal(quantity)

    return {
        "ingredient": "Milk",
        "unit": "ml",
        "required_purchase": required_purchase,
        "purchase_needed": required_purchase > 0
    }


def create_supplier(
    supplier_id: int = 1,
    minimum_order_value: str = "0"
) -> dict:

    return {
        "supplier_id": supplier_id,
        "supplier": f"Test Supplier {supplier_id}",
        "ingredient": "Milk",
        "unit": "ml",
        "package_quantity": Decimal("10000"),
        "package_price": Decimal("85"),
        "minimum_order_quantity": Decimal("20000"),
        "minimum_order_value": Decimal(minimum_order_value)
    }


def run_recommendation(requirements, suppliers):

    with patch(
        "services.purchasing.get_purchasing_requirements",
        return_value=requirements
    ), patch(
        "services.purchasing.get_supplier_ingredients",
        return_value=suppliers
    ):

        return get_purchasing_recommendations(
            "2026-12-07",
            "2026-12-13"
        )


def test_no_purchase_needed():

    result = run_recommendation(
        [create_requirement("0")],
        [create_supplier()]
    )

    assert result["supplier_orders"] == []
    assert result["total_estimated_cost"] == Decimal("0")
    assert result["all_requirements_resolved"] is True

    print("PASSED: No purchase needed")


def test_minimum_order_quantity():

    result = run_recommendation(
        [create_requirement("5000")],
        [create_supplier()]
    )

    item = result["supplier_orders"][0]["items"][0]

    assert item["package_count"] == 2
    assert item["order_quantity"] == Decimal("20000")
    assert item["estimated_cost"] == Decimal("170")

    print("PASSED: Minimum order quantity")


def test_minimum_order_value():

    result = run_recommendation(
        [create_requirement("5000")],
        [create_supplier(minimum_order_value="500")]
    )

    order = result["supplier_orders"][0]

    assert order["minimum_order_met"] is False
    assert order["minimum_order_shortfall"] == Decimal("330")
    assert result["all_minimum_orders_met"] is False

    print("PASSED: Minimum order value")


def test_missing_supplier():

    result = run_recommendation(
        [create_requirement("5000")],
        []
    )

    assert result["supplier_orders"] == []
    assert result["all_requirements_resolved"] is False
    assert len(result["unresolved_ingredients"]) == 1

    assert (
        result["unresolved_ingredients"][0]["reason"]
        == "No supplier configured."
    )

    print("PASSED: Missing supplier")


def test_multiple_suppliers():

    result = run_recommendation(
        [create_requirement("5000")],
        [
            create_supplier(supplier_id=1),
            create_supplier(supplier_id=2)
        ]
    )

    assert result["supplier_orders"] == []
    assert result["all_requirements_resolved"] is False
    assert len(result["unresolved_ingredients"]) == 1

    assert (
        result["unresolved_ingredients"][0]["reason"]
        == "Multiple suppliers configured."
    )

    print("PASSED: Multiple suppliers")


if __name__ == "__main__":

    test_no_purchase_needed()
    test_minimum_order_quantity()
    test_minimum_order_value()
    test_missing_supplier()
    test_multiple_suppliers()

    print("\nAll purchasing edge-case tests passed.")