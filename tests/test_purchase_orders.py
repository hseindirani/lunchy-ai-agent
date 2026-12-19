from unittest.mock import patch

from sqlalchemy import select, func

from database import SessionLocal
from models.purchase_order import PurchaseOrder
from models.purchase_order_item import PurchaseOrderItem

from services.inventory import get_inventory
from services.purchasing import get_purchasing_recommendations
from services.purchase_order_operations import create_purchase_order_drafts


def get_order_counts():

    with SessionLocal() as session:

        return (
            session.scalar(
                select(func.count()).select_from(PurchaseOrder)
            ),
            session.scalar(
                select(func.count()).select_from(PurchaseOrderItem)
            )
        )


def test_transaction_rollback():

    counts_before = get_order_counts()
    inventory_before = get_inventory()

    recommendations = get_purchasing_recommendations(
        "2026-12-07",
        "2026-12-13"
    )

    recommendations["supplier_orders"][-1]["items"][-1][
        "ingredient"
    ] = "Invalid Test Ingredient"

    with patch(
        "services.purchase_order_operations.get_purchasing_recommendations",
        return_value=recommendations
    ):

        try:

            create_purchase_order_drafts(
                "2026-12-06",
                "2026-12-13"
            )

        except ValueError as error:

            assert "Ingredient not found" in str(error)

            print("PASSED: Invalid ingredient rejected")

        else:

            raise AssertionError(
                "Expected draft creation to fail."
            )

    counts_after = get_order_counts()
    inventory_after = get_inventory()

    assert counts_before == counts_after

    print("PASSED: All order changes rolled back")

    assert inventory_before == inventory_after

    print("PASSED: Inventory remained unchanged")

    print(f"Orders: {counts_after[0]}")
    print(f"Order items: {counts_after[1]}")


if __name__ == "__main__":

    test_transaction_rollback()

    print("\nAll purchase order tests passed.")