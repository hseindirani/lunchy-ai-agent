export interface DashboardDateRange {
  start_date: string;
  end_date: string;
}

export interface ProductPerformance {
  name: string;
  quantity_sold: number;
  revenue: string;
}

export interface DashboardSummary extends DashboardDateRange {
  currency: string;
  total_revenue: string;
  total_transactions: number;
  total_items_sold: number;
  average_transaction_value: string;
  best_selling_product: ProductPerformance | null;
}

export interface DailyRevenue {
  date: string;
  revenue: string;
  transactions: number;
}

export interface RevenueTrends extends DashboardDateRange {
  currency: string;
  data: DailyRevenue[];
}

export interface ProductPerformanceResponse extends DashboardDateRange {
  currency: string;
  products: ProductPerformance[];
}

export interface InventoryAlert {
  ingredient: string;
  unit: string;
  quantity: string;
  minimum_quantity: string;
  is_low_stock: boolean;
}

export interface InventoryAlertsResponse {
  total_ingredients: number;
  low_stock_count: number;
  out_of_stock_count: number;
  alerts: InventoryAlert[];
}

export interface ProcurementSummary {
  currency: string;
  total_orders: number;
  draft_count: number;
  pending_approval_count: number;
  approved_count: number;
  rejected_count: number;
  pending_approval_value: string;
  approved_value: string;
}

export type DashboardDatePreset =
  | 'today'
  | 'last-7-days'
  | 'last-30-days'
  | 'this-month'
  | 'custom';

export type ProductRanking = 'quantity' | 'revenue';

export const MAX_DASHBOARD_RANGE_DAYS = 366;