from inventory import (
    get_inventory,
    get_ingredient_stock,
    get_low_stock,
    get_product_availability,
    get_ingredient_consumption
)


print("\n1. Current inventory:")
for ingredient in get_inventory():
    print(ingredient)


print("\n2. Chicken stock:")
print(get_ingredient_stock("Chicken"))


print("\n3. Low-stock ingredients:")
for ingredient in get_low_stock():
    print(ingredient)


print("\n4. House Chicken availability:")
print(get_product_availability("House Chicken"))


print("\n5. Last week's ingredient consumption:")
for ingredient in get_ingredient_consumption(
    "2026-12-07", "2026-12-13"
):
    print(ingredient)


print("\n6. Unknown ingredient:")
try:
    get_ingredient_stock("Unknown")
except ValueError as error:
    print(error)