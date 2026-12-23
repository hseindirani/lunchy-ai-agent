import {
  Component,
  ChangeDetectionStrategy,
  DestroyRef,
  OnInit,
  computed,
  inject,
  signal,
} from '@angular/core';

import {
  CurrencyPipe,
  DatePipe,
  TitleCasePipe,
} from '@angular/common';

import { MatDialog } from '@angular/material/dialog';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';

import {
  catchError,
  finalize,
  from,
  map,
  mergeMap,
  of,
  switchMap,
  toArray,
} from 'rxjs';

import { AuthService } from '../../core/auth/auth.service';
import { PurchaseOrderService } from '../../core/services/purchase-order.service';

import {
  ApprovalHistory,
  PurchaseOrder,
} from '../../core/models/purchase-order.models';

import { PurchaseOrderStore } from '../purchase-orders/state/purchase-order.store';
import { OrderDetails } from '../purchase-orders/components/order-details/order-details';

type ApprovalFilter = 'all' | 'requires-me' | 'other';

interface ApprovalQueueItem {
  order: PurchaseOrder;
  history: ApprovalHistory | null;
}

@Component({
  selector: 'app-approvals',
  imports: [
    CurrencyPipe,
    DatePipe,
    TitleCasePipe,
  ],
  providers: [PurchaseOrderStore],
  templateUrl: './approvals.html',
  styleUrl: './approvals.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Approvals implements OnInit {
  readonly store = inject(PurchaseOrderStore);
  readonly auth = inject(AuthService);

  private readonly api = inject(PurchaseOrderService);
  private readonly dialog = inject(MatDialog);
  private readonly destroyRef = inject(DestroyRef);

  readonly queue = signal<ApprovalQueueItem[]>([]);
  readonly loading = signal(false);
  readonly error = signal<string | null>(null);
  readonly filter = signal<ApprovalFilter>('all');

  readonly busy = computed(
    () => this.loading() || this.store.busy(),
  );

  readonly pendingCount = computed(
    () => this.queue().length,
  );

  readonly requiresMyApproval = computed(() =>
    this.queue().filter((item) => this.canApprove(item)),
  );

  readonly pendingCost = computed(() =>
    this.queue().reduce(
      (total, item) =>
        total + Number(item.order.estimated_cost),
      0,
    ),
  );

  readonly unavailableCount = computed(() =>
    this.queue().filter(
      (item) => !item.history ||
        item.history.status !== item.order.status,
    ).length,
  );

  readonly filteredQueue = computed(() => {
    switch (this.filter()) {
      case 'requires-me':
        return this.requiresMyApproval();

      case 'other':
        return this.queue().filter(
          (item) =>
            this.hasCurrentHistory(item) &&
            !this.canApprove(item),
        );

      default:
        return this.queue();
    }
  });

  ngOnInit(): void {
    this.loadQueue();
  }

  loadQueue(): void {
    if (this.busy()) {
      return;
    }

    this.loading.set(true);
    this.error.set(null);

    this.api
      .listOrders()
      .pipe(
        switchMap((orders) => {
          const pendingOrders = orders.filter(
            (order) => order.status === 'pending_approval',
          );

          return from(pendingOrders).pipe(
            mergeMap(
              (order) =>
                this.api.getApprovalHistory(order.order_id).pipe(
                  map(
                    (history): ApprovalQueueItem => ({
                      order,
                      history,
                    }),
                  ),
                  catchError(() =>
                    of<ApprovalQueueItem>({
                      order,
                      history: null,
                    }),
                  ),
                ),
              5,
            ),
            toArray(),
          );
        }),

        takeUntilDestroyed(this.destroyRef),

        finalize(() => this.loading.set(false)),
      )
      .subscribe({
        next: (items) => {
          this.queue.set(
            items.sort(
              (a, b) =>
                Date.parse(b.order.created_at) -
                  Date.parse(a.order.created_at) ||
                b.order.order_id - a.order.order_id,
            ),
          );
        },

        error: () => {
          this.error.set(
            'Unable to retrieve the approval queue. Please try again.',
          );
        },
      });
  }

  hasCurrentHistory(item: ApprovalQueueItem): boolean {
    return (
      item.history !== null &&
      item.history.status === item.order.status
    );
  }

  hasAlreadyDecided(item: ApprovalQueueItem): boolean {
    const user = this.auth.user();

    if (!user || !item.history) {
      return false;
    }

    return item.history.decisions.some(
      (record) =>
        record.reviewer_id === `user-${user.id}` ||
        record.reviewer_role === user.role,
    );
  }

  canApprove(item: ApprovalQueueItem): boolean {
    const user = this.auth.user();

    return (
      !!user &&
      this.hasCurrentHistory(item) &&
      item.history?.status === 'pending_approval' &&
      item.history.required_approvals.includes(user.role) &&
      !this.hasAlreadyDecided(item)
    );
  }

  roleApproved(
    item: ApprovalQueueItem,
    role: 'owner' | 'manager',
  ): boolean {
    return (
      item.history?.decisions.some(
        (record) =>
          record.reviewer_role === role &&
          record.decision === 'approved',
      ) ?? false
    );
  }

  completedApprovals(item: ApprovalQueueItem): number {
    return (
      item.history?.required_approvals.filter(
        (role) => this.roleApproved(item, role),
      ).length ?? 0
    );
  }

  openOrder(orderId: number): void {
    if (this.busy() || this.store.outcomeUncertain()) {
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

    dialogRef
      .afterClosed()
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe(() => {
        this.store.closeOrder();
        this.loadQueue();
      });
  }
}