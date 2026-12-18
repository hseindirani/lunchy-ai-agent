from mcp.server.mcpserver import MCPServer

from inventory import get_ingredient_stock


mcp = MCPServer("Lunchy Business Tools")


@mcp.tool()
def check_ingredient_stock(ingredient_name: str) -> dict:
    """Returns current stock and minimum threshold for an ingredient."""

    return get_ingredient_stock(ingredient_name)


if __name__ == "__main__":
    mcp.run(transport="stdio")