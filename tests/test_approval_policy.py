import unittest

from decimal import Decimal

from services.approval_policy import (
    get_required_approvals,
    evaluate_approval
)


class TestApprovalPolicy(unittest.TestCase):

    def test_standard_order(self):

        self.assertEqual(
            get_required_approvals(Decimal("2500")),
            {"manager"}
        )

    def test_threshold_boundary(self):

        self.assertEqual(
            get_required_approvals(Decimal("3000")),
            {"manager"}
        )

    def test_high_value_order(self):

        self.assertEqual(
            get_required_approvals(Decimal("3000.01")),
            {"manager", "owner"}
        )

    def test_manager_approves_standard_order(self):

        status = evaluate_approval(
            "pending_approval",
            Decimal("2500"),
            set(),
            "manager",
            "approved"
        )

        self.assertEqual(status, "approved")

    def test_partial_approval(self):

        status = evaluate_approval(
            "pending_approval",
            Decimal("4500"),
            set(),
            "manager",
            "approved"
        )

        self.assertEqual(status, "pending_approval")

    def test_complete_high_value_approval(self):

        status = evaluate_approval(
            "pending_approval",
            Decimal("4500"),
            {"manager"},
            "owner",
            "approved"
        )

        self.assertEqual(status, "approved")

    def test_rejection(self):

        status = evaluate_approval(
            "pending_approval",
            Decimal("4500"),
            {"manager"},
            "owner",
            "rejected"
        )

        self.assertEqual(status, "rejected")

    def test_unauthorized_role(self):

        with self.assertRaises(PermissionError):

            evaluate_approval(
                "pending_approval",
                Decimal("2500"),
                set(),
                "agent",
                "approved"
            )

    def test_duplicate_approval(self):

        with self.assertRaises(ValueError):

            evaluate_approval(
                "pending_approval",
                Decimal("4500"),
                {"manager"},
                "manager",
                "approved"
            )

    def test_invalid_status(self):

        for status in ["draft", "approved", "rejected"]:

            with self.subTest(status=status):

                with self.assertRaises(ValueError):

                    evaluate_approval(
                        status,
                        Decimal("2500"),
                        set(),
                        "manager",
                        "approved"
                    )

    def test_invalid_decision(self):

        with self.assertRaises(ValueError):

            evaluate_approval(
                "pending_approval",
                Decimal("2500"),
                set(),
                "manager",
                "unknown"
            )

    def test_invalid_cost(self):

        for cost in ["0", "-100", "NaN", "Infinity"]:

            with self.subTest(cost=cost):

                with self.assertRaises(ValueError):

                    get_required_approvals(Decimal(cost))

    def test_unnecessary_owner_approval(self):

        with self.assertRaises(PermissionError):

            evaluate_approval(
                "pending_approval",
                Decimal("2500"),
                set(),
                "owner",
                "approved"
            )

    def test_inconsistent_existing_approvals(self):

        with self.assertRaises(ValueError):

            evaluate_approval(
                "pending_approval",
                Decimal("2500"),
                {"owner"},
                "manager",
                "approved"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)