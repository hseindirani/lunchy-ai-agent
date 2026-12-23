import { Injectable, inject } from '@angular/core';

import {
  HttpClient,
  HttpParams,
} from '@angular/common/http';

import { Observable } from 'rxjs';

import {
  DashboardDateRange,
  DashboardSummary,
  RevenueTrends,
  ProductPerformanceResponse,
  InventoryAlertsResponse,
  ProcurementSummary,
} from '../models/dashboard.models';

@Injectable({
  providedIn: 'root',
})
export class DashboardService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/dashboard';

  getSummary(
    range: DashboardDateRange,
  ): Observable<DashboardSummary> {
    return this.http.get<DashboardSummary>(
      `${this.baseUrl}/summary`,
      {
        params: this.createDateParams(range),
      },
    );
  }

  getRevenueTrends(
    range: DashboardDateRange,
  ): Observable<RevenueTrends> {
    return this.http.get<RevenueTrends>(
      `${this.baseUrl}/revenue-trends`,
      {
        params: this.createDateParams(range),
      },
    );
  }

  getProductPerformance(
    range: DashboardDateRange,
  ): Observable<ProductPerformanceResponse> {
    return this.http.get<ProductPerformanceResponse>(
      `${this.baseUrl}/product-performance`,
      {
        params: this.createDateParams(range),
      },
    );
  }

  getInventoryAlerts(): Observable<InventoryAlertsResponse> {
    return this.http.get<InventoryAlertsResponse>(
      `${this.baseUrl}/inventory-alerts`,
    );
  }

  getProcurementSummary(): Observable<ProcurementSummary> {
    return this.http.get<ProcurementSummary>(
      `${this.baseUrl}/procurement-summary`,
    );
  }

  private createDateParams(
    range: DashboardDateRange,
  ): HttpParams {
    return new HttpParams()
      .set('start_date', range.start_date)
      .set('end_date', range.end_date);
  }
}