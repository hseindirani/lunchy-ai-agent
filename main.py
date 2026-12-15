from sales import (
    get_daily_sales,
    get_daily_revenue,
    get_best_selling_product,
    get_product_sales
)

print("\n1. Daily sales:")
for product in get_daily_sales():
    print(product)

print("\n2. Daily revenue:")
print(get_daily_revenue(), "DKK")

print("\n3. Best-selling product:")
print(get_best_selling_product())

print("\n4. House Chicken sales:")
print(get_product_sales("House Chicken"))