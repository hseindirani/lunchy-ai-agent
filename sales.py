from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import select, func

from database import SessionLocal
from models.product import Product
from models.sale import Sale
from models.sale_item import SaleItem


def get_daily_sales() -> list[dict]:
    timezone = ZoneInfo("Europe/Copenhagen")

    start_of_day = datetime.now(timezone).replace(
        hour=0, minute=0, second=0, microsecond=0
    )

    end_of_day = start_of_day + timedelta(days=1)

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
                Sale.created_at >= start_of_day,
                Sale.created_at < end_of_day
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


def get_daily_revenue() -> Decimal:
    return sum(
        (product["revenue"] for product in get_daily_sales()),
        Decimal("0.00")
    )


def get_best_selling_product() -> dict:
    products = get_daily_sales()

    if not products:
        raise ValueError("No sales recorded today.")

    return max(
        products,
        key=lambda product: product["quantity_sold"]
    )


def get_product_sales(product_name: str) -> dict:
    for product in get_daily_sales():
        if product["name"].lower() == product_name.lower():
            return product

    raise ValueError(f"No sales recorded today for: {product_name}")