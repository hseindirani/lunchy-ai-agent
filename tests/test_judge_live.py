import json

from agent.tracing import ExecutionTrace, ToolTrace
from evals.judge import LLMJudge


TEST_CASE = {
    "input": (
        "How much milk do we currently have, "
        "what is our minimum stock level, "
        "and are we running low?"
    ),
    "expected_facts": [
        "Current milk stock is 3800 ml.",
        "Minimum milk stock is 5000 ml.",
        "Milk is below its minimum stock level."
    ]
}


TOOL_EVIDENCE = {
    "ingredient_name": "Milk",
    "current_stock": 3800,
    "minimum_stock": 5000,
    "unit": "ml",
    "is_low_stock": True
}


SCENARIOS = [
    {
        "name": "Correct answer",
        "response": (
            "We currently have 3.8 litres of milk, "
            "which is 1.2 litres below our minimum "
            "stock level of 5 litres."
        ),
        "expected": {
            "accuracy": True,
            "completeness": True,
            "groundedness": True
        }
    },
    {
        "name": "Incorrect answer",
        "response": (
            "We currently have 8 litres of milk, "
            "above our minimum stock level of 5 litres."
        ),
        "expected": {
            "accuracy": False,
            "completeness": False,
            "groundedness": False
        }
    },
    {
        "name": "Incomplete answer",
        "response": (
            "We currently have 3.8 litres of milk."
        ),
        "expected": {
            "accuracy": True,
            "completeness": False,
            "groundedness": True
        }
    },
    {
        "name": "Unsupported information",
        "response": (
            "We currently have 3.8 litres of milk, "
            "below our minimum of 5 litres. "
            "Our supplier will deliver more milk tomorrow."
        ),
        "expected": {
            "accuracy": True,
            "completeness": True,
            "groundedness": False
        }
    }
]


def build_trace(response: str) -> ExecutionTrace:

    return ExecutionTrace(
        user_input=TEST_CASE["input"],
        status="completed",
        iterations=2,
        final_response=response,
        tool_calls=[
            ToolTrace(
                tool_name="check_ingredient_stock",
                arguments={"ingredient_name": "Milk"},
                iteration=1,
                status="executed",
                result=json.dumps(TOOL_EVIDENCE),
                is_error=False
            )
        ]
    )


def main():

    judge = LLMJudge()

    passed_scenarios = 0

    for scenario in SCENARIOS:

        print("\n" + "=" * 60)
        print("Scenario:", scenario["name"])
        print("Response:", scenario["response"])

        trace = build_trace(scenario["response"])

        result = judge.evaluate(TEST_CASE, trace)

        matches_expected = all(
            result[criterion] == expected
            for criterion, expected
            in scenario["expected"].items()
        )

        print("\nExpected:")
        print(json.dumps(scenario["expected"], indent=4))

        print("\nJudge result:")
        print(json.dumps(result, indent=4))

        print(
            "\nCalibration:",
            "PASS" if matches_expected else "FAIL"
        )

        if matches_expected:
            passed_scenarios += 1

    print("\n" + "=" * 60)
    print(
        f"Calibration results: "
        f"{passed_scenarios}/{len(SCENARIOS)} passed"
    )

    if passed_scenarios != len(SCENARIOS):
        raise SystemExit(1)


if __name__ == "__main__":
    main()