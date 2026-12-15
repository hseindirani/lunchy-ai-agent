from anthropic import Anthropic
from dotenv import load_dotenv
from tools import tools
from sales import get_daily_revenue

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

response = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=500,
    system=system_prompt,
    tools=tools,
    messages=messages
)

if response.stop_reason == "tool_use":

    messages.append({
        "role": "assistant",
        "content": response.content
    })

    for block in response.content:
        if block.type == "tool_use":
            if block.name == "get_daily_revenue":
                result = get_daily_revenue()

                messages.append({
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": str(result)
                        }
                    ]
                })

    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        system=system_prompt,
        tools=tools,
        messages=messages
    )

for block in response.content:
    if block.type == "text":
        print("Lunchy AI:", block.text)