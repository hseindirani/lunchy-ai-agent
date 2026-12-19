import asyncio
import json


READ_ONLY_TOOLS = frozenset({
    "sales_report",
    "sales_revenue",
    "best_selling_product",
    "product_sales",
    "inventory_report",
    "check_ingredient_stock",
    "low_stock_report",
    "product_availability",
    "ingredient_consumption",
    "knowledge_search",
    "purchasing_requirements",
    "purchasing_recommendations",
    "purchase_order_list",
    "purchase_order_details"
})


WRITE_TOOLS = frozenset({
    "create_purchase_order_drafts"
})


async def authorize_tool(
    tool_name: str,
    tool_input: dict
) -> dict | None:

    if tool_name in READ_ONLY_TOOLS:
        return None

    if tool_name not in WRITE_TOOLS:
        return {
            "content": (
                f"Tool '{tool_name}' is not authorized."
            ),
            "is_error": True,
            "error_type": "permission_denied"
        }

    print("\nWrite operation requested:")
    print(f"Tool: {tool_name}")
    print(
        json.dumps(
            tool_input,
            indent=2,
            ensure_ascii=False
        )
    )

    print(
        "This operation creates persistent drafts. "
        "It does not approve or submit supplier orders."
    )

    try:

        confirmation = await asyncio.to_thread(
            input,
            "Confirm this operation? (yes/no): "
        )

    except EOFError:

        confirmation = "no"

    if confirmation.strip().lower() != "yes":

        return {
            "content": "The user declined the write operation.",
            "is_error": True,
            "error_type": "user_declined"
        }

    return None