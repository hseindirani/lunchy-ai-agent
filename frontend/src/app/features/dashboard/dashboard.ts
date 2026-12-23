import {
  ChangeDetectionStrategy,
  Component,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';

import {
  DatePipe,
  DecimalPipe,
} from '@angular/common';

import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';

import {
  NgxEchartsDirective,
  provideEchartsCore,
} from 'ngx-echarts';

import * as echarts from 'echarts/core';

import {
  LineChart,
  BarChart,
  PieChart,
} from 'echarts/charts';

import {
  GridComponent,
  TooltipComponent,
  GraphicComponent,
} from 'echarts/components';

import { CanvasRenderer } from 'echarts/renderers';

import { DashboardStore } from './state/dashboard.store';

import {
  DashboardDatePreset,
  InventoryAlert,
  ProductRanking,
} from '../../core/models/dashboard.models';

import {
  createRevenueChart,
  createTransactionsChart,
  createProductChart,
  createProcurementChart,
} from './dashboard.charts';

echarts.use([
  LineChart,
  BarChart,
  PieChart,
  GridComponent,
  TooltipComponent,
  GraphicComponent,
  CanvasRenderer,
]);

@Component({
  selector: 'app-dashboard',
  imports: [
    DatePipe,
    DecimalPipe,
    FormsModule,
    RouterLink,
    NgxEchartsDirective,
  ],
  providers: [
    DashboardStore,
    provideEchartsCore({ echarts }),
  ],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Dashboard implements OnInit {
  readonly store = inject(DashboardStore);

  readonly customRangeOpen = signal(false);

  readonly customStart = signal('');
  readonly customEnd = signal('');

  readonly presets: {
    value: Exclude<DashboardDatePreset, 'custom'>;
    label: string;
  }[] = [
    { value: 'today', label: 'Today' },
    { value: 'last-7-days', label: 'Last 7 days' },
    { value: 'last-30-days', label: 'Last 30 days' },
    { value: 'this-month', label: 'This month' },
  ];

  readonly revenueChart = computed(() =>
    createRevenueChart(
      this.store.revenueTrends()?.data ?? [],
    ),
  );

  readonly transactionsChart = computed(() =>
    createTransactionsChart(
      this.store.revenueTrends()?.data ?? [],
    ),
  );

  readonly productChart = computed(() =>
    createProductChart(
      this.store.topProducts(),
      this.store.productRanking(),
    ),
  );

  readonly procurementChart = computed(() => {
    const data = this.store.procurement();

    return data ? createProcurementChart(data) : {};
  });

  readonly kpis = computed(() => {
    const summary = this.store.summary();

    if (!summary) return [];

    return [
      {
        label: 'Total revenue',
        value: this.formatMoney(summary.total_revenue),
        icon: 'pi-wallet',
        description: 'Revenue in selected period',
        tone: 'caramel',
      },
      {
        label: 'Transactions',
        value: this.formatNumber(summary.total_transactions),
        icon: 'pi-receipt',
        description: 'Recorded sales transactions',
        tone: 'olive',
      },
      {
        label: 'Items sold',
        value: this.formatNumber(summary.total_items_sold),
        icon: 'pi-shopping-bag',
        description: 'Total product units sold',
        tone: 'caramel',
      },
      {
        label: 'Average transaction',
        value: this.formatMoney(
          summary.average_transaction_value,
        ),
        icon: 'pi-chart-bar',
        description: 'Average revenue per transaction',
        tone: 'olive',
      },
    ];
  });

  readonly procurementStatuses = computed(() => {
    const data = this.store.procurement();

    if (!data) return [];

    return [
      {
        label: 'Drafts',
        count: data.draft_count,
        color: '#d4ae85',
      },
      {
        label: 'Awaiting approval',
        count: data.pending_approval_count,
        color: '#c49a50',
      },
      {
        label: 'Approved',
        count: data.approved_count,
        color: '#438064',
      },
      {
        label: 'Rejected',
        count: data.rejected_count,
        color: '#b94a48',
      },
    ];
  });

  ngOnInit(): void {
    this.store.initialize();
  }

  selectPreset(
    preset: Exclude<DashboardDatePreset, 'custom'>,
  ): void {
    this.customRangeOpen.set(false);
    this.store.setPreset(preset);
  }

  toggleCustomRange(): void {
    if (this.store.loadingSales()) return;

    if (!this.customRangeOpen()) {
      const range = this.store.dateRange();

      this.customStart.set(range.start_date);
      this.customEnd.set(range.end_date);
    }

    this.customRangeOpen.update(value => !value);
  }

  applyCustomRange(): void {
    this.store.setCustomRange(
      this.customStart(),
      this.customEnd(),
    );

    if (!this.store.dateError()) {
      this.customRangeOpen.set(false);
    }
  }

  setRanking(ranking: ProductRanking): void {
    this.store.setProductRanking(ranking);
  }

  stockPercentage(alert: InventoryAlert): number {
    const quantity = Number(alert.quantity);
    const minimum = Number(alert.minimum_quantity);

    if (minimum <= 0) {
      return quantity > 0 ? 100 : 0;
    }

    return Math.max(
      0,
      Math.min(100, (quantity / minimum) * 100),
    );
  }

  isOutOfStock(alert: InventoryAlert): boolean {
    return Number(alert.quantity) <= 0;
  }

  formatMoney(value: string | number): string {
    return `${new Intl.NumberFormat('en-DK', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(Number(value))} DKK`;
  }

  formatNumber(value: string | number): string {
    return new Intl.NumberFormat('en-DK', {
      maximumFractionDigits: 3,
    }).format(Number(value));
  }
}