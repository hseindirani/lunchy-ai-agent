from mcp.server.mcpserver import MCPServer

from sales import (
    get_sales,
    get_revenue,
    get_best_selling_product,
    get_product_sales,
)

from inventory import (
    get_inventory,
    get_ingredient_stock,
    get_low_stock,
    get_product_availability,
    get_ingredient_consumption,
)

from rag.retrieval import search_knowledge




mcp = MCPServer("Lunchy Business Tools")


# Sales tools

@mcp.tool()
def sales_report(start_date: str, end_date: str) -> list[dict]:
    """Retrieve product sales for an inclusive date range (YYYY-MM-DD)."""
    return get_sales(start_date, end_date)


@mcp.tool()
def sales_revenue(start_date: str, end_date: str) -> str:
    """Retrieve total revenue in DKK for an inclusive date range (YYYY-MM-DD)."""
    return str(get_revenue(start_date, end_date))


@mcp.tool()
def best_selling_product(start_date: str, end_date: str) -> dict:
    """Find the best-selling product by quantity for an inclusive date range (YYYY-MM-DD)."""
    return get_best_selling_product(start_date, end_date)


@mcp.tool()
def product_sales(
    product_name: str,
    start_date: str,
    end_date: str
) -> dict:
    """Retrieve sales for a specific product and inclusive date range (YYYY-MM-DD)."""
    return get_product_sales(product_name, start_date, end_date)


# Inventory tools

@mcp.tool()
def inventory_report() -> list[dict]:
    """Retrieve current stock levels for all ingredients."""
    return get_inventory()


@mcp.tool()
def check_ingredient_stock(ingredient_name: str) -> dict:
    """Returns current stock and minimum threshold for an ingredient."""
    return get_ingredient_stock(ingredient_name)


@mcp.tool()
def low_stock_report() -> list[dict]:
    """Retrieve ingredients at or below their minimum stock thresholds."""
    return get_low_stock()


@mcp.tool()
def product_availability(product_name: str) -> dict:
    """Estimate how many units can be prepared from current stock, assuming no competing orders."""
    return get_product_availability(product_name)


@mcp.tool()
def ingredient_consumption(start_date: str, end_date: str) -> list[dict]:
    """Estimate historical ingredient consumption using current recipes and an inclusive date range (YYYY-MM-DD)."""
    return get_ingredient_consumption(start_date, end_date)


# Knowledge retrieval tool

@mcp.tool()
def knowledge_search(query: str) -> list[dict]:
    """Search supplier agreements, purchasing policies and operating procedures."""
    return search_knowledge(query)


if __name__ == "__main__":
    mcp.run(transport="stdio")