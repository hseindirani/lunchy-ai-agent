products = [
    {
        "name": "Chicken Sandwich",
        "price": 65.0,
        "quantity_sold": 40
    },
    {
        "name": "Beef Sandwich",
        "price": 75.0,
        "quantity_sold": 25
    },
    {
        "name": "Milkshake",
        "price": 45.0,
        "quantity_sold": 30
    }
]


def calculate_revenue(price: float, quantity: int) -> float:
    return price * quantity


def get_daily_sales() -> list[dict]:
    return products

def get_daily_revenue() -> float:
    total_revenue = 0.0

    for product in get_daily_sales():
        total_revenue += calculate_revenue(
            product["price"],
            product["quantity_sold"]
        )

    return total_revenue

def get_best_selling_product() -> dict:
    return max(
        get_daily_sales(),
        key=lambda product: product["quantity_sold"]
    )


def get_product_sales(product_name: str) -> dict:
    for product in get_daily_sales():
        if product["name"].lower() == product_name.lower():
            return product

    raise ValueError(f"Product not found: {product_name}")