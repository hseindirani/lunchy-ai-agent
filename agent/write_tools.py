from agent.serialization import serialize_tool_result

from services.purchase_order_operations import (
    create_purchase_order_drafts
)
from services.approval import (
    request_purchase_order_approval
)


WRITE_TOOL_SCHEMAS = [
    {
        "name": "create_purchase_order_drafts",
        "description": (
            "Create persistent purchase order drafts based on "
            "an inclusive historical date range. "
            "Requires explicit human confirmation. "
            "Does not approve or submit supplier orders."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "start_date": {
                    "type": "string",
                    "description": "YYYY-MM-DD"
                },
                "end_date": {
                    "type": "string",
                    "description": "YYYY-MM-DD"
                }
            },
            "required": ["start_date", "end_date"],
            "additionalProperties": False
        }
    },
    {
        "name": "request_purchase_order_approval",
        "description": (
            "Submit an existing draft purchase order "
            "for internal human approval. "
            "Requires explicit human confirmation. "
            "Does not approve or send the order."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "integer",
                    "minimum": 1
                }
            },
            "required": ["order_id"],
            "additionalProperties": False
        }
    }
]


WRITE_HANDLERS = {
    "create_purchase_order_drafts": create_purchase_order_drafts,
    "request_purchase_order_approval": request_purchase_order_approval
}


def execute_write_tool(
    tool_name: str,
    arguments: dict
) -> dict:

    handler = WRITE_HANDLERS.get(tool_name)

    if handler is None:
        raise ValueError("Unsupported write operation.")

    result = handler(**arguments)

    return {
        "content": serialize_tool_result(result),
        "is_error": False
    }