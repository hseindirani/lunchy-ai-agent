import asyncio

from mcp_integration.client import MCPClient
from agent.permissions import READ_ONLY_TOOLS


async def main():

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
        ("purchasing_requirements", dates),
        ("purchasing_recommendations", dates),
        ("purchase_order_list", {}),
        ("purchase_order_details", {
            "order_id": 14
        }),
        ("purchase_order_approval_history", {
            "order_id": 14
        }),
    ]

    tested_tools = {
        tool_name for tool_name, _ in test_cases
    }

    assert tested_tools == READ_ONLY_TOOLS

    mcp_client = MCPClient()

    async with mcp_client.connect():

        passed = 0

        for tool_name, arguments in test_cases:

            result = await mcp_client.execute_tool(
                tool_name,
                arguments
            )

            if result["is_error"]:
                print(f"FAILED: {tool_name}")
                print(result["content"])

            else:
                print(f"PASSED: {tool_name}")
                passed += 1

        print(
            f"\nResult: {passed}/{len(test_cases)} tools passed"
        )

        assert passed == len(test_cases), \
            "MCP integration test failed."


if __name__ == "__main__":
    asyncio.run(main())