import os
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


class ClaudeClient:

    def __init__(self):
        self.client = Anthropic()
        self.model = os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
        self.max_tokens = int(os.getenv("ANTHROPIC_MAX_TOKENS", "1500"))

    def send_message(self, messages: list, system_prompt: str, tools: list):

        return self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system_prompt,
            tools=tools,
            messages=messages
        )