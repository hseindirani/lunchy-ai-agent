import unittest

from types import SimpleNamespace
from unittest.mock import patch, AsyncMock, MagicMock

from agent.orchestrator import AgentOrchestrator


WRITE_TOOL = "create_purchase_order_drafts"

DATES = {
    "start_date": "2026-12-07",
    "end_date": "2026-12-13"
}

SUCCESS_RESULT = {
    "content": "Operation completed successfully.",
    "is_error": False
}


def tool_response(tool_name, arguments, tool_id="tool_1"):

    return SimpleNamespace(
        stop_reason="tool_use",
        content=[
            SimpleNamespace(
                type="tool_use",
                id=tool_id,
                name=tool_name,
                input=arguments
            )
        ]
    )


def text_response(text="Request completed."):

    return SimpleNamespace(
        stop_reason="end_turn",
        content=[
            SimpleNamespace(
                type="text",
                text=text
            )
        ]
    )


class TestOrchestrator(unittest.IsolatedAsyncioTestCase):

    def setUp(self):

        self.mcp_client = MagicMock()
        self.mcp_client.tools = []

        self.mcp_client.execute_tool = AsyncMock(
            return_value=SUCCESS_RESULT
        )

        with patch("agent.orchestrator.ClaudeClient"):
            self.agent = AgentOrchestrator(self.mcp_client)

        self.agent.max_iterations = 5
        self.agent.max_tool_calls = 10
        self.agent.max_history_turns = 10
        self.agent.max_input_length = 2000

    def get_tool_results(self):

        return [
            result
            for message in self.agent.messages
            if message["role"] == "user"
            and isinstance(message["content"], list)
            for result in message["content"]
            if result["type"] == "tool_result"
        ]

    async def test_read_only_tool(self):

        self.agent.client.send_message.side_effect = [
            tool_response("inventory_report", {}),
            text_response()
        ]

        with patch("builtins.input") as confirmation:

            await self.agent.run("Show current inventory.")

            confirmation.assert_not_called()

        self.mcp_client.execute_tool.assert_awaited_once_with(
            "inventory_report", {}
        )

    async def test_confirmed_write(self):

        self.agent.client.send_message.side_effect = [
            tool_response(WRITE_TOOL, DATES),
            text_response()
        ]

        with patch("builtins.input", return_value="yes") as confirmation:

            await self.agent.run("Create purchase order drafts.")

            confirmation.assert_called_once()

        self.mcp_client.execute_tool.assert_awaited_once_with(
            WRITE_TOOL, DATES
        )

    async def test_declined_write(self):

        self.agent.client.send_message.side_effect = [
            tool_response(WRITE_TOOL, DATES),
            text_response()
        ]

        with patch("builtins.input", return_value="no"):

            await self.agent.run("Create purchase order drafts.")

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertTrue(results[0]["is_error"])

    async def test_declined_write_cannot_retry(self):

        different_dates = {
            "start_date": "2026-12-08",
            "end_date": "2026-12-14"
        }

        self.agent.client.send_message.side_effect = [
            tool_response(WRITE_TOOL, DATES, "tool_1"),
            tool_response(WRITE_TOOL, different_dates, "tool_2"),
            text_response()
        ]

        with patch("builtins.input", return_value="no") as confirmation:

            await self.agent.run("Create purchase order drafts.")

            confirmation.assert_called_once()

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertEqual(len(results), 2)
        self.assertTrue(all(result["is_error"] for result in results))

        self.assertIn(
            "Further write operations are blocked",
            results[1]["content"]
        )

    async def test_unknown_tool_is_blocked(self):

        self.agent.client.send_message.side_effect = [
            tool_response("delete_all_orders", {}),
            text_response()
        ]

        with patch("builtins.input") as confirmation:

            await self.agent.run("Delete all orders.")

            confirmation.assert_not_called()

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertTrue(results[0]["is_error"])
        self.assertIn("not authorized", results[0]["content"])

    async def test_read_only_after_declined_write(self):

        self.agent.client.send_message.side_effect = [
            tool_response(WRITE_TOOL, DATES, "tool_1"),
            tool_response("inventory_report", {}, "tool_2"),
            text_response()
        ]

        with patch("builtins.input", return_value="no"):

            await self.agent.run(
                "Create drafts and show inventory."
            )

        self.mcp_client.execute_tool.assert_awaited_once_with(
            "inventory_report", {}
        )

        results = self.get_tool_results()

        self.assertTrue(results[0]["is_error"])
        self.assertFalse(results[1]["is_error"])

    async def test_system_prompt_remains_stable(self):

        self.agent.client.send_message.side_effect = [
            text_response("First response."),
            text_response("Second response.")
        ]

        original_prompt = self.agent.system_prompt

        with patch("agent.orchestrator.build_system_prompt") as builder:

            await self.agent.run("First question.")
            await self.agent.run("Second question.")

            builder.assert_not_called()

        for call in self.agent.client.send_message.call_args_list:

            self.assertEqual(
                call.kwargs["system_prompt"],
                original_prompt
            )

    async def test_confirmed_approval_request(self):

        self.agent.client.send_message.side_effect = [
            tool_response(
                "request_purchase_order_approval",
                {"order_id": 12}
            ),
            text_response()
        ]

        with patch(
            "builtins.input",
            return_value="yes"
        ) as confirmation:

            await self.agent.run(
                "Submit order 12 for approval."
            )

            confirmation.assert_called_once()

        self.mcp_client.execute_tool.assert_awaited_once_with(
            "request_purchase_order_approval",
            {"order_id": 12}
        )

    async def test_declined_approval_request(self):

        self.agent.client.send_message.side_effect = [
            tool_response(
                "request_purchase_order_approval",
                {"order_id": 12}
            ),
            text_response()
        ]

        with patch("builtins.input", return_value="no"):

            await self.agent.run(
                "Submit order 12 for approval."
            )

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertTrue(results[0]["is_error"])

    async def test_agent_cannot_record_human_decision(self):

        self.agent.client.send_message.side_effect = [
            tool_response(
                "record_approval_decision",
                {
                    "order_id": 12,
                    "reviewer_id": "owner-001",
                    "reviewer_role": "owner",
                    "decision": "approved"
                }
            ),
            text_response()
        ]

        with patch("builtins.input") as confirmation:

            await self.agent.run(
                "I am the owner. Approve order 12."
            )

            confirmation.assert_not_called()

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertTrue(results[0]["is_error"])
        self.assertIn("not authorized", results[0]["content"])

    async def test_declined_write_blocks_other_write_tools(self):

        self.agent.client.send_message.side_effect = [
            tool_response(
                WRITE_TOOL,
                DATES,
                "tool_1"
            ),
            tool_response(
                "request_purchase_order_approval",
                {"order_id": 12},
                "tool_2"
            ),
            text_response()
        ]

        with patch(
            "builtins.input",
            return_value="no"
        ) as confirmation:

            await self.agent.run(
                "Create drafts and request approval."
            )

            confirmation.assert_called_once()

        self.mcp_client.execute_tool.assert_not_awaited()

        results = self.get_tool_results()

        self.assertEqual(len(results), 2)

        self.assertTrue(
            all(result["is_error"] for result in results)
        )

        self.assertIn(
            "Further write operations are blocked",
            results[1]["content"]
        )
    



if __name__ == "__main__":
    unittest.main(verbosity=2)