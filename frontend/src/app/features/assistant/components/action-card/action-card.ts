import {
  ChangeDetectionStrategy,
  Component,
  computed,
  input,
  output,
} from '@angular/core';

import { DatePipe, CurrencyPipe } from '@angular/common';
import { toSignal } from '@angular/core/rxjs-interop';
import { timer, map } from 'rxjs';

import {
  PendingAction,
  CreatePurchaseOrderDraftsResult,
  RequestPurchaseOrderApprovalResult,
} from '../../../../core/models/pending-action.models';

@Component({
  selector: 'app-action-card',
  imports: [DatePipe, CurrencyPipe],
  templateUrl: './action-card.html',
  styleUrl: './action-card.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class ActionCard {
  readonly action = input.required<PendingAction>();
  readonly disabled = input(false);
  readonly resolving = input(false);
  readonly uncertain = input(false);

  readonly resolve = output<boolean>();
  readonly refresh = output<void>();

  private readonly now = toSignal(
    timer(0, 1000).pipe(map(() => Date.now())),
    { initialValue: Date.now() },
  );

  readonly isCreateDrafts = computed(
    () => this.action().tool_name === 'create_purchase_order_drafts',
  );

  readonly isRequestApproval = computed(
    () => this.action().tool_name === 'request_purchase_order_approval',
  );

  readonly supported = computed(
    () => this.isCreateDrafts() || this.isRequestApproval(),
  );

  readonly operationTitle = computed(() => {
    if (this.isCreateDrafts()) {
      return 'Create purchase order drafts';
    }

    if (this.isRequestApproval()) {
      return 'Request purchase order approval';
    }

    return 'Unsupported operation';
  });

  readonly description = computed(() => {
    if (this.isCreateDrafts()) {
      return 'Calculate purchasing requirements and create purchase order drafts.';
    }

    if (this.isRequestApproval()) {
      return 'Submit an existing purchase order for internal approval.';
    }

    return 'This operation cannot be confirmed through this interface.';
  });

  readonly remainingSeconds = computed(() => {
    const expiresAt = Date.parse(this.action().expires_at);

    if (!Number.isFinite(expiresAt)) {
      return 0;
    }

    return Math.max(
      0,
      Math.ceil((expiresAt - this.now()) / 1000),
    );
  });

  readonly countdown = computed(() => {
    const seconds = this.remainingSeconds();

    const minutes = Math.floor(seconds / 60);
    const remainder = seconds % 60;

    return `${minutes}:${String(remainder).padStart(2, '0')}`;
  });

  readonly locallyExpired = computed(
    () =>
      this.action().status === 'pending' &&
      this.remainingSeconds() === 0,
  );

  readonly canResolve = computed(
    () =>
      this.supported() &&
      this.action().status === 'pending' &&
      !this.locallyExpired() &&
      !this.disabled() &&
      !this.resolving() &&
      !this.uncertain(),
  );

  readonly statusLabel = computed(() => {
    if (this.resolving()) {
      return 'Processing';
    }

    if (this.uncertain()) {
      return 'Status uncertain';
    }

    switch (this.action().status) {
      case 'pending':
        return this.locallyExpired()
          ? 'Expiration reached'
          : 'Pending confirmation';

      case 'executing':
        return 'Executing';

      case 'completed':
        return this.action().result?.is_error
          ? 'Result error'
          : 'Completed';

      case 'declined':
        return 'Declined';

      case 'expired':
        return 'Expired';

      case 'failed':
        return 'Failed';
    }
  });

  readonly parsedResult = computed<Record<string, unknown> | null>(() => {
    const result = this.action().result;

    if (!result || result.is_error) {
      return null;
    }

    try {
      const parsed = JSON.parse(result.content);

      return parsed &&
        typeof parsed === 'object' &&
        !Array.isArray(parsed)
        ? parsed
        : null;
    } catch {
      return null;
    }
  });

  readonly draftsResult = computed<CreatePurchaseOrderDraftsResult | null>(
    () => {
      const result = this.parsedResult();

      if (
        !this.isCreateDrafts() ||
        !result ||
        !Array.isArray(result['created_orders']) ||
        typeof result['total_estimated_cost'] !== 'string'
      ) {
        return null;
      }

      return result as unknown as CreatePurchaseOrderDraftsResult;
    },
  );

  readonly approvalResult = computed<RequestPurchaseOrderApprovalResult | null>(
    () => {
      const result = this.parsedResult();

      if (
        !this.isRequestApproval() ||
        !result ||
        typeof result['order_id'] !== 'number' ||
        typeof result['estimated_cost'] !== 'string' ||
        !Array.isArray(result['required_approvals'])
      ) {
        return null;
      }

      return result as unknown as RequestPurchaseOrderApprovalResult;
    },
  );

  resolveAction(confirmed: boolean): void {
    if (this.canResolve()) {
      this.resolve.emit(confirmed);
    }
  }
}