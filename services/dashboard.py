from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select, func

from database import SessionLocal
from models.sale import Sale
from models.sale_item import SaleItem

from services.sales import get_sales, get_date_range
from services.inventory import get_inventory
from services.purchase_order_operations import get_purchase_orders


CURRENCY = "DKK"


def get_dashboard_summary(start_date: str, end_date: str) -> dict:
    start, end = get_date_range(start_date, end_date)

    products = get_sales(start_date, end_date)

    total_revenue = sum(
        (product["revenue"] for product in products),
        Decimal("0.00")
    )

    total_items_sold = sum(
        product["quantity_sold"] for product in products
    )

    with SessionLocal() as session:
        total_transactions = session.scalar(
            select(func.count(Sale.id)).where(
                Sale.created_at >= start,
                Sale.created_at < end
            )
        )

    average_transaction_value = (
        (total_revenue / total_transactions).quantize(
            Decimal("0.01")
        )
        if total_transactions
        else Decimal("0.00")
    )

    best_selling_product = (
        max(products, key=lambda product: product["quantity_sold"])
        if products
        else None
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "currency": CURRENCY,
        "total_revenue": total_revenue,
        "total_transactions": total_transactions,
        "total_items_sold": total_items_sold,
        "average_transaction_value": average_transaction_value,
        "best_selling_product": best_selling_product
    }


def get_revenue_trends(start_date: str, end_date: str) -> dict:
    start, end = get_date_range(start_date, end_date)

    local_date = func.date(
        func.timezone("Europe/Copenhagen", Sale.created_at)
    )

    with SessionLocal() as session:
        statement = (
            select(
                local_date.label("sale_date"),
                func.sum(
                    SaleItem.quantity * SaleItem.unit_price
                ).label("revenue"),
                func.count(
                    func.distinct(Sale.id)
                ).label("transactions")
            )
            .select_from(Sale)
            .outerjoin(SaleItem, SaleItem.sale_id == Sale.id)
            .where(
                Sale.created_at >= start,
                Sale.created_at < end
            )
            .group_by(local_date)
            .order_by(local_date)
        )

        results = session.execute(statement).all()

    daily_results = {
        row.sale_date: {
            "revenue": row.revenue or Decimal("0.00"),
            "transactions": row.transactions
        }
        for row in results
    }

    data = []
    current_date = date.fromisoformat(start_date)
    final_date = date.fromisoformat(end_date)

    while current_date <= final_date:
        daily = daily_results.get(
            current_date,
            {
                "revenue": Decimal("0.00"),
                "transactions": 0
            }
        )

        data.append({
            "date": current_date.isoformat(),
            **daily
        })

        current_date += timedelta(days=1)

    return {
        "currency": CURRENCY,
        "start_date": start_date,
        "end_date": end_date,
        "data": data
    }


def get_product_performance(start_date: str, end_date: str) -> dict:
    products = get_sales(start_date, end_date)

    products.sort(
        key=lambda product: product["quantity_sold"],
        reverse=True
    )

    return {
        "currency": CURRENCY,
        "start_date": start_date,
        "end_date": end_date,
        "products": products
    }


def get_inventory_alerts() -> dict:
    inventory = get_inventory()

    alerts = [
        ingredient
        for ingredient in inventory
        if ingredient["is_low_stock"]
    ]

    return {
        "total_ingredients": len(inventory),
        "low_stock_count": len(alerts),
        "out_of_stock_count": sum(
            1 for ingredient in inventory
            if ingredient["quantity"] <= 0
        ),
        "alerts": alerts
    }


def get_procurement_summary() -> dict:
    orders = get_purchase_orders()

    draft = [
        order for order in orders
        if order["status"] == "draft"
    ]

    pending = [
        order for order in orders
        if order["status"] == "pending_approval"
    ]

    approved = [
        order for order in orders
        if order["status"] == "approved"
    ]

    rejected = [
        order for order in orders
        if order["status"] == "rejected"
    ]

    return {
        "currency": CURRENCY,
        "total_orders": len(orders),
        "draft_count": len(draft),
        "pending_approval_count": len(pending),
        "approved_count": len(approved),
        "rejected_count": len(rejected),
        "pending_approval_value": sum(
            (order["estimated_cost"] for order in pending),
            Decimal("0.00")
        ),
        "approved_value": sum(
            (order["estimated_cost"] for order in approved),
            Decimal("0.00")
        )
    }