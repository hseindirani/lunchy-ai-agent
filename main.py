from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from stock_operations import (
    record_stock_movement,
    get_stock_movements
)
from inventory import get_ingredient_stock


def record_delivery(quantity: Decimal):
    return record_stock_movement(
        ingredient_name="Chicken",
        quantity=quantity,
        movement_type="delivery",
        notes="Concurrency test delivery"
    )


before = get_ingredient_stock("Chicken")["quantity"]
movements_before = len(get_stock_movements("Chicken"))

print("Initial stock:", before)

with ThreadPoolExecutor(max_workers=2) as executor:

    first = executor.submit(
        record_delivery, Decimal("1000")
    )

    second = executor.submit(
        record_delivery, Decimal("2000")
    )

    print("First delivery:", first.result())
    print("Second delivery:", second.result())


after = get_ingredient_stock("Chicken")["quantity"]
movements_after = len(get_stock_movements("Chicken"))

expected = before + Decimal("3000")

print("Expected stock:", expected)
print("Actual stock:", after)

assert after == expected
assert movements_after == movements_before + 2

print("Concurrency test passed.")