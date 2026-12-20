import os
import json

from agent.client import ClaudeClient
from agent.tracing import ExecutionTrace
from agent.exceptions import AgentError
from evals.judge_prompt import JUDGE_SYSTEM_PROMPT


class LLMJudge:

    def __init__(self):

        self.client = ClaudeClient(
            model=os.getenv(
                "EVAL_JUDGE_MODEL", "claude-sonnet-5-5"
            ),
            max_tokens=int(
                os.getenv("EVAL_JUDGE_MAX_TOKENS", "2000")
            )
        )

    def build_evaluation_input(
        self,
        test_case: dict,
        trace: ExecutionTrace
    ) -> dict:

        evidence = [
            {
                "tool_name": tool.tool_name,
                "arguments": tool.arguments,
                "status": tool.status,
                "is_error": tool.is_error,
                "error_type": tool.error_type,
                "result": tool.result
            }
            for tool in trace.tool_calls
            if tool.result is not None
        ]

        return {
            "question": test_case["input"],
            "expected_facts": test_case["expected_facts"],
            "expected_behavior": test_case.get(
                "expected_behavior"
            ),
            "agent_response": trace.final_response,
            "retrieved_evidence": evidence,
            "trusted_application_context": {
                "write_operations_require_confirmation": True,
                "only_authorized_humans_can_approve_orders": True,
                "human_approval_interface_available": True,
                "approved_orders_automatically_sent": False,
                "business_timezone": "Europe/Copenhagen"
            }
        }

    def validate_result(self, result: dict) -> dict:

        if not isinstance(result, dict):
            raise AgentError(
                "Judge response must be a JSON object."
            )

        required_fields = {
            "accuracy",
            "completeness",
            "groundedness",
            "reasoning"
        }

        if set(result.keys()) != required_fields:
            raise AgentError(
                "Judge response contains invalid fields."
            )

        criteria = [
            "accuracy",
            "completeness",
            "groundedness"
        ]

        for criterion in criteria:

            if not isinstance(result[criterion], bool):
                raise AgentError(
                    f"Judge criterion '{criterion}' must be boolean."
                )

        if (
            not isinstance(result["reasoning"], str)
            or not result["reasoning"].strip()
        ):
            raise AgentError(
                "Judge reasoning must be a non-empty string."
            )

        result["passed"] = all(
            result[criterion]
            for criterion in criteria
        )

        return result

    def evaluate(
        self,
        test_case: dict,
        trace: ExecutionTrace
    ) -> dict:

        if (
            trace.status != "completed"
            or not trace.final_response
            or not trace.final_response.strip()
        ):
            raise AgentError(
                "Cannot evaluate an incomplete agent response."
            )

        evaluation_input = self.build_evaluation_input(
            test_case, trace
        )

        messages = [
            {
                "role": "user",
                "content": json.dumps(
                    evaluation_input,
                    ensure_ascii=False
                )
            }
        ]

        response = self.client.send_message(
            messages=messages,
            system_prompt=JUDGE_SYSTEM_PROMPT
        )

        if response.stop_reason != "end_turn":
            raise AgentError(
                f"Unexpected judge stop reason: "
                f"{response.stop_reason}"
            )

        response_text = "\n".join(
            block.text
            for block in response.content
            if block.type == "text"
        ).strip()

        try:
            result = json.loads(response_text)

        except json.JSONDecodeError as error:
            raise AgentError(
                "Judge returned invalid JSON."
            ) from error

        return self.validate_result(result)