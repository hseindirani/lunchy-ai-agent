import asyncio

from mcp_integration.client import MCPClient
from agent.permissions import READ_ONLY_TOOLS, WRITE_TOOLS


async def main():

    client = MCPClient()

    async with client.connect():

        print("Discovered tools:", len(client.tools))

        assert len(client.tools) == 15
        assert client.tool_names == READ_ONLY_TOOLS

        forbidden_tools = WRITE_TOOLS | {
            "record_approval_decision",
            "approve_purchase_order",
            "reject_purchase_order"
        }

        assert client.tool_names.isdisjoint(forbidden_tools)

        print("Only read-only tools are exposed through MCP.")
        print("Write and human decision tools are not exposed.")
        print("Tool discovery and permissions verified.")

        success = await client.execute_tool(
            "check_ingredient_stock",
            {"ingredient_name": "Milk"}
        )

        print("\nSuccess result:", success)

        assert success["is_error"] is False

        failure = await client.execute_tool(
            "check_ingredient_stock",
            {"ingredient_name": "Unknown Ingredient"}
        )

        print("\nFailure result:", failure)

        assert failure["is_error"] is True
        assert failure["error_type"] == "validation_error"

        print("\nMCP client tests passed.")


if __name__ == "__main__":
    asyncio.run(main())