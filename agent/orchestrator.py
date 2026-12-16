from agent.client import ClaudeClient
from agent.prompts import build_system_prompt
from tools import tools, tool_registry
from agent.serialization import serialize_tool_result
from sqlalchemy.exc import SQLAlchemyError


class AgentOrchestrator:

    def __init__(self):
        self.client = ClaudeClient()
        self.max_iterations = 5
        self.messages = []

    def reset_conversation(self):
        self.messages.clear()

    def run(self, user_input: str) -> str:

        messages = self.messages.copy()

        messages.append({
            "role": "user",
            "content": user_input
        })

        system_prompt = build_system_prompt()

        for iteration in range(self.max_iterations):

            response = self.client.send_message(
                messages=messages,
                system_prompt=system_prompt,
                tools=tools
            )

            if response.stop_reason == "end_turn":

                messages.append({
                    "role": "assistant",
                    "content": response.content
                })

                self.messages = messages

                return "\n".join(
                    block.text
                    for block in response.content
                    if block.type == "text"
                )

            if response.stop_reason == "max_tokens":
                return "Response exceeded the configured output token limit."

            if response.stop_reason != "tool_use":
                return f"Unexpected stop reason: {response.stop_reason}"

            messages.append({
                "role": "assistant",
                "content": response.content
            })

            tool_results = []

            for block in response.content:
                if block.type == "tool_use":

                    result = self.execute_tool(
                        block.name,
                        block.input
                    )

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result["content"],
                        "is_error": result["is_error"]
                    })

            messages.append({
                "role": "user",
                "content": tool_results
            })

        return "Maximum iterations reached."

    def execute_tool(self, tool_name: str, tool_input: dict) -> dict:

        print("Executing tool:", tool_name, tool_input)

        if tool_name not in tool_registry:
            return {
                "content": f"Unknown tool: {tool_name}",
                "is_error": True
            }

        try:
            function = tool_registry[tool_name]
            result = function(**tool_input)

            return {
                "content": serialize_tool_result(result),
                "is_error": False
            }

        except (ValueError, TypeError) as error:
            return {
                "content": str(error),
                "is_error": True
            }

        except SQLAlchemyError:
            return {
                "content": "Unable to retrieve business data due to a database error.",
                "is_error": True
            }