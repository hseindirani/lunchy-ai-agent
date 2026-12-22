import asyncio

from agent.orchestrator import AgentOrchestrator
from agent.exceptions import AgentError
from mcp_integration.client import MCPClient
from agent.permissions import authorize_tool, WRITE_TOOLS
from agent.write_tools import execute_write_tool
from sqlalchemy.exc import SQLAlchemyError


async def authorize_cli_tool(
    tool_name: str,
    tool_input: dict
) -> dict | None:

    permission_error = await authorize_tool(
        tool_name,
        tool_input
    )

    if permission_error is not None:
        return permission_error

    if tool_name not in WRITE_TOOLS:
        return None

    try:

        return await asyncio.to_thread(
            execute_write_tool,
            tool_name,
            tool_input
        )

    except (ValueError, TypeError) as error:

        return {
            "content": str(error),
            "is_error": True,
            "error_type": "validation_error"
        }

    except SQLAlchemyError:

        return {
            "content": (
                "Unable to execute the write operation "
                "due to a database error."
            ),
            "is_error": True,
            "error_type": "database_error"
        }


async def main():

    mcp_client = MCPClient()

    async with mcp_client.connect():

        agent = AgentOrchestrator(
            mcp_client,
            tool_authorizer=authorize_cli_tool
        )

        print("Welcome to Lunchy AI!")
        print(f"Connected to MCP: {len(mcp_client.tools)} tools available.")
        print("Type 'exit' to quit or 'reset' to start a new conversation.")

        while True:

            user_input = await asyncio.to_thread(
                input,
                "\nYou: "
            )

            user_input = user_input.strip()

            if not user_input:
                continue

            if user_input.lower() == "exit":
                print("Goodbye!")
                break

            if user_input.lower() == "reset":
                agent.reset_conversation()
                print("Conversation reset.")
                continue

            try:
                response = await agent.run(user_input)
                print("Lunchy AI:", response)

            except AgentError as error:
                print("Lunchy AI:", str(error))


if __name__ == "__main__":
    asyncio.run(main())