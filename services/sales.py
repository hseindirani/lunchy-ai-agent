from datetime import datetime, date, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import select, func

from database import SessionLocal
from models.product import Product
from models.sale import Sale
from models.sale_item import SaleItem


def get_date_range(start_date: str, end_date: str):
    timezone = ZoneInfo("Europe/Copenhagen")

    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("Start date cannot be after end date.")

    start_datetime = datetime.combine(
        start, time.min, tzinfo=timezone
    )

    end_datetime = datetime.combine(
        end + timedelta(days=1), time.min, tzinfo=timezone
    )

    return start_datetime, end_datetime


def get_sales(start_date: str, end_date: str) -> list[dict]:
    start, end = get_date_range(start_date, end_date)

    with SessionLocal() as session:
        statement = (
            select(
                Product.name,
                func.sum(SaleItem.quantity).label("quantity_sold"),
                func.sum(
                    SaleItem.quantity * SaleItem.unit_price
                ).label("revenue")
            )
            .select_from(SaleItem)
            .join(Product, SaleItem.product_id == Product.id)
            .join(Sale, SaleItem.sale_id == Sale.id)
            .where(
                Sale.created_at >= start,
                Sale.created_at < end
            )
            .group_by(Product.id, Product.name)
            .order_by(Product.name)
        )

        results = session.execute(statement).all()

        return [
            {
                "name": row.name,
                "quantity_sold": row.quantity_sold,
                "revenue": row.revenue
            }
            for row in results
        ]


def get_revenue(start_date: str, end_date: str) -> Decimal:
    return sum(
        (
            product["revenue"]
            for product in get_sales(start_date, end_date)
        ),
        Decimal("0.00")
    )


def get_best_selling_product(
    start_date: str, end_date: str
) -> dict:
    products = get_sales(start_date, end_date)

    if not products:
        raise ValueError("No sales recorded for this period.")

    return max(
        products,
        key=lambda product: product["quantity_sold"]
    )


def get_product_sales(
    product_name: str, start_date: str, end_date: str
) -> dict:
    for product in get_sales(start_date, end_date):
        if product["name"].lower() == product_name.lower():
            return product

    raise ValueError(
        f"No sales recorded for {product_name} in this period."
    )