import unittest

from unittest.mock import patch

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from database import engine
from models.purchase_order import PurchaseOrder
from models.purchase_order_approval import PurchaseOrderApproval

from services.approval import (
    request_purchase_order_approval,
    record_approval_decision,
    get_purchase_order_approvals
)


class TestApprovalService(unittest.TestCase):

    def setUp(self):

        self.connection = engine.connect()
        self.addCleanup(self.connection.close)

        self.transaction = self.connection.begin()
        self.addCleanup(self.transaction.rollback)

        self.test_session = sessionmaker(
            bind=self.connection,
            join_transaction_mode="create_savepoint"
        )

        self.patcher = patch(
            "services.approval.SessionLocal",
            self.test_session
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_request_approval(self):

        result = request_purchase_order_approval(11)

        self.assertEqual(
            result["status"],
            "pending_approval"
        )

        self.assertEqual(
            result["required_approvals"],
            ["manager"]
        )

    def test_standard_order_approval(self):

        request_purchase_order_approval(11)

        result = record_approval_decision(
            order_id=11,
            reviewer_id="manager-001",
            reviewer_role="manager",
            decision="approved"
        )

        self.assertEqual(result["status"], "approved")
        self.assertEqual(result["remaining_approvals"], [])

        history = get_purchase_order_approvals(11)

        self.assertEqual(len(history["decisions"]), 1)
        self.assertEqual(history["status"], "approved")

    def test_high_value_order_approval(self):

        request_purchase_order_approval(12)

        first_result = record_approval_decision(
            order_id=12,
            reviewer_id="manager-001",
            reviewer_role="manager",
            decision="approved"
        )

        self.assertEqual(
            first_result["status"],
            "pending_approval"
        )

        self.assertEqual(
            first_result["remaining_approvals"],
            ["owner"]
        )

        second_result = record_approval_decision(
            order_id=12,
            reviewer_id="owner-001",
            reviewer_role="owner",
            decision="approved"
        )

        self.assertEqual(
            second_result["status"],
            "approved"
        )

        history = get_purchase_order_approvals(12)

        self.assertEqual(len(history["decisions"]), 2)

    def test_rejection(self):

        request_purchase_order_approval(13)

        result = record_approval_decision(
            order_id=13,
            reviewer_id="manager-001",
            reviewer_role="manager",
            decision="rejected",
            comment="Purchasing is not required."
        )

        self.assertEqual(result["status"], "rejected")

        history = get_purchase_order_approvals(13)

        self.assertEqual(
            history["decisions"][0]["comment"],
            "Purchasing is not required."
        )

    def test_duplicate_role(self):

        request_purchase_order_approval(12)

        record_approval_decision(
            12, "manager-001", "manager", "approved"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                12, "manager-002", "manager", "approved"
            )

    def test_duplicate_reviewer(self):

        request_purchase_order_approval(12)

        record_approval_decision(
            12, "reviewer-001", "manager", "approved"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                12, "reviewer-001", "owner", "approved"
            )

    def test_unauthorized_role(self):

        request_purchase_order_approval(11)

        with self.assertRaises(PermissionError):

            record_approval_decision(
                11, "agent-001", "agent", "approved"
            )

        history = get_purchase_order_approvals(11)

        self.assertEqual(history["decisions"], [])
        self.assertEqual(history["status"], "pending_approval")

    def test_approval_without_request(self):

        with self.assertRaises(ValueError):

            record_approval_decision(
                11, "manager-001", "manager", "approved"
            )

    def test_duplicate_approval_request(self):

        request_purchase_order_approval(11)

        with self.assertRaises(ValueError):

            request_purchase_order_approval(11)

    def test_decision_after_rejection(self):

        request_purchase_order_approval(12)

        record_approval_decision(
            12, "manager-001", "manager", "rejected"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                12, "owner-001", "owner", "approved"
            )

    def test_database_persistence(self):

        request_purchase_order_approval(11)

        record_approval_decision(
            11, "manager-001", "manager", "approved"
        )

        with self.test_session() as session:

            order = session.get(PurchaseOrder, 11)

            approval = session.scalar(
                select(PurchaseOrderApproval)
                .where(
                    PurchaseOrderApproval.purchase_order_id == 11
                )
            )

            self.assertEqual(order.status, "approved")
            self.assertIsNotNone(approval)
            self.assertEqual(approval.decision, "approved")
            self.assertEqual(approval.reviewer_id, "manager-001")


if __name__ == "__main__":
    unittest.main(verbosity=2)