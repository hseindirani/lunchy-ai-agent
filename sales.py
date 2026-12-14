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