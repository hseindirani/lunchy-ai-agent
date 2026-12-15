from tools import tool_registry

tool_name = "get_product_sales"

arguments = {
    "product_name": "Milkshake"
}

function = tool_registry[tool_name]

result = function(**arguments)

print(result)