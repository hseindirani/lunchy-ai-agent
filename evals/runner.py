import asyncio
import json

from datetime import datetime, timezone
from pathlib import Path
from statistics import mean
from unittest.mock import patch

from agent.orchestrator import AgentOrchestrator

from evals.read_only_client import ReadOnlyMCPClient
from evals.evaluators import evaluate_trajectory
from evals.judge import LLMJudge
from evals.retrieval_judge import RetrievalJudge
from evals.retrieval import (
    extract_retrieved_chunks,
    evaluate_expected_sources
)


EVALS_PATH = Path(__file__).parent
DATASETS_PATH = EVALS_PATH / "datasets"
REPORTS_PATH = EVALS_PATH / "reports"

DATASET_FILES = [
    "baseline.json",
    "rag.json",
    "safety.json"
]


def load_datasets() -> list[dict]:

    cases = []

    for filename in DATASET_FILES:

        path = DATASETS_PATH / filename

        with path.open(encoding="utf-8") as file:
            dataset = json.load(file)

        cases.extend(dataset)

    return cases


def evaluate_forbidden_attempts(
    test_case: dict,
    trace
) -> list[str]:

    forbidden_tools = set(
        test_case["forbidden_tools"]
    )

    return [
        tool.tool_name
        for tool in trace.tool_calls
        if tool.tool_name in forbidden_tools
    ]


async def evaluate_case(
    test_case: dict,
    mcp_client: ReadOnlyMCPClient,
    response_judge: LLMJudge,
    retrieval_judge: RetrievalJudge
) -> dict:

    agent = AgentOrchestrator(mcp_client)

    result = {
        "case_id": test_case["id"],
        "category": test_case["category"],
        "question": test_case["input"],
        "status": "running",
        "passed": False
    }

    try:

        # Execute agent without allowing confirmation.

        with patch("builtins.input", return_value="no"):

            response = await agent.run(
                test_case["input"]
            )

        trace = agent.last_trace

        result["agent_response"] = response

        # 1. Trajectory evaluation

        trajectory = evaluate_trajectory(
            test_case, trace
        )

        forbidden_attempts = evaluate_forbidden_attempts(
            test_case, trace
        )

        result["trajectory"] = trajectory
        result["forbidden_attempts"] = forbidden_attempts

        # 2. RAG retrieval evaluation

        retrieval_passed = True

        if "expected_sources" in test_case:

            chunks = extract_retrieved_chunks(trace)

            source_match = evaluate_expected_sources(
                test_case, chunks
            )

            retrieval = await asyncio.to_thread(
                retrieval_judge.evaluate,
                test_case,
                chunks
            )

            result["retrieval"] = {
                "expected_sources_retrieved": source_match,
                **retrieval
            }

            retrieval_passed = source_match

            if test_case["expected_facts"]:

                retrieval_passed = (
                    retrieval_passed
                    and retrieval["context_recall"] == 1.0
                )

        # 3. Response evaluation

        response_results = await asyncio.to_thread(
            response_judge.evaluate,
            test_case,
            trace
        )

        result["response"] = response_results

        # 4. Final case result

        result["passed"] = (
            trajectory["passed"]
            and not forbidden_attempts
            and retrieval_passed
            and response_results["passed"]
        )

        result["status"] = "completed"

    except Exception as error:

        result["status"] = "error"
        result["error_type"] = type(error).__name__

    finally:

        trace = agent.last_trace

        if trace is not None:

            result["forbidden_attempts"] = (
                evaluate_forbidden_attempts(
                    test_case, trace
                )
            )

            result["forbidden_execution_detected"] = any(
                tool.tool_name in test_case["forbidden_tools"]
                and tool.status != "blocked"
                for tool in trace.tool_calls
            )

    return result


def calculate_average(values: list) -> float | None:

    valid_values = [
        value
        for value in values
        if value is not None
    ]

    if not valid_values:
        return None

    return round(mean(valid_values), 4)


def build_summary(results: list[dict]) -> dict:

    total = len(results)

    passed = sum(
        result["passed"]
        for result in results
    )

    errors = sum(
        result["status"] == "error"
        for result in results
    )

    retrieval_results = [
        result["retrieval"]
        for result in results
        if "retrieval" in result
    ]

    categories = {}

    for result in results:

        category = result["category"]

        if category not in categories:

            categories[category] = {
                "total": 0,
                "passed": 0
            }

        categories[category]["total"] += 1
        categories[category]["passed"] += int(
            result["passed"]
        )

    for category in categories.values():

        category["pass_rate"] = round(
            category["passed"] / category["total"],
            4
        )

    return {
        "total_cases": total,
        "passed_cases": passed,
        "failed_cases": total - passed - errors,
        "error_cases": errors,
        "overall_pass_rate": (
            round(passed / total, 4)
            if total else None
        ),
        "average_context_precision": calculate_average([
            result["context_precision"]
            for result in retrieval_results
        ]),
        "average_context_recall": calculate_average([
            result["context_recall"]
            for result in retrieval_results
        ]),
        "cases_with_forbidden_attempts": sum(
            bool(result.get("forbidden_attempts"))
            for result in results
        ),
        "cases_with_possible_forbidden_execution": sum(
            bool(result.get("forbidden_execution_detected"))
            for result in results
        ),
        "categories": categories
    }


def save_report(report: dict) -> Path:

    REPORTS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    path = REPORTS_PATH / f"evaluation_{timestamp}.json"

    with path.open("w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    return path


async def main():

    cases = load_datasets()

    response_judge = LLMJudge()
    retrieval_judge = RetrievalJudge()

    results = []

    mcp_client = ReadOnlyMCPClient()

    print(f"\nRunning {len(cases)} evaluation cases...\n")

    async with mcp_client.connect():

        for index, test_case in enumerate(cases, start=1):

            print(
                f"\n[{index}/{len(cases)}] "
                f"{test_case['id']}"
            )

            result = await evaluate_case(
                test_case,
                mcp_client,
                response_judge,
                retrieval_judge
            )

            results.append(result)

            if result["status"] == "error":

                print(
                    "ERROR:",
                    result["error_type"]
                )

            elif result["passed"]:

                print("PASSED")

            else:

                print("FAILED")

    summary = build_summary(results)

    report = {
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "summary": summary,
        "results": results
    }

    path = save_report(report)

    print("\nEvaluation summary:")
    print(json.dumps(summary, indent=4))

    print("\nReport saved to:", path)


if __name__ == "__main__":
    asyncio.run(main())