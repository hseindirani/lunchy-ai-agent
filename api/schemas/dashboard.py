from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class ProductPerformance(BaseModel):
    name: str
    quantity_sold: int
    revenue: Decimal


class DashboardSummaryResponse(BaseModel):
    start_date: date
    end_date: date
    currency: str
    total_revenue: Decimal
    total_transactions: int
    total_items_sold: int
    average_transaction_value: Decimal
    best_selling_product: ProductPerformance | None


class DailyRevenue(BaseModel):
    date: date
    revenue: Decimal
    transactions: int


class RevenueTrendsResponse(BaseModel):
    currency: str
    start_date: date
    end_date: date
    data: list[DailyRevenue]


class ProductPerformanceResponse(BaseModel):
    currency: str
    start_date: date
    end_date: date
    products: list[ProductPerformance]


class InventoryAlert(BaseModel):
    ingredient: str
    unit: str
    quantity: Decimal
    minimum_quantity: Decimal
    is_low_stock: bool


class InventoryAlertsResponse(BaseModel):
    total_ingredients: int
    low_stock_count: int
    out_of_stock_count: int
    alerts: list[InventoryAlert]


class ProcurementSummaryResponse(BaseModel):
    currency: str
    total_orders: int
    draft_count: int
    pending_approval_count: int
    approved_count: int
    rejected_count: int
    pending_approval_value: Decimal
    approved_value: Decimal