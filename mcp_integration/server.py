from mcp.server.mcpserver import MCPServer
from sqlalchemy.exc import SQLAlchemyError

from agent.exceptions import EmbeddingError
from agent.serialization import serialize_tool_result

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


def execute_business_tool(function, **arguments):

    try:
        result = function(**arguments)

        return {
            "content": serialize_tool_result(result),
            "is_error": False
        }

    except EmbeddingError as error:
        return {
            "content": str(error),
            "is_error": True,
            "error_type": "embedding_error"
        }

    except (ValueError, TypeError) as error:
        return {
            "content": str(error),
            "is_error": True,
            "error_type": "validation_error"
        }

    except SQLAlchemyError:
        return {
            "content": (
                "Unable to retrieve business data "
                "due to a database error."
            ),
            "is_error": True,
            "error_type": "database_error"
        }


# Sales tools

@mcp.tool()
def sales_report(start_date: str, end_date: str) -> dict:
    """Retrieve product sales for an inclusive date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_sales,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def sales_revenue(start_date: str, end_date: str) -> dict:
    """Retrieve total revenue in DKK for an inclusive date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_revenue,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def best_selling_product(start_date: str, end_date: str) -> dict:
    """Find the best-selling product by quantity for an inclusive date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_best_selling_product,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def product_sales(
    product_name: str,
    start_date: str,
    end_date: str
) -> dict:
    """Retrieve sales for a specific product and inclusive date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_product_sales,
        product_name=product_name,
        start_date=start_date,
        end_date=end_date
    )


# Inventory tools

@mcp.tool()
def inventory_report() -> dict:
    """Retrieve current stock levels for all ingredients."""

    return execute_business_tool(get_inventory)


@mcp.tool()
def check_ingredient_stock(ingredient_name: str) -> dict:
    """Retrieve current stock and minimum threshold for an ingredient."""

    return execute_business_tool(
        get_ingredient_stock,
        ingredient_name=ingredient_name
    )


@mcp.tool()
def low_stock_report() -> dict:
    """Retrieve ingredients at or below their minimum stock thresholds."""

    return execute_business_tool(get_low_stock)


@mcp.tool()
def product_availability(product_name: str) -> dict:
    """Estimate how many units can be prepared from current stock, assuming no competing orders."""

    return execute_business_tool(
        get_product_availability,
        product_name=product_name
    )


@mcp.tool()
def ingredient_consumption(start_date: str, end_date: str) -> dict:
    """Estimate historical ingredient consumption using current recipes and an inclusive date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_ingredient_consumption,
        start_date=start_date,
        end_date=end_date
    )


# Knowledge retrieval

@mcp.tool()
def knowledge_search(query: str) -> dict:
    """Search supplier agreements, purchasing policies and operating procedures."""

    return execute_business_tool(
        search_knowledge,
        query=query
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")