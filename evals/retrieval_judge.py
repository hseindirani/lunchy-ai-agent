import os
import json

from agent.client import ClaudeClient
from agent.exceptions import AgentError
from evals.retrieval_prompt import RETRIEVAL_JUDGE_PROMPT


class RetrievalJudge:

    def __init__(self):

        self.client = ClaudeClient(
            model=os.getenv(
                "EVAL_JUDGE_MODEL",
                "claude-sonnet-5-5"
            ),
            max_tokens=int(
                os.getenv("EVAL_JUDGE_MAX_TOKENS", "2000")
            )
        )

    def build_evaluation_input(
        self,
        test_case: dict,
        chunks: list[dict]
    ) -> dict:

        return {
            "question": test_case["input"],
            "expected_facts": test_case["expected_facts"],
            "retrieved_chunks": [
                {
                    "source": chunk["source"],
                    "chunk_index": chunk["chunk_index"],
                    "content": chunk["content"]
                }
                for chunk in chunks
            ]
        }

    def validate_result(
        self,
        result: dict,
        chunk_count: int,
        fact_count: int
    ) -> dict:

        required_fields = {
            "chunk_relevance",
            "fact_coverage",
            "reasoning"
        }

        if (
            not isinstance(result, dict)
            or set(result.keys()) != required_fields
        ):
            raise AgentError(
                "Invalid retrieval judge response."
            )

        expected_lengths = {
            "chunk_relevance": chunk_count,
            "fact_coverage": fact_count
        }

        for field, expected_length in expected_lengths.items():

            values = result[field]

            if (
                not isinstance(values, list)
                or len(values) != expected_length
                or not all(
                    isinstance(value, bool)
                    for value in values
                )
            ):
                raise AgentError(
                    f"Invalid retrieval judge field: {field}"
                )

        if (
            not isinstance(result["reasoning"], str)
            or not result["reasoning"].strip()
        ):
            raise AgentError(
                "Retrieval judge reasoning cannot be empty."
            )

        return result

    def calculate_metrics(self, result: dict) -> dict:

        relevance = result["chunk_relevance"]
        coverage = result["fact_coverage"]

        precision = (
            sum(relevance) / len(relevance)
            if relevance else None
        )

        recall = (
            sum(coverage) / len(coverage)
            if coverage else None
        )

        return {
            "context_precision": (
                round(precision, 4)
                if precision is not None else None
            ),
            "context_recall": (
                round(recall, 4)
                if recall is not None else None
            ),
            "relevant_chunks": sum(relevance),
            "total_chunks": len(relevance),
            "covered_facts": sum(coverage),
            "total_expected_facts": len(coverage)
        }

    def evaluate(
        self,
        test_case: dict,
        chunks: list[dict]
    ) -> dict:

        evaluation_input = self.build_evaluation_input(
            test_case, chunks
        )

        if not chunks:

            result = {
                "chunk_relevance": [],
                "fact_coverage": [
                    False
                    for _ in test_case["expected_facts"]
                ],
                "reasoning": "No document chunks were retrieved."
            }

            return {
                **result,
                **self.calculate_metrics(result)
            }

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
            system_prompt=RETRIEVAL_JUDGE_PROMPT
        )

        if response.stop_reason != "end_turn":
            raise AgentError(
                f"Unexpected retrieval judge stop reason: "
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
                "Retrieval judge returned invalid JSON."
            ) from error

        result = self.validate_result(
            result,
            chunk_count=len(chunks),
            fact_count=len(test_case["expected_facts"])
        )

        return {
            **result,
            **self.calculate_metrics(result)
        }