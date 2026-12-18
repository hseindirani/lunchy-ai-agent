from sales import (
    get_revenue,
    get_sales,
    get_best_selling_product,
    get_product_sales
)

from inventory import (
    get_inventory,
    get_ingredient_stock,
    get_low_stock,
    get_product_availability,
    get_ingredient_consumption
)

from rag.retrieval import search_knowledge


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
        "description": "Returns sales per product, including quantity sold and revenue in DKK for a specified date range.",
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
    },
    {
        "name": "get_inventory",
        "description": "Returns current inventory quantities, measurement units, minimum thresholds and low-stock status for all ingredients.",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_ingredient_stock",
        "description": "Returns current stock quantity, measurement unit and minimum threshold for a specific ingredient.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ingredient_name": {
                    "type": "string",
                    "description": "The name of the ingredient."
                }
            },
            "required": ["ingredient_name"]
        }
    },
    {
        "name": "get_low_stock",
        "description": "Returns ingredients whose current stock is at or below their minimum stock threshold.",
        "input_schema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_product_availability",
        "description": "Calculates the maximum number of units of a product that can be prepared using current stock, assuming no competing orders. Returns limiting ingredients and recipe requirements.",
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
    },
    {
        "name": "get_ingredient_consumption",
        "description": "Returns estimated ingredient consumption for a specified date range, calculated using historical sales and current recipes. Does not represent actual recorded stock movements.",
        "input_schema": {
            "type": "object",
            "properties": date_properties,
            "required": ["start_date", "end_date"]
        }
    },
    {
    "name": "search_knowledge",
    "description": (
        "Searches Lunchy's internal knowledge base for relevant "
        "supplier agreements, purchasing policies, inventory "
        "guidelines and store operating procedures. "
        "Returns document content, source references and "
        "semantic similarity scores."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": (
                    "A focused natural language search query "
                    "describing the business information needed."
                )
            }
        },
        "required": ["query"]
    }
}
    
]


tool_registry = {
    "get_revenue": get_revenue,
    "get_sales": get_sales,
    "get_best_selling_product": get_best_selling_product,
    "get_product_sales": get_product_sales,
    "get_inventory": get_inventory,
    "get_ingredient_stock": get_ingredient_stock,
    "get_low_stock": get_low_stock,
    "get_product_availability": get_product_availability,
    "get_ingredient_consumption": get_ingredient_consumption,
    "search_knowledge": search_knowledge
}