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

        with patch("builtins.input", return_value="yes"):

            result = await authorize_tool(
                "create_purchase_order_drafts",
                {
                    "start_date": "2026-12-08",
                    "end_date": "2026-12-14"
                }
            )

            self.assertIsNone(result)

    async def test_write_tool_declined(self):

        with patch("builtins.input", return_value="no"):

            result = await authorize_tool(
                "create_purchase_order_drafts",
                {}
            )

            self.assertTrue(result["is_error"])

            self.assertEqual(
                result["error_type"],
                "user_declined"
            )

    async def test_invalid_confirmation(self):

        for confirmation in ["", "maybe", "y", "approve"]:

            with self.subTest(confirmation=confirmation):

                with patch(
                    "builtins.input",
                    return_value=confirmation
                ):

                    result = await authorize_tool(
                        "create_purchase_order_drafts",
                        {}
                    )

                    self.assertTrue(result["is_error"])

                    self.assertEqual(
                        result["error_type"],
                        "user_declined"
                    )

    async def test_confirmation_input_closed(self):

        with patch("builtins.input", side_effect=EOFError):

            result = await authorize_tool(
                "create_purchase_order_drafts",
                {}
            )

            self.assertTrue(result["is_error"])

            self.assertEqual(
                result["error_type"],
                "user_declined"
            )

    def test_tool_classification(self):

        self.assertTrue(
            READ_ONLY_TOOLS.isdisjoint(WRITE_TOOLS)
        )

        self.assertEqual(len(READ_ONLY_TOOLS), 14)

        self.assertEqual(len(WRITE_TOOLS), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)