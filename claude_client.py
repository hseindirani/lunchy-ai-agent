from anthropic import Anthropic
from dotenv import load_dotenv
from tools import tools, tool_registry

load_dotenv()

client = Anthropic()

system_prompt = (
    "You are Lunchy's business assistant. "
    "You help manage sales, inventory and business operations. "
    "Keep your answers short and professional. "
    "Never invent business data."
)

user_input = input("You: ")

messages = [
    {
        "role": "user",
        "content": user_input
    }
]

max_iterations = 5

for iteration in range(max_iterations):

    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        system=system_prompt,
        tools=tools,
        messages=messages
    )

    if response.stop_reason == "end_turn":
        for block in response.content:
            if block.type == "text":
                print("Lunchy AI:", block.text)

        break

    if response.stop_reason != "tool_use":
        print("Unexpected stop reason:", response.stop_reason)
        break

    messages.append({
        "role": "assistant",
        "content": response.content
    })

    tool_results = []

    for block in response.content:
        if block.type == "tool_use":

            print("Executing tool:", block.name)

            try:
                function = tool_registry[block.name]
                result = function(**block.input)
                is_error = False

            except KeyError:
                result = f"Unknown tool: {block.name}"
                is_error = True

            except (ValueError, TypeError) as error:
                result = str(error)
                is_error = True

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": str(result),
                "is_error": is_error
            })

    messages.append({
        "role": "user",
        "content": tool_results
    })

else:
    print("Maximum iterations reached.")