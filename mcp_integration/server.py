from mcp.server.mcpserver import MCPServer
from sqlalchemy.exc import SQLAlchemyError

from agent.exceptions import EmbeddingError
from agent.serialization import serialize_tool_result

from services.sales import (
    get_sales,
    get_revenue,
    get_best_selling_product,
    get_product_sales,
)

from services.inventory import (
    get_inventory,
    get_ingredient_stock,
    get_low_stock,
    get_product_availability,
    get_ingredient_consumption,
)

from rag.retrieval import search_knowledge
from services.purchasing import (
    get_purchasing_requirements,
    get_purchasing_recommendations,
)

from services.purchase_order_operations import (
    create_purchase_order_drafts as create_purchase_order_drafts_operation,
    get_purchase_orders,
    get_purchase_order,
)
from services.approval import (
    request_purchase_order_approval as request_approval_operation,
    get_purchase_order_approvals,
)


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

# Purchasing tools

@mcp.tool()
def purchasing_requirements(
    start_date: str,
    end_date: str
) -> dict:
    """Calculate ingredient purchasing requirements using historical
    consumption, current inventory and safety stock for an inclusive
    historical date range (YYYY-MM-DD)."""

    return execute_business_tool(
        get_purchasing_requirements,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def purchasing_recommendations(
    start_date: str,
    end_date: str
) -> dict:
    """Calculate recommended supplier orders, package quantities,
    estimated costs and supplier constraints without creating orders."""

    return execute_business_tool(
        get_purchasing_recommendations,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def create_purchase_order_drafts(
    start_date: str,
    end_date: str
) -> dict:
    """Create persistent purchase order drafts based on an inclusive
    historical date range (YYYY-MM-DD). This modifies business data.
    Requires explicit user intent and application-level confirmation.
    Does not approve or submit supplier orders."""

    return execute_business_tool(
        create_purchase_order_drafts_operation,
        start_date=start_date,
        end_date=end_date
    )


@mcp.tool()
def purchase_order_list() -> dict:
    """Retrieve all existing purchase orders with their status,
    supplier, historical period and estimated cost."""

    return execute_business_tool(
        get_purchase_orders
    )


@mcp.tool()
def purchase_order_details(order_id: int) -> dict:
    """Retrieve a specific purchase order including its ingredients,
    package quantities, estimated costs and status."""

    return execute_business_tool(
        get_purchase_order,
        order_id=order_id
    )
# Approval tools

@mcp.tool()
def request_purchase_order_approval(order_id: int) -> dict:
    """Submit an existing draft purchase order for internal human
    approval. This modifies business data and requires explicit
    user intent and application-level confirmation.

    Does not approve, reject or send the order to the supplier.
    """

    return execute_business_tool(
        request_approval_operation,
        order_id=order_id
    )


@mcp.tool()
def purchase_order_approval_history(order_id: int) -> dict:
    """Retrieve the approval status, required approval roles
    and recorded human decisions for a purchase order."""

    return execute_business_tool(
        get_purchase_order_approvals,
        order_id=order_id
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")