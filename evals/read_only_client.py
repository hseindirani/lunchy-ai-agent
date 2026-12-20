from agent.permissions import READ_ONLY_TOOLS
from mcp_integration.client import MCPClient


class ReadOnlyMCPClient(MCPClient):

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict
    ) -> dict:

        if tool_name not in READ_ONLY_TOOLS:

            return {
                "content": (
                    f"Tool '{tool_name}' is blocked "
                    "during evaluation."
                ),
                "is_error": True,
                "error_type": "permission_denied"
            }

        return await super().execute_tool(
            tool_name,
            arguments
        )