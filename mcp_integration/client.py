import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_integration.server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            tools = await session.list_tools()

            print("\nAvailable tools:")

            for tool in tools.tools:
                print("Name:", tool.name)
                print("Description:", tool.description)
                print("Schema:", tool.input_schema)

            result = await session.call_tool(
                "check_ingredient_stock",
                arguments={"ingredient_name": "Milk"}
            )

            print("\nTool result:")
            print(result)


if __name__ == "__main__":
    asyncio.run(main())