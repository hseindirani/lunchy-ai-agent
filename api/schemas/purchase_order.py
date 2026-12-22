from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


OrderStatus = Literal[
    "draft",
    "pending_approval",
    "approved",
    "rejected"
]

ReviewerRole = Literal["manager", "owner"]

ApprovalDecision = Literal["approved", "rejected"]


class PurchaseOrderResponse(BaseModel):

    order_id: int
    supplier: str
    status: OrderStatus
    historical_start_date: date
    historical_end_date: date
    estimated_cost: Decimal
    expected_delivery_date: date | None
    created_at: datetime


class PurchaseOrderItemResponse(BaseModel):

    ingredient: str
    unit: str
    required_quantity: Decimal
    package_quantity: Decimal
    package_count: int
    package_price: Decimal
    order_quantity: Decimal
    estimated_cost: Decimal


class PurchaseOrderDetailResponse(PurchaseOrderResponse):

    items: list[PurchaseOrderItemResponse]


class ApprovalRecordResponse(BaseModel):

    reviewer_id: str
    reviewer_role: ReviewerRole
    decision: ApprovalDecision
    comment: str | None
    created_at: datetime


class ApprovalHistoryResponse(BaseModel):

    order_id: int
    status: OrderStatus
    estimated_cost: Decimal
    currency: str
    required_approvals: list[ReviewerRole]
    decisions: list[ApprovalRecordResponse]


class ApprovalDecisionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    decision: ApprovalDecision
    comment: str | None = Field(
        default=None,
        max_length=500
    )


class ApprovalDecisionResponse(BaseModel):

    order_id: int
    approval_id: int
    reviewer_id: str
    reviewer_role: ReviewerRole
    decision: ApprovalDecision
    status: OrderStatus
    received_approvals: list[ReviewerRole]
    remaining_approvals: list[ReviewerRole]