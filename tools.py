from sales import (
    get_daily_revenue,
    get_daily_sales,
    get_best_selling_product,
    get_product_sales
)

tools = [
    {
        "name": "get_daily_revenue",
        "description": "Returns today's total sales revenue in DKK.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_daily_sales",
        "description": "Returns today's sales summary per product, including product name, quantity sold and total revenue in DKK.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_best_selling_product",
        "description": "Returns today's best-selling product based on quantity sold, including its total revenue in DKK.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_product_sales",
        "description": "Returns today's quantity sold and total revenue in DKK for a specific product.",
        "input_schema": {
            "type": "object",
            "properties": {
                "product_name": {
                    "type": "string",
                    "description": "The name of the product."
                }
            },
            "required": ["product_name"]
        }
    }
]
tool_registry = {
    "get_daily_revenue": get_daily_revenue,
    "get_daily_sales": get_daily_sales,
    "get_best_selling_product": get_best_selling_product,
    "get_product_sales": get_product_sales
}