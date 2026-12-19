from decimal import Decimal


OWNER_APPROVAL_THRESHOLD = Decimal("3000.00")

MANAGER_ROLE = "manager"
OWNER_ROLE = "owner"

VALID_DECISIONS = frozenset({
    "approved",
    "rejected"
})


def get_required_approvals(
    estimated_cost: Decimal
) -> frozenset[str]:

    if not estimated_cost.is_finite() or estimated_cost <= 0:
        raise ValueError("Estimated cost must be positive and finite.")

    if estimated_cost > OWNER_APPROVAL_THRESHOLD:
        return frozenset({
            MANAGER_ROLE,
            OWNER_ROLE
        })

    return frozenset({MANAGER_ROLE})


def evaluate_approval(
    current_status: str,
    estimated_cost: Decimal,
    existing_approvals: set[str],
    reviewer_role: str,
    decision: str
) -> str:

    if current_status != "pending_approval":
        raise ValueError(
            "Only pending purchase orders can receive approval decisions."
        )

    if decision not in VALID_DECISIONS:
        raise ValueError("Invalid approval decision.")

    required_approvals = get_required_approvals(
        estimated_cost
    )

    if not existing_approvals.issubset(required_approvals):
        raise ValueError("Existing approvals are inconsistent with the policy.")

    if reviewer_role not in {MANAGER_ROLE, OWNER_ROLE}:
        raise PermissionError(
            "Reviewer is not authorized to make approval decisions."
        )

    if decision == "rejected":
        return "rejected"

    if reviewer_role not in required_approvals:
        raise PermissionError(
            "This reviewer role is not required for this order."
        )

    if reviewer_role in existing_approvals:
        raise ValueError(
            "This role has already approved the purchase order."
        )

    updated_approvals = existing_approvals | {reviewer_role}

    if required_approvals.issubset(updated_approvals):
        return "approved"

    return "pending_approval"