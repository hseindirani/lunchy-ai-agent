from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from api.dependencies import require_roles

from api.schemas.dashboard import (
    DashboardSummaryResponse,
    RevenueTrendsResponse,
    ProductPerformanceResponse,
    InventoryAlertsResponse,
    ProcurementSummaryResponse
)

from services.dashboard import (
    get_dashboard_summary,
    get_revenue_trends,
    get_product_performance,
    get_inventory_alerts,
    get_procurement_summary
)


router = APIRouter(
    prefix="/dashboard",
    dependencies=[Depends(require_roles("owner", "manager"))]
)


def validate_date_range(
    start_date: Annotated[date, Query()],
    end_date: Annotated[date, Query()]
) -> tuple[str, str]:

    if start_date > end_date:
        raise HTTPException(
            status_code=422,
            detail="Start date cannot be after end date."
        )

    if (end_date - start_date).days + 1 > 366:
        raise HTTPException(
            status_code=422,
            detail="Date range cannot exceed 366 days."
        )

    if end_date == date.max:
        raise HTTPException(
            status_code=422,
            detail="End date is outside the supported range."
        )

    return start_date.isoformat(), end_date.isoformat()


DateRange = Annotated[
    tuple[str, str],
    Depends(validate_date_range)
]


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse
)
def dashboard_summary(period: DateRange):
    return get_dashboard_summary(*period)


@router.get(
    "/revenue-trends",
    response_model=RevenueTrendsResponse
)
def revenue_trends(period: DateRange):
    return get_revenue_trends(*period)


@router.get(
    "/product-performance",
    response_model=ProductPerformanceResponse
)
def product_performance(period: DateRange):
    return get_product_performance(*period)


@router.get(
    "/inventory-alerts",
    response_model=InventoryAlertsResponse
)
def inventory_alerts():
    return get_inventory_alerts()


@router.get(
    "/procurement-summary",
    response_model=ProcurementSummaryResponse
)
def procurement_summary():
    return get_procurement_summary()