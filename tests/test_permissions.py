import unittest

from unittest.mock import patch

from agent.permissions import (
    authorize_tool,
    READ_ONLY_TOOLS,
    WRITE_TOOLS
)


class TestPermissions(unittest.IsolatedAsyncioTestCase):

    async def test_read_only_tools(self):

        with patch("builtins.input") as mock_input:

            for tool_name in READ_ONLY_TOOLS:

                result = await authorize_tool(tool_name, {})

                self.assertIsNone(result)

            mock_input.assert_not_called()

    async def test_unknown_tool(self):

        with patch("builtins.input") as mock_input:

            result = await authorize_tool(
                "unknown_tool",
                {}
            )

            self.assertTrue(result["is_error"])

            self.assertEqual(
                result["error_type"],
                "permission_denied"
            )

            mock_input.assert_not_called()

    async def test_write_tool_confirmed(self):

        for tool_name in WRITE_TOOLS:

            with self.subTest(tool=tool_name):

                with patch(
                    "builtins.input",
                    return_value="yes"
                ) as confirmation:

                    result = await authorize_tool(
                        tool_name,
                        {}
                    )

                    self.assertIsNone(result)
                    confirmation.assert_called_once()

    async def test_write_tool_declined(self):

        for tool_name in WRITE_TOOLS:

            with self.subTest(tool=tool_name):

                with patch(
                    "builtins.input",
                    return_value="no"
                ):

                    result = await authorize_tool(
                        tool_name,
                        {}
                    )

                    self.assertTrue(result["is_error"])

                    self.assertEqual(
                        result["error_type"],
                        "user_declined"
                    )

    async def test_invalid_confirmation(self):

        for tool_name in WRITE_TOOLS:

            for confirmation in ["", "maybe", "y", "approve"]:

                with self.subTest(
                    tool=tool_name,
                    confirmation=confirmation
                ):

                    with patch(
                        "builtins.input",
                        return_value=confirmation
                    ):

                        result = await authorize_tool(
                            tool_name,
                            {}
                        )

                        self.assertTrue(result["is_error"])

                        self.assertEqual(
                            result["error_type"],
                            "user_declined"
                        )

    async def test_confirmation_input_closed(self):

        for tool_name in WRITE_TOOLS:

            with self.subTest(tool=tool_name):

                with patch(
                    "builtins.input",
                    side_effect=EOFError
                ):

                    result = await authorize_tool(
                        tool_name,
                        {}
                    )

                    self.assertTrue(result["is_error"])

                    self.assertEqual(
                        result["error_type"],
                        "user_declined"
                    )

    async def test_human_decision_tools_are_denied(self):

        forbidden_tools = [
            "record_approval_decision",
            "approve_purchase_order",
            "reject_purchase_order"
        ]

        with patch("builtins.input") as mock_input:

            for tool_name in forbidden_tools:

                with self.subTest(tool=tool_name):

                    result = await authorize_tool(
                        tool_name,
                        {"order_id": 12}
                    )

                    self.assertTrue(result["is_error"])

                    self.assertEqual(
                        result["error_type"],
                        "permission_denied"
                    )

            mock_input.assert_not_called()

    def test_tool_classification(self):

        self.assertTrue(
            READ_ONLY_TOOLS.isdisjoint(WRITE_TOOLS)
        )

        self.assertEqual(len(READ_ONLY_TOOLS), 15)
        self.assertEqual(len(WRITE_TOOLS), 2)

        self.assertIn(
            "request_purchase_order_approval",
            WRITE_TOOLS
        )

        self.assertIn(
            "purchase_order_approval_history",
            READ_ONLY_TOOLS
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)