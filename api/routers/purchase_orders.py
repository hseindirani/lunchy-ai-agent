from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from api.dependencies import (
    require_roles,
    verify_request_origin
)

from api.schemas.purchase_order import (
    PurchaseOrderResponse,
    PurchaseOrderDetailResponse,
    ApprovalHistoryResponse,
    ApprovalDecisionRequest,
    ApprovalDecisionResponse
)

from models.user import User

from services.purchase_order_operations import (
    get_purchase_orders,
    get_purchase_order
)

from services.approval import (
    get_purchase_order_approvals,
    record_approval_decision
)


router = APIRouter(
    prefix="/purchase-orders",
    dependencies=[
        Depends(require_roles("owner", "manager")),
        Depends(verify_request_origin)
    ]
)


OrderId = Annotated[int, Path(gt=0)]


@router.get(
    "",
    response_model=list[PurchaseOrderResponse]
)
def list_purchase_orders():

    return get_purchase_orders()


@router.get(
    "/{order_id}",
    response_model=PurchaseOrderDetailResponse
)
def purchase_order_details(order_id: OrderId):

    try:

        return get_purchase_order(order_id)

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.get(
    "/{order_id}/approvals",
    response_model=ApprovalHistoryResponse
)
def purchase_order_approvals(order_id: OrderId):

    try:

        return get_purchase_order_approvals(order_id)

    except ValueError as error:

        raise HTTPException(
            status_code=(
                404
                if str(error) == "Purchase order not found."
                else 409
            ),
            detail=str(error)
        ) from error


@router.post(
    "/{order_id}/approvals",
    response_model=ApprovalDecisionResponse
)
def submit_approval_decision(
    order_id: OrderId,
    request: ApprovalDecisionRequest,
    user: User = Depends(
        require_roles("owner", "manager")
    )
):

    try:

        return record_approval_decision(
            order_id=order_id,
            reviewer_id=f"user-{user.id}",
            reviewer_role=user.role,
            decision=request.decision,
            comment=request.comment
        )

    except ValueError as error:

        raise HTTPException(
            status_code=(
                404
                if str(error) == "Purchase order not found."
                else 409
            ),
            detail=str(error)
        ) from error