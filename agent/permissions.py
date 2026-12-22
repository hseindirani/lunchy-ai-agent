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
    "purchase_order_details",
    "purchase_order_approval_history"
})


WRITE_TOOL_DESCRIPTIONS = {
    "create_purchase_order_drafts": (
        "This operation creates persistent purchase order drafts. "
        "It does not approve or submit supplier orders."
    ),
    "request_purchase_order_approval": (
        "This operation changes a draft purchase order "
        "to pending approval. "
        "It does not approve or send the order to the supplier."
    )
}


WRITE_TOOLS = frozenset(WRITE_TOOL_DESCRIPTIONS)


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

    print(WRITE_TOOL_DESCRIPTIONS[tool_name])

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


def build_web_authorizer(
    conversation_id,
    user_id: int,
    requested_actions: list
):

    async def authorize_web_tool(
        tool_name: str,
        tool_input: dict
    ) -> dict | None:

        if tool_name == "get_conversation_actions":

            if tool_input:
                return {
                    "content": "This tool does not accept arguments.",
                    "is_error": True,
                    "error_type": "validation_error"
                }

            from agent.application_tools import get_conversation_actions

            return await get_conversation_actions(
                conversation_id,
                user_id
            )

        if tool_name in READ_ONLY_TOOLS:
            return None

        if tool_name not in WRITE_TOOLS:
            return {
                "content": f"Tool '{tool_name}' is not authorized.",
                "is_error": True,
                "error_type": "permission_denied"
            }

        if requested_actions:
            return {
                "content": (
                    "A write operation is already awaiting confirmation. "
                    "Resolve it before requesting another operation."
                ),
                "is_error": True,
                "error_type": "confirmation_required"
            }

        try:

            from services.pending_action import create_pending_action

            action = await asyncio.to_thread(
                create_pending_action,
                conversation_id,
                user_id,
                tool_name,
                tool_input
            )

            requested_actions.append(action)

            return {
                "content": (
                    f"Action {action['id']} is awaiting human confirmation. "
                    "The operation has NOT been executed. "
                    "Ask the user to confirm or decline using "
                    "the application interface. "
                    "Do not retry the operation."
                ),
                "is_error": True,
                "error_type": "confirmation_required"
            }

        except ValueError as error:

            return {
                "content": str(error),
                "is_error": True,
                "error_type": "validation_error"
            }

        except PermissionError:

            return {
                "content": "Insufficient permissions.",
                "is_error": True,
                "error_type": "permission_denied"
            }

    return authorize_web_tool