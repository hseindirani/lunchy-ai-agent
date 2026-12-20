from pprint import pprint

from sqlalchemy.exc import SQLAlchemyError

from services.purchase_order_operations import (
    get_purchase_orders,
    get_purchase_order
)

from services.approval import (
    record_approval_decision,
    get_purchase_order_approvals
)


REVIEWERS = {
    "1": {
        "id": "manager-001",
        "role": "manager"
    },
    "2": {
        "id": "owner-001",
        "role": "owner"
    }
}


def select_reviewer() -> dict:

    print("\nSelect a simulated reviewer:")
    print("1. Store manager")
    print("2. Business owner")

    choice = input("Select reviewer: ").strip()

    if choice not in REVIEWERS:
        raise ValueError("Invalid reviewer selection.")

    return REVIEWERS[choice]


def display_pending_orders() -> list:

    orders = get_purchase_orders()

    pending_orders = [
        order for order in orders
        if order["status"] == "pending_approval"
    ]

    print("\nPending purchase orders:")

    if not pending_orders:
        print("No purchase orders awaiting approval.")
        return []

    for order in pending_orders:

        print(
            f'Order #{order["order_id"]} | '
            f'{order["supplier"]} | '
            f'{order["estimated_cost"]:.2f} DKK'
        )

    return pending_orders


def review_order(reviewer: dict):

    pending_orders = display_pending_orders()

    if not pending_orders:
        return

    order_id = int(
        input("\nEnter purchase order ID: ").strip()
    )

    pending_ids = {
        order["order_id"]
        for order in pending_orders
    }

    if order_id not in pending_ids:
        raise ValueError("Select a pending purchase order.")

    order = get_purchase_order(order_id)
    approval_history = get_purchase_order_approvals(order_id)

    print("\nPurchase order details:")
    pprint(order, sort_dicts=False)

    print("\nApproval history:")
    pprint(approval_history, sort_dicts=False)

    print("\nAvailable decisions:")
    print("1. Approve")
    print("2. Reject")
    print("3. Cancel")

    choice = input("Select decision: ").strip()

    if choice == "3":
        print("Review cancelled.")
        return

    decisions = {
        "1": "approved",
        "2": "rejected"
    }

    if choice not in decisions:
        raise ValueError("Invalid decision.")

    decision = decisions[choice]

    comment = input(
        "Optional comment: "
    ).strip() or None

    print("\nConfirm your decision:")
    print(f"Order: #{order_id}")
    print(f'Supplier: {order["supplier"]}')
    print(f'Estimated cost: {order["estimated_cost"]:.2f} DKK')
    print(f'Reviewer: {reviewer["id"]}')
    print(f'Role: {reviewer["role"]}')
    print(f"Decision: {decision}")
    print(f"Comment: {comment or 'None'}")

    confirmation = input(
        "\nConfirm decision? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Decision cancelled.")
        return

    result = record_approval_decision(
        order_id=order_id,
        reviewer_id=reviewer["id"],
        reviewer_role=reviewer["role"],
        decision=decision,
        comment=comment
    )

    print("\nDecision successfully recorded:")
    pprint(result, sort_dicts=False)


def main():

    print("Lunchy Purchase Order Review")
    print("Development mode — simulated reviewer identities.")

    try:

        reviewer = select_reviewer()

        print(
            f'\nSelected reviewer: {reviewer["id"]} '
            f'({reviewer["role"]})'
        )

        while True:

            print("\n1. Review pending purchase order")
            print("2. Exit")

            choice = input("Select option: ").strip()

            if choice == "2":
                print("Goodbye.")
                break

            if choice != "1":
                print("Invalid option.")
                continue

            try:

                review_order(reviewer)

            except (ValueError, PermissionError) as error:

                print(f"\nError: {error}")

            except SQLAlchemyError:

                print("\nA database error occurred.")

    except ValueError as error:

        print(f"\nError: {error}")

    except (KeyboardInterrupt, EOFError):

        print("\nReview session ended.")


if __name__ == "__main__":
    main()