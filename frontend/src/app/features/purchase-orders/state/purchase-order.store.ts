import {
  Injectable,
  DestroyRef,
  computed,
  inject,
  signal,
} from '@angular/core';

import { HttpErrorResponse } from '@angular/common/http';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { finalize, forkJoin } from 'rxjs';

import { AuthService } from '../../../core/auth/auth.service';
import { PurchaseOrderService } from '../../../core/services/purchase-order.service';

import {
  PurchaseOrder,
  PurchaseOrderDetail,
  PurchaseOrderStatus,
  ApprovalHistory,
  ApprovalDecision,
  MAX_APPROVAL_COMMENT_LENGTH,
} from '../../../core/models/purchase-order.models';

export type OrderStatusFilter = PurchaseOrderStatus | 'all';

export type OrderSort =
  | 'newest'
  | 'oldest'
  | 'cost-high'
  | 'cost-low'
  | 'supplier';

@Injectable()
export class PurchaseOrderStore {
  private readonly api = inject(PurchaseOrderService);
  private readonly auth = inject(AuthService);
  private readonly destroyRef = inject(DestroyRef);

  // Data state

  private readonly orderList = signal<PurchaseOrder[]>([]);
  private readonly activeOrder = signal<PurchaseOrderDetail | null>(null);
  private readonly activeHistory = signal<ApprovalHistory | null>(null);
  private readonly activeOrderId = signal<number | null>(null);

  // Request state

  private readonly listLoading = signal(false);
  private readonly detailLoading = signal(false);
  private readonly decisionSubmitting = signal(false);
  private readonly uncertainDecision = signal(false);

  // Feedback state

  private readonly listError = signal<string | null>(null);
  private readonly detailError = signal<string | null>(null);
  private readonly decisionError = signal<string | null>(null);
  private readonly decisionSuccess = signal<string | null>(null);

  // Public read-only state

  readonly orders = this.orderList.asReadonly();
  readonly selectedOrder = this.activeOrder.asReadonly();
  readonly approvalHistory = this.activeHistory.asReadonly();
  readonly selectedOrderId = this.activeOrderId.asReadonly();

  readonly loadingOrders = this.listLoading.asReadonly();
  readonly loadingDetails = this.detailLoading.asReadonly();
  readonly submitting = this.decisionSubmitting.asReadonly();
  readonly outcomeUncertain = this.uncertainDecision.asReadonly();

  readonly ordersError = this.listError.asReadonly();
  readonly detailsError = this.detailError.asReadonly();
  readonly submissionError = this.decisionError.asReadonly();
  readonly successMessage = this.decisionSuccess.asReadonly();

  // Filters

  readonly search = signal('');
  readonly statusFilter = signal<OrderStatusFilter>('all');
  readonly sort = signal<OrderSort>('newest');

  readonly busy = computed(
    () =>
      this.loadingOrders() ||
      this.loadingDetails() ||
      this.submitting(),
  );

  readonly filteredOrders = computed(() => {
    const query = this.search().trim().toLowerCase();
    const status = this.statusFilter();

    const orders = this.orders().filter((order) => {
      const matchesSearch =
        !query ||
        order.supplier.toLowerCase().includes(query) ||
        String(order.order_id).includes(query);

      const matchesStatus =
        status === 'all' || order.status === status;

      return matchesSearch && matchesStatus;
    });

    switch (this.sort()) {
      case 'oldest':
        return orders.sort(
          (a, b) =>
            Date.parse(a.created_at) - Date.parse(b.created_at) ||
            a.order_id - b.order_id,
        );

      case 'cost-high':
        return orders.sort(
          (a, b) =>
            Number(b.estimated_cost) - Number(a.estimated_cost),
        );

      case 'cost-low':
        return orders.sort(
          (a, b) =>
            Number(a.estimated_cost) - Number(b.estimated_cost),
        );

      case 'supplier':
        return orders.sort(
          (a, b) => a.supplier.localeCompare(b.supplier),
        );

      default:
        return orders.sort(
          (a, b) =>
            Date.parse(b.created_at) - Date.parse(a.created_at) ||
            b.order_id - a.order_id,
        );
    }
  });

  // Order summaries

  readonly pendingOrders = computed(() =>
    this.orders().filter(
      (order) => order.status === 'pending_approval',
    ),
  );

  readonly statusCounts = computed(() => {
    const orders = this.orders();

    return {
      total: orders.length,
      draft: orders.filter((o) => o.status === 'draft').length,
      pending: orders.filter(
        (o) => o.status === 'pending_approval',
      ).length,
      approved: orders.filter((o) => o.status === 'approved').length,
      rejected: orders.filter((o) => o.status === 'rejected').length,
    };
  });

  readonly pendingEstimatedCost = computed(() =>
    this.pendingOrders().reduce(
      (total, order) => total + Number(order.estimated_cost),
      0,
    ),
  );

  // Approval eligibility

  readonly remainingApprovals = computed(() => {
    const history = this.approvalHistory();

    if (!history || history.status !== 'pending_approval') {
      return [];
    }

    const approvedRoles = history.decisions
      .filter((record) => record.decision === 'approved')
      .map((record) => record.reviewer_role);

    return history.required_approvals.filter(
      (role) => !approvedRoles.includes(role),
    );
  });

  readonly hasAlreadyDecided = computed(() => {
    const user = this.auth.user();
    const history = this.approvalHistory();

    if (!user || !history) {
      return false;
    }

    return history.decisions.some(
      (record) =>
        record.reviewer_id === `user-${user.id}` ||
        record.reviewer_role === user.role,
    );
  });

  readonly canReject = computed(() => {
    const user = this.auth.user();
    const history = this.approvalHistory();

    return (
      !!user &&
      (user.role === 'manager' || user.role === 'owner') &&
      history?.status === 'pending_approval' &&
      this.selectedOrder()?.status === 'pending_approval' &&
      !this.hasAlreadyDecided() &&
      !this.busy() &&
      !this.outcomeUncertain() &&
      !this.detailsError()
    );
  });

  readonly canApprove = computed(() => {
    const user = this.auth.user();

    return (
      !!user &&
      this.canReject() &&
      this.remainingApprovals().includes(user.role)
    );
  });

  // Load purchase orders

  loadOrders(): void {
    if (this.busy()) {
      return;
    }

    this.listLoading.set(true);
    this.listError.set(null);

    this.api
      .listOrders()
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.listLoading.set(false)),
      )
      .subscribe({
        next: (orders) => this.orderList.set(orders),
        error: (error: HttpErrorResponse) => {
          this.listError.set(
            this.getErrorMessage(
              error,
              'Unable to load purchase orders.',
            ),
          );
        },
      });
  }

  // Load order details and approval history

  selectOrder(orderId: number): void {
    if (
      this.busy() ||
      this.outcomeUncertain() ||
      !Number.isInteger(orderId) ||
      orderId <= 0
    ) {
      return;
    }

    this.activeOrderId.set(orderId);

    this.activeOrder.set(null);
    this.activeHistory.set(null);
    this.decisionError.set(null);
    this.decisionSuccess.set(null);

    this.fetchOrderDetails(orderId);
  }

  refreshSelectedOrder(): void {
    const orderId = this.selectedOrderId();

    if (!orderId || this.busy()) {
      return;
    }

    this.fetchOrderDetails(orderId);
  }

  closeOrder(): void {
    if (this.busy() || this.outcomeUncertain()) {
      return;
    }

    this.activeOrderId.set(null);

    this.activeOrder.set(null);
    this.activeHistory.set(null);
    this.detailError.set(null);
    this.decisionError.set(null);
    this.decisionSuccess.set(null);
  }

  // Submit human approval decision

  submitDecision(
    decision: ApprovalDecision,
    comment = '',
  ): void {
    const orderId = this.selectedOrder()?.order_id;
    const normalizedComment = comment.trim();

    if (!orderId || this.busy() || this.outcomeUncertain()) {
      return;
    }

    if (decision !== 'approved' && decision !== 'rejected') {
      return;
    }

    if (decision === 'approved' && !this.canApprove()) {
      return;
    }

    if (decision === 'rejected' && !this.canReject()) {
      return;
    }

    if (normalizedComment.length > MAX_APPROVAL_COMMENT_LENGTH) {
      this.decisionError.set(
        'Comments cannot exceed 500 characters.',
      );
      return;
    }

    this.decisionSubmitting.set(true);
    this.decisionError.set(null);
    this.decisionSuccess.set(null);

    this.api
      .submitDecision(orderId, {
        decision,
        comment: normalizedComment || null,
      })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.decisionSubmitting.set(false)),
      )
      .subscribe({
        next: (response) => {
          this.uncertainDecision.set(true);

          if (response.status === 'approved') {
            this.decisionSuccess.set(
              'Purchase order approved successfully.',
            );
          } else if (response.status === 'rejected') {
            this.decisionSuccess.set(
              'Purchase order rejected successfully.',
            );
          } else {
            this.decisionSuccess.set(
              'Your approval has been recorded. Additional approval is required.',
            );
          }

          this.fetchOrderDetails(orderId);
        },

        error: (error: HttpErrorResponse) => {
          this.decisionError.set(
            this.getErrorMessage(
              error,
              'The decision could not be confirmed. Review the latest approval history before submitting again.',
            ),
          );

          this.uncertainDecision.set(true);
          this.fetchOrderDetails(orderId);
        },
      });
  }

  resetFilters(): void {
    this.search.set('');
    this.statusFilter.set('all');
    this.sort.set('newest');
  }

  // Internal helpers

  private fetchOrderDetails(orderId: number): void {
    this.detailLoading.set(true);
    this.detailError.set(null);

    forkJoin({
      order: this.api.getOrder(orderId),
      history: this.api.getApprovalHistory(orderId),
    })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.detailLoading.set(false)),
      )
      .subscribe({
        next: ({ order, history }) => {
          this.activeOrder.set(order);
          this.activeHistory.set(history);
          this.updateOrderInList(order);

          if (order.status !== history.status) {
            this.detailError.set(
              'The order status changed during loading. Refresh the order to continue.',
            );
            return;
          }

          this.uncertainDecision.set(false);
        },

        error: (error: HttpErrorResponse) => {
          this.detailError.set(
            this.getErrorMessage(
              error,
              'Unable to retrieve the latest order details and approval history.',
            ),
          );
        },
      });
  }

  private updateOrderInList(order: PurchaseOrderDetail): void {
    const { items, ...summary } = order;

    this.orderList.update((orders) =>
      orders.some((item) => item.order_id === order.order_id)
        ? orders.map((item) =>
            item.order_id === order.order_id ? summary : item,
          )
        : [summary, ...orders],
    );
  }

  private getErrorMessage(
    error: HttpErrorResponse,
    fallback: string,
  ): string {
    if (error.status === 422) {
      return 'Invalid request. Please review the submitted information.';
    }

    if (
      error.status >= 400 &&
      error.status < 500 &&
      typeof error.error?.detail === 'string'
    ) {
      return error.error.detail;
    }

    return fallback;
  }
}