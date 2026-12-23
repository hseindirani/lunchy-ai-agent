import {
  Component,
  ChangeDetectionStrategy,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';

import { CurrencyPipe, DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatDialog } from '@angular/material/dialog';

import {
  PurchaseOrderStatus,
  PURCHASE_ORDER_STATUS_LABELS,
} from '../../core/models/purchase-order.models';

import {
  PurchaseOrderStore,
  OrderStatusFilter,
  OrderSort,
} from './state/purchase-order.store';

import { OrderDetails } from './components/order-details/order-details';

@Component({
  selector: 'app-purchase-orders',
  imports: [
    CurrencyPipe,
    DatePipe,
    FormsModule,
    MatPaginatorModule,
  ],
  providers: [PurchaseOrderStore],
  templateUrl: './purchase-orders.html',
  styleUrl: './purchase-orders.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PurchaseOrders implements OnInit {
  readonly store = inject(PurchaseOrderStore);

  private readonly dialog = inject(MatDialog);

  readonly statusLabels = PURCHASE_ORDER_STATUS_LABELS;

  readonly pageIndex = signal(0);
  readonly pageSize = signal(10);

  readonly statusOptions: {
    value: OrderStatusFilter;
    label: string;
  }[] = [
    { value: 'all', label: 'All statuses' },
    { value: 'draft', label: 'Draft' },
    { value: 'pending_approval', label: 'Awaiting approval' },
    { value: 'approved', label: 'Approved' },
    { value: 'rejected', label: 'Rejected' },
  ];

  readonly sortOptions: {
    value: OrderSort;
    label: string;
  }[] = [
    { value: 'newest', label: 'Newest first' },
    { value: 'oldest', label: 'Oldest first' },
    { value: 'cost-high', label: 'Highest cost' },
    { value: 'cost-low', label: 'Lowest cost' },
    { value: 'supplier', label: 'Supplier A–Z' },
  ];

  readonly currentPage = computed(() => {
    const lastPage = Math.max(
      0,
      Math.ceil(
        this.store.filteredOrders().length / this.pageSize(),
      ) - 1,
    );

    return Math.min(this.pageIndex(), lastPage);
  });

  readonly visibleOrders = computed(() => {
    const start = this.currentPage() * this.pageSize();

    return this.store
      .filteredOrders()
      .slice(start, start + this.pageSize());
  });

  ngOnInit(): void {
    this.store.loadOrders();
  }

  updateSearch(value: string): void {
    this.store.search.set(value);
    this.pageIndex.set(0);
  }

  updateStatus(value: OrderStatusFilter): void {
    this.store.statusFilter.set(value);
    this.pageIndex.set(0);
  }

  updateSort(value: OrderSort): void {
    this.store.sort.set(value);
    this.pageIndex.set(0);
  }

  changePage(event: PageEvent): void {
    this.pageIndex.set(event.pageIndex);
    this.pageSize.set(event.pageSize);
  }

  resetFilters(): void {
    this.store.resetFilters();
    this.pageIndex.set(0);
  }

  openOrder(orderId: number): void {
    if (this.store.busy() || this.store.outcomeUncertain()) {
      return;
    }

    this.store.selectOrder(orderId);

    const dialogRef = this.dialog.open(OrderDetails, {
      data: this.store,
      width: '680px',
      maxWidth: '100vw',
      height: '100dvh',
      maxHeight: '100dvh',
      position: {
        top: '0',
        right: '0',
      },
      panelClass: 'order-details-dialog',
      disableClose: true,
      autoFocus: 'dialog',
      restoreFocus: true,
    });

    dialogRef.afterClosed().subscribe(() => {
      this.store.closeOrder();
    });
  }

  statusLabel(status: PurchaseOrderStatus): string {
    return this.statusLabels[status];
  }
}