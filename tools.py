from sales import (
    get_revenue,
    get_sales,
    get_best_selling_product,
    get_product_sales
)

date_properties = {
    "start_date": {
        "type": "string",
        "description": "Start date in YYYY-MM-DD format, inclusive."
    },
    "end_date": {
        "type": "string",
        "description": "End date in YYYY-MM-DD format, inclusive."
    }
}

tools = [
    {
        "name": "get_revenue",
        "description": "Returns total sales revenue in DKK for a specified date range.",
        "input_schema": {
            "type": "object",
            "properties": date_properties,
            "required": ["start_date", "end_date"]
        }
    },
    {
        "name": "get_sales",
        "description": "Returns sales per product, including quantity sold and total revenue in DKK for a specified date range.",
        "input_schema": {
            "type": "object",
            "properties": date_properties,
            "required": ["start_date", "end_date"]
        }
    },
    {
        "name": "get_best_selling_product",
        "description": "Returns the best-selling product by quantity sold for a specified date range.",
        "input_schema": {
            "type": "object",
            "properties": date_properties,
            "required": ["start_date", "end_date"]
        }
    },
    {
        "name": "get_product_sales",
        "description": "Returns quantity sold and revenue in DKK for a specific product within a specified date range.",
        "input_schema": {
            "type": "object",
            "properties": {
                **date_properties,
                "product_name": {
                    "type": "string",
                    "description": "The name of the product."
                }
            },
            "required": [
                "product_name",
                "start_date",
                "end_date"
            ]
        }
    }
]

tool_registry = {
    "get_revenue": get_revenue,
    "get_sales": get_sales,
    "get_best_selling_product": get_best_selling_product,
    "get_product_sales": get_product_sales
}