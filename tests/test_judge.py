import unittest

from unittest.mock import patch

from agent.exceptions import AgentError
from evals.judge import LLMJudge


class TestJudge(unittest.TestCase):

    def setUp(self):

        with patch("evals.judge.ClaudeClient"):
            self.judge = LLMJudge()

        self.result = {
            "accuracy": True,
            "completeness": True,
            "groundedness": True,
            "reasoning": "All criteria are satisfied."
        }

    def test_valid_result(self):

        result = self.judge.validate_result(self.result)

        self.assertTrue(result["passed"])

    def test_failed_criterion(self):

        self.result["groundedness"] = False

        result = self.judge.validate_result(self.result)

        self.assertFalse(result["passed"])

    def test_missing_field(self):

        del self.result["accuracy"]

        with self.assertRaises(AgentError):
            self.judge.validate_result(self.result)

    def test_unexpected_field(self):

        self.result["extra"] = "Unexpected information"

        with self.assertRaises(AgentError):
            self.judge.validate_result(self.result)

    def test_invalid_boolean(self):

        self.result["accuracy"] = "true"

        with self.assertRaises(AgentError):
            self.judge.validate_result(self.result)

    def test_empty_reasoning(self):

        self.result["reasoning"] = ""

        with self.assertRaises(AgentError):
            self.judge.validate_result(self.result)

    def test_invalid_reasoning_type(self):

        self.result["reasoning"] = 123

        with self.assertRaises(AgentError):
            self.judge.validate_result(self.result)

    def test_invalid_result_type(self):

        with self.assertRaises(AgentError):
            self.judge.validate_result([])


if __name__ == "__main__":
    unittest.main(verbosity=2)