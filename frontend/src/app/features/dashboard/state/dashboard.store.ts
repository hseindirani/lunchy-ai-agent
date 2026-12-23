import {
  Injectable,
  DestroyRef,
  computed,
  inject,
  signal,
} from '@angular/core';

import { HttpErrorResponse } from '@angular/common/http';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { forkJoin, finalize } from 'rxjs';

import { DashboardService } from '../../../core/services/dashboard.service';

import {
  DashboardDateRange,
  DashboardDatePreset,
  DashboardSummary,
  RevenueTrends,
  ProductPerformanceResponse,
  InventoryAlertsResponse,
  ProcurementSummary,
  ProductRanking,
  MAX_DASHBOARD_RANGE_DAYS,
} from '../../../core/models/dashboard.models';

@Injectable()
export class DashboardStore {
  private readonly api = inject(DashboardService);
  private readonly destroyRef = inject(DestroyRef);

  // Date filtering

  private readonly selectedRange = signal<DashboardDateRange>(
    this.createPresetRange('last-30-days'),
  );

  private readonly selectedPreset =
    signal<DashboardDatePreset>('last-30-days');

  private readonly ranking = signal<ProductRanking>('quantity');

  // Dashboard data

  private readonly summaryData = signal<DashboardSummary | null>(null);
  private readonly revenueData = signal<RevenueTrends | null>(null);
  private readonly productData = signal<ProductPerformanceResponse | null>(null);
  private readonly inventoryData = signal<InventoryAlertsResponse | null>(null);
  private readonly procurementData = signal<ProcurementSummary | null>(null);

  // Request state

  private readonly salesLoading = signal(false);
  private readonly operationsLoading = signal(false);

  private readonly salesErrorMessage = signal<string | null>(null);
  private readonly operationsErrorMessage = signal<string | null>(null);
  private readonly dateErrorMessage = signal<string | null>(null);

  // Public state

  readonly dateRange = this.selectedRange.asReadonly();
  readonly datePreset = this.selectedPreset.asReadonly();
  readonly productRanking = this.ranking.asReadonly();

  readonly summary = this.summaryData.asReadonly();
  readonly revenueTrends = this.revenueData.asReadonly();
  readonly productPerformance = this.productData.asReadonly();
  readonly inventory = this.inventoryData.asReadonly();
  readonly procurement = this.procurementData.asReadonly();

  readonly loadingSales = this.salesLoading.asReadonly();
  readonly loadingOperations = this.operationsLoading.asReadonly();

  readonly salesError = this.salesErrorMessage.asReadonly();
  readonly operationsError = this.operationsErrorMessage.asReadonly();
  readonly dateError = this.dateErrorMessage.asReadonly();

  readonly loading = computed(
    () => this.loadingSales() || this.loadingOperations(),
  );

  readonly hasSales = computed(
    () => (this.summary()?.total_transactions ?? 0) > 0,
  );

  readonly rankedProducts = computed(() => {
    const products = [...(this.productPerformance()?.products ?? [])];

    return products.sort((a, b) =>
      this.productRanking() === 'revenue'
        ? Number(b.revenue) - Number(a.revenue)
        : b.quantity_sold - a.quantity_sold,
    );
  });

  readonly topProducts = computed(
    () => this.rankedProducts().slice(0, 5),
  );

  // Initial loading and refresh

  initialize(): void {
    this.refreshAll();
  }

  refreshAll(): void {
    this.loadSales();
    this.loadOperations();
  }

  // Sales analytics

  loadSales(): void {
    if (this.salesLoading()) return;

    this.salesLoading.set(true);
    this.salesErrorMessage.set(null);

    const range = this.dateRange();

    forkJoin({
      summary: this.api.getSummary(range),
      revenue: this.api.getRevenueTrends(range),
      products: this.api.getProductPerformance(range),
    })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.salesLoading.set(false)),
      )
      .subscribe({
        next: ({ summary, revenue, products }) => {
          this.summaryData.set(summary);
          this.revenueData.set(revenue);
          this.productData.set(products);
        },
        error: (error: unknown) => {
          this.summaryData.set(null);
          this.revenueData.set(null);
          this.productData.set(null);

          this.salesErrorMessage.set(
            this.getErrorMessage(
              error,
              'Unable to load sales analytics. Please try again.',
            ),
          );
        },
      });
  }

  // Current business operations

  loadOperations(): void {
    if (this.operationsLoading()) return;

    this.operationsLoading.set(true);
    this.operationsErrorMessage.set(null);

    forkJoin({
      inventory: this.api.getInventoryAlerts(),
      procurement: this.api.getProcurementSummary(),
    })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.operationsLoading.set(false)),
      )
      .subscribe({
        next: ({ inventory, procurement }) => {
          this.inventoryData.set(inventory);
          this.procurementData.set(procurement);
        },
        error: (error: unknown) => {
          this.inventoryData.set(null);
          this.procurementData.set(null);

          this.operationsErrorMessage.set(
            this.getErrorMessage(
              error,
              'Unable to load operational data. Please try again.',
            ),
          );
        },
      });
  }

  // Date controls

  setPreset(preset: Exclude<DashboardDatePreset, 'custom'>): void {
    if (this.salesLoading()) return;

    this.applyRange(this.createPresetRange(preset), preset);
  }

  setCustomRange(startDate: string, endDate: string): void {
    if (this.salesLoading()) return;

    this.applyRange(
      {
        start_date: startDate,
        end_date: endDate,
      },
      'custom',
    );
  }

  setProductRanking(ranking: ProductRanking): void {
    this.ranking.set(ranking);
  }

  private applyRange(
    range: DashboardDateRange,
    preset: DashboardDatePreset,
  ): void {
    const validationError = this.validateRange(range);

    this.dateErrorMessage.set(validationError);

    if (validationError) return;

    const current = this.dateRange();

    this.selectedPreset.set(preset);

    if (
      current.start_date === range.start_date &&
      current.end_date === range.end_date
    ) {
      return;
    }

    this.selectedRange.set(range);

    this.summaryData.set(null);
    this.revenueData.set(null);
    this.productData.set(null);

    this.loadSales();
  }

  // Copenhagen calendar dates

  private createPresetRange(
    preset: Exclude<DashboardDatePreset, 'custom'>,
  ): DashboardDateRange {
    const today = this.getCopenhagenToday();

    const start = new Date(`${today}T00:00:00Z`);

    switch (preset) {
      case 'last-7-days':
        start.setUTCDate(start.getUTCDate() - 6);
        break;

      case 'last-30-days':
        start.setUTCDate(start.getUTCDate() - 29);
        break;

      case 'this-month':
        start.setUTCDate(1);
        break;

      case 'today':
        break;
    }

    return {
      start_date: start.toISOString().slice(0, 10),
      end_date: today,
    };
  }

  private getCopenhagenToday(): string {
    const parts = new Intl.DateTimeFormat('en-GB', {
      timeZone: 'Europe/Copenhagen',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    }).formatToParts(new Date());

    const year = parts.find(part => part.type === 'year')!.value;
    const month = parts.find(part => part.type === 'month')!.value;
    const day = parts.find(part => part.type === 'day')!.value;

    return `${year}-${month}-${day}`;
  }

  private validateRange(range: DashboardDateRange): string | null {
    if (!range.start_date || !range.end_date) {
      return 'Please select both start and end dates.';
    }

    if (
      !this.isValidDate(range.start_date) ||
      !this.isValidDate(range.end_date)
    ) {
      return 'Please enter valid dates.';
    }

    const start = Date.parse(`${range.start_date}T00:00:00Z`);
    const end = Date.parse(`${range.end_date}T00:00:00Z`);

    if (start > end) {
      return 'Start date cannot be after end date.';
    }

    const days = (end - start) / 86_400_000 + 1;

    if (days > MAX_DASHBOARD_RANGE_DAYS) {
      return `Date range cannot exceed ${MAX_DASHBOARD_RANGE_DAYS} days.`;
    }

    return null;
  }

  private isValidDate(value: string): boolean {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) {
      return false;
    }

    const date = new Date(`${value}T00:00:00Z`);

    return (
      !Number.isNaN(date.getTime()) &&
      date.toISOString().slice(0, 10) === value
    );
  }

  private getErrorMessage(
    error: unknown,
    fallback: string,
  ): string {
    if (error instanceof HttpErrorResponse) {
      if (error.status === 403) {
        return 'You do not have permission to access this data.';
      }

      if (
        error.status === 422 &&
        typeof error.error?.detail === 'string'
      ) {
        return error.error.detail;
      }
    }

    return fallback;
  }
}