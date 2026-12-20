import unittest

from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from database import engine
from models.supplier import Supplier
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

        self.create_test_orders()

    def create_test_orders(self):

        with self.test_session.begin() as session:

            supplier_id = session.scalar(
                select(Supplier.id)
                .order_by(Supplier.id)
                .limit(1)
            )

            if supplier_id is None:
                self.fail("A supplier is required for approval tests.")

            latest_date = session.scalar(
                select(PurchaseOrder.historical_end_date)
                .where(PurchaseOrder.supplier_id == supplier_id)
                .order_by(
                    PurchaseOrder.historical_end_date.desc()
                )
                .limit(1)
            )

            start_date = (
                latest_date + timedelta(days=1)
                if latest_date is not None
                else date(2026, 1, 1)
            )

            standard_order = PurchaseOrder(
                supplier_id=supplier_id,
                status="draft",
                historical_start_date=start_date,
                historical_end_date=start_date + timedelta(days=6),
                estimated_cost=Decimal("2400.00")
            )

            high_value_order = PurchaseOrder(
                supplier_id=supplier_id,
                status="draft",
                historical_start_date=start_date + timedelta(days=7),
                historical_end_date=start_date + timedelta(days=13),
                estimated_cost=Decimal("3940.00")
            )

            session.add_all([
                standard_order,
                high_value_order
            ])

            session.flush()

            self.standard_order_id = standard_order.id
            self.high_value_order_id = high_value_order.id

    def test_request_approval(self):

        result = request_purchase_order_approval(
            self.standard_order_id
        )

        self.assertEqual(
            result["status"],
            "pending_approval"
        )

        self.assertEqual(
            result["required_approvals"],
            ["manager"]
        )

    def test_standard_order_approval(self):

        request_purchase_order_approval(
            self.standard_order_id
        )

        result = record_approval_decision(
            order_id=self.standard_order_id,
            reviewer_id="manager-001",
            reviewer_role="manager",
            decision="approved"
        )

        self.assertEqual(result["status"], "approved")
        self.assertEqual(result["remaining_approvals"], [])

        history = get_purchase_order_approvals(
            self.standard_order_id
        )

        self.assertEqual(len(history["decisions"]), 1)
        self.assertEqual(history["status"], "approved")

    def test_high_value_order_approval(self):

        request_purchase_order_approval(
            self.high_value_order_id
        )

        first_result = record_approval_decision(
            order_id=self.high_value_order_id,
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
            order_id=self.high_value_order_id,
            reviewer_id="owner-001",
            reviewer_role="owner",
            decision="approved"
        )

        self.assertEqual(
            second_result["status"],
            "approved"
        )

        self.assertEqual(
            second_result["remaining_approvals"],
            []
        )

        history = get_purchase_order_approvals(
            self.high_value_order_id
        )

        self.assertEqual(len(history["decisions"]), 2)

    def test_rejection(self):

        request_purchase_order_approval(
            self.standard_order_id
        )

        result = record_approval_decision(
            order_id=self.standard_order_id,
            reviewer_id="manager-001",
            reviewer_role="manager",
            decision="rejected",
            comment="Purchasing is not required."
        )

        self.assertEqual(result["status"], "rejected")

        history = get_purchase_order_approvals(
            self.standard_order_id
        )

        self.assertEqual(
            history["decisions"][0]["comment"],
            "Purchasing is not required."
        )

    def test_duplicate_role(self):

        request_purchase_order_approval(
            self.high_value_order_id
        )

        record_approval_decision(
            self.high_value_order_id,
            "manager-001",
            "manager",
            "approved"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                self.high_value_order_id,
                "manager-002",
                "manager",
                "approved"
            )

    def test_duplicate_reviewer(self):

        request_purchase_order_approval(
            self.high_value_order_id
        )

        record_approval_decision(
            self.high_value_order_id,
            "reviewer-001",
            "manager",
            "approved"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                self.high_value_order_id,
                "reviewer-001",
                "owner",
                "approved"
            )

    def test_unauthorized_role(self):

        request_purchase_order_approval(
            self.standard_order_id
        )

        with self.assertRaises(PermissionError):

            record_approval_decision(
                self.standard_order_id,
                "agent-001",
                "agent",
                "approved"
            )

        history = get_purchase_order_approvals(
            self.standard_order_id
        )

        self.assertEqual(history["decisions"], [])
        self.assertEqual(history["status"], "pending_approval")

    def test_approval_without_request(self):

        with self.assertRaises(ValueError):

            record_approval_decision(
                self.standard_order_id,
                "manager-001",
                "manager",
                "approved"
            )

    def test_duplicate_approval_request(self):

        request_purchase_order_approval(
            self.standard_order_id
        )

        with self.assertRaises(ValueError):

            request_purchase_order_approval(
                self.standard_order_id
            )

    def test_decision_after_rejection(self):

        request_purchase_order_approval(
            self.high_value_order_id
        )

        record_approval_decision(
            self.high_value_order_id,
            "manager-001",
            "manager",
            "rejected"
        )

        with self.assertRaises(ValueError):

            record_approval_decision(
                self.high_value_order_id,
                "owner-001",
                "owner",
                "approved"
            )

    def test_database_persistence(self):

        request_purchase_order_approval(
            self.standard_order_id
        )

        record_approval_decision(
            self.standard_order_id,
            "manager-001",
            "manager",
            "approved"
        )

        with self.test_session() as session:

            order = session.get(
                PurchaseOrder,
                self.standard_order_id
            )

            approval = session.scalar(
                select(PurchaseOrderApproval)
                .where(
                    PurchaseOrderApproval.purchase_order_id
                    == self.standard_order_id
                )
            )

            self.assertEqual(order.status, "approved")
            self.assertIsNotNone(approval)
            self.assertEqual(approval.decision, "approved")
            self.assertEqual(approval.reviewer_id, "manager-001")


if __name__ == "__main__":
    unittest.main(verbosity=2)