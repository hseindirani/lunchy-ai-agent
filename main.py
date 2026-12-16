from sqlalchemy import select, func
from database import SessionLocal
from models.sale import Sale
from models.sale_item import SaleItem
from models.stock_movement import StockMovement
from sale_operations import record_sale
from inventory import get_inventory


def get_record_counts():
    with SessionLocal() as session:
        return {
            "sales": session.scalar(
                select(func.count()).select_from(Sale)
            ),
            "sale_items": session.scalar(
                select(func.count()).select_from(SaleItem)
            ),
            "stock_movements": session.scalar(
                select(func.count()).select_from(StockMovement)
            )
        }


stock_before = get_inventory()
counts_before = get_record_counts()

print("Records before:", counts_before)

try:
    record_sale([
        {"product_name": "House Chicken", "quantity": 1},
        {"product_name": "Oreo", "quantity": 20}
    ])

except ValueError as error:
    print("Sale rejected:", error)

else:
    raise AssertionError("The sale should have failed.")


stock_after = get_inventory()
counts_after = get_record_counts()

print("Records after:", counts_after)

assert stock_before == stock_after
assert counts_before == counts_after

print("All inventory quantities remain unchanged.")
print("Sale rollback test passed.")