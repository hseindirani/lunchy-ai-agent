import asyncio

from agent.orchestrator import AgentOrchestrator
from agent.exceptions import AgentError
from mcp_integration.client import MCPClient


async def main():

    mcp_client = MCPClient()

    async with mcp_client.connect():

        agent = AgentOrchestrator(mcp_client)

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