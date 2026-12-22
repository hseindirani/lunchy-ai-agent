import asyncio

from uuid import UUID

from agent.serialization import serialize_tool_result


APPLICATION_TOOL_SCHEMAS = [
    {
        "name": "get_conversation_actions",
        "description": (
            "Retrieve the current status of application-level "
            "confirmation requests in this conversation. "
            "Use this tool before discussing previous confirmation "
            "requests or requesting another write operation. "
            "The returned statuses supersede historical "
            "confirmation statuses in conversation history."
        ),
        "input_schema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False
        }
    }
]


async def get_conversation_actions(
    conversation_id: UUID,
    user_id: int
) -> dict:

    from services.pending_action import list_pending_actions

    actions = await asyncio.to_thread(
        list_pending_actions,
        conversation_id,
        user_id
    )

    return {
        "content": serialize_tool_result(actions),
        "is_error": False
    }