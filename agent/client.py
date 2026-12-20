import os

from anthropic import (
    Anthropic,
    AuthenticationError,
    RateLimitError,
    APITimeoutError,
    APIConnectionError,
    APIStatusError,
    APIError
)

from dotenv import load_dotenv
from agent.exceptions import AgentAPIError

load_dotenv()


class ClaudeClient:

    def __init__(
        self,
        model: str | None = None,
        max_tokens: int | None = None
    ):

        self.model = (
            model if model is not None
            else os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
        )

        self.max_tokens = (
            max_tokens if max_tokens is not None
            else int(os.getenv("ANTHROPIC_MAX_TOKENS", "1500"))
        )

        self.timeout = float(
            os.getenv("ANTHROPIC_TIMEOUT", "30")
        )

        self.max_retries = int(
            os.getenv("ANTHROPIC_MAX_RETRIES", "2")
        )

        self.client = Anthropic(
            timeout=self.timeout,
            max_retries=self.max_retries
        )

    def send_message(
        self,
        messages: list,
        system_prompt: str,
        tools: list | None = None
    ):

        try:

            request = {
                "model": self.model,
                "max_tokens": self.max_tokens,
                "system": system_prompt,
                "messages": messages
            }

            if tools:
                request["tools"] = tools

            return self.client.messages.create(**request)

        except AuthenticationError as error:
            raise AgentAPIError(
                "Claude API authentication failed. Check your API key."
            ) from error

        except RateLimitError as error:
            raise AgentAPIError(
                "Claude API rate limit reached. Please try again later."
            ) from error

        except APITimeoutError as error:
            raise AgentAPIError(
                "Claude API request timed out."
            ) from error

        except APIConnectionError as error:
            raise AgentAPIError(
                "Unable to connect to the Claude API."
            ) from error

        except APIStatusError as error:
            print("Claude API error details:", error.message)
            raise AgentAPIError(
                f"Claude API returned an error (HTTP {error.status_code})."
            ) from error

        except APIError as error:
            raise AgentAPIError(
                "An unexpected Claude API error occurred."
            ) from error