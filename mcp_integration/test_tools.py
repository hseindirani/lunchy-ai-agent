import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_integration.server"]
    )

    dates = {
        "start_date": "2026-12-07",
        "end_date": "2026-12-13"
    }

    test_cases = [
        ("sales_report", dates),
        ("sales_revenue", dates),
        ("best_selling_product", dates),
        ("product_sales", {
            "product_name": "House Chicken",
            **dates
        }),
        ("inventory_report", {}),
        ("check_ingredient_stock", {
            "ingredient_name": "Milk"
        }),
        ("low_stock_report", {}),
        ("product_availability", {
            "product_name": "House Chicken"
        }),
        ("ingredient_consumption", dates),
        ("knowledge_search", {
            "query": "When does our milk supplier deliver?"
        }),
    ]

    with open("mcp_server.log", "w", encoding="utf-8") as log:
     async with stdio_client(server_params, errlog=log) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            passed = 0

            for tool_name, arguments in test_cases:
                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                if result.is_error:
                    print(f"FAILED: {tool_name}")
                    print(result.content)
                else:
                    print(f"PASSED: {tool_name}")
                    passed += 1

            print(f"\nResult: {passed}/{len(test_cases)} tools passed")


if __name__ == "__main__":
    asyncio.run(main())