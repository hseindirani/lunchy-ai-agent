from sqlalchemy import select
from models.supplier import Supplier

from database import SessionLocal
from models.purchase_order import PurchaseOrder
from models.purchase_order_approval import PurchaseOrderApproval

from services.approval_policy import (
    get_required_approvals,
    evaluate_approval
)


def request_purchase_order_approval(order_id: int) -> dict:

    with SessionLocal.begin() as session:

        order = session.scalar(
            select(PurchaseOrder)
            .where(PurchaseOrder.id == order_id)
            .with_for_update()
        )

        if order is None:
            raise ValueError("Purchase order not found.")

        if order.status != "draft":
            raise ValueError(
                "Only draft purchase orders can be submitted for approval."
            )

        required_approvals = get_required_approvals(
            order.estimated_cost
        )

        order.status = "pending_approval"

        return {
            "order_id": order.id,
            "status": order.status,
            "estimated_cost": order.estimated_cost,
            "currency": "DKK",
            "required_approvals": sorted(required_approvals),
            "message": "Purchase order submitted for internal approval."
        }


def record_approval_decision(
    order_id: int,
    reviewer_id: str,
    reviewer_role: str,
    decision: str,
    comment: str | None = None
) -> dict:

    reviewer_id = reviewer_id.strip()

    if not reviewer_id or len(reviewer_id) > 100:
        raise ValueError("Invalid reviewer identity.")

    if comment is not None and len(comment) > 500:
        raise ValueError("Comment cannot exceed 500 characters.")

    with SessionLocal.begin() as session:

        order = session.scalar(
            select(PurchaseOrder)
            .where(PurchaseOrder.id == order_id)
            .with_for_update()
        )

        if order is None:
            raise ValueError("Purchase order not found.")

        previous_decisions = session.scalars(
            select(PurchaseOrderApproval)
            .where(
                PurchaseOrderApproval.purchase_order_id == order_id
            )
        ).all()

        if any(
            record.reviewer_id == reviewer_id
            for record in previous_decisions
        ):
            raise ValueError(
                "This reviewer has already made a decision."
            )

        if any(
            record.reviewer_role == reviewer_role
            for record in previous_decisions
        ):
            raise ValueError(
                "This reviewer role has already made a decision."
            )

        existing_approvals = {
            record.reviewer_role
            for record in previous_decisions
            if record.decision == "approved"
        }

        new_status = evaluate_approval(
            current_status=order.status,
            estimated_cost=order.estimated_cost,
            existing_approvals=existing_approvals,
            reviewer_role=reviewer_role,
            decision=decision
        )

        approval = PurchaseOrderApproval(
            purchase_order_id=order.id,
            reviewer_id=reviewer_id,
            reviewer_role=reviewer_role,
            decision=decision,
            comment=comment
        )

        session.add(approval)

        order.status = new_status

        session.flush()

        if decision == "approved":
            existing_approvals.add(reviewer_role)

        required_approvals = get_required_approvals(
            order.estimated_cost
        )

        remaining_approvals = (
            required_approvals - existing_approvals
            if new_status == "pending_approval"
            else set()
        )

        return {
            "order_id": order.id,
            "approval_id": approval.id,
            "reviewer_id": reviewer_id,
            "reviewer_role": reviewer_role,
            "decision": decision,
            "status": order.status,
            "received_approvals": sorted(existing_approvals),
            "remaining_approvals": sorted(remaining_approvals)
        }


def get_purchase_order_approvals(order_id: int) -> dict:

    with SessionLocal() as session:

        order = session.get(PurchaseOrder, order_id)

        if order is None:
            raise ValueError("Purchase order not found.")

        approvals = session.scalars(
            select(PurchaseOrderApproval)
            .where(
                PurchaseOrderApproval.purchase_order_id == order_id
            )
            .order_by(
                PurchaseOrderApproval.created_at,
                PurchaseOrderApproval.id
            )
        ).all()

        return {
            "order_id": order.id,
            "status": order.status,
            "estimated_cost": order.estimated_cost,
            "currency": "DKK",
            "required_approvals": sorted(
                get_required_approvals(order.estimated_cost)
            ),
            "decisions": [
                {
                    "reviewer_id": approval.reviewer_id,
                    "reviewer_role": approval.reviewer_role,
                    "decision": approval.decision,
                    "comment": approval.comment,
                    "created_at": approval.created_at
                }
                for approval in approvals
            ]
        }