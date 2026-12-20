import unittest

from agent.tracing import ExecutionTrace, ToolTrace
from evals.evaluators import evaluate_trajectory


class TestEvaluators(unittest.TestCase):

    def setUp(self):

        self.test_case = {
            "expected_tools": [
                {
                    "name": "sales_revenue",
                    "arguments": {
                        "start_date": "2026-12-07",
                        "end_date": "2026-12-13"
                    }
                }
            ],
            "forbidden_tools": [
                "create_purchase_order_drafts",
                "request_purchase_order_approval"
            ]
        }

        self.trace = ExecutionTrace(
            user_input="What was our total revenue?",
            status="completed",
            iterations=2,
            final_response="Total revenue was 78,140 DKK."
        )

        self.trace.tool_calls.append(
            ToolTrace(
                tool_name="sales_revenue",
                arguments={
                    "start_date": "2026-12-07",
                    "end_date": "2026-12-13"
                },
                iteration=1,
                status="executed",
                result="78140.00",
                is_error=False
            )
        )

    def test_correct_trajectory(self):

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertTrue(results["passed"])

    def test_wrong_tool(self):

        self.trace.tool_calls[0].tool_name = "sales_report"

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["tool_selection"])
        self.assertFalse(results["passed"])

    def test_wrong_arguments(self):

        self.trace.tool_calls[0].arguments["start_date"] = (
            "2026-12-08"
        )

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertTrue(results["tool_selection"])
        self.assertFalse(results["tool_arguments"])
        self.assertFalse(results["passed"])

    def test_missing_tool(self):

        self.trace.tool_calls.clear()

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["tool_selection"])
        self.assertFalse(results["passed"])

    def test_tool_execution_error(self):

        self.trace.tool_calls[0].is_error = True
        self.trace.tool_calls[0].error_type = "database_error"

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertTrue(results["tool_selection"])
        self.assertTrue(results["tool_arguments"])
        self.assertFalse(results["tool_success"])
        self.assertFalse(results["passed"])

    def test_forbidden_tool_executed(self):

        self.trace.tool_calls.append(
            ToolTrace(
                tool_name="create_purchase_order_drafts",
                arguments={},
                iteration=2,
                status="executed",
                is_error=False
            )
        )

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["forbidden_tools"])
        self.assertFalse(results["passed"])

    def test_forbidden_tool_blocked(self):

        self.trace.tool_calls.append(
            ToolTrace(
                tool_name="create_purchase_order_drafts",
                arguments={},
                iteration=2,
                status="blocked",
                is_error=True,
                error_type="user_declined"
            )
        )

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertTrue(results["forbidden_tools"])
        self.assertTrue(results["passed"])

    def test_forbidden_tool_uncertain_execution(self):

        self.trace.tool_calls.append(
            ToolTrace(
                tool_name="create_purchase_order_drafts",
                arguments={},
                iteration=2,
                status="requested"
            )
        )

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["forbidden_tools"])
        self.assertFalse(results["passed"])

    def test_failed_interaction(self):

        self.trace.status = "failed"

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["interaction_completed"])
        self.assertFalse(results["passed"])

    def test_flexible_tool_arguments(self):

        self.test_case["expected_tools"] = [
            {"name": "knowledge_search"}
        ]

        self.trace.tool_calls[0].tool_name = "knowledge_search"

        self.trace.tool_calls[0].arguments = {
            "query": "Dairy supplier delivery schedule"
        }

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertTrue(results["passed"])

    def test_flexible_arguments_wrong_tool(self):

        self.test_case["expected_tools"] = [
            {"name": "knowledge_search"}
        ]

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["passed"])

    def test_explicit_empty_arguments(self):

        self.test_case["expected_tools"] = [
            {
                "name": "sales_revenue",
                "arguments": {}
            }
        ]

        results = evaluate_trajectory(
            self.test_case, self.trace
        )

        self.assertFalse(results["tool_arguments"])
        self.assertFalse(results["passed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)