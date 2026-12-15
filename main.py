from sales import (
    get_sales,
    get_revenue,
    get_best_selling_product,
    get_product_sales
)

start_date = "2026-12-07"
end_date = "2026-12-13"

print("\n1. Weekly sales:")
for product in get_sales(start_date, end_date):
    print(product)

print("\n2. Weekly revenue:")
print(get_revenue(start_date, end_date), "DKK")

print("\n3. Best-selling product:")
print(get_best_selling_product(start_date, end_date))

print("\n4. House Chicken sales:")
print(get_product_sales("House Chicken", start_date, end_date))

print("\n5. Today's revenue:")
print(get_revenue("2026-12-15", "2026-12-15"), "DKK")

print("\n6. Invalid date range:")
try:
    get_revenue("2026-12-13", "2026-12-07")
except ValueError as error:
    print(error)