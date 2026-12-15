from sales import (
    get_daily_revenue,
    get_daily_sales,
    get_best_selling_product,
    get_product_sales
)

tools = [
    {
        "name": "get_daily_revenue",
        "description": "Returns the total daily revenue for Lunchy in DKK.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_daily_sales",
        "description": "Returns today's sales records, including product names, prices and quantities sold.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_best_selling_product",
        "description": "Returns today's best-selling product based on quantity sold.",
        "input_schema": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_product_sales",
        "description": "Returns today's sales information for a specific product.",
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