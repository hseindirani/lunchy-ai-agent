import {
  Component,
  ChangeDetectionStrategy,
  computed,
  inject,
  signal,
} from '@angular/core';

import {
  CurrencyPipe,
  DatePipe,
  DecimalPipe,
  TitleCasePipe,
} from '@angular/common';

import { FormsModule } from '@angular/forms';

import {
  MAT_DIALOG_DATA,
  MatDialogRef,
  MatDialogModule,
} from '@angular/material/dialog';

import {
  ApprovalDecision,
  MAX_APPROVAL_COMMENT_LENGTH,
  PURCHASE_ORDER_STATUS_LABELS,
} from '../../../../core/models/purchase-order.models';

import { AuthService } from '../../../../core/auth/auth.service';
import { PurchaseOrderStore } from '../../state/purchase-order.store';

@Component({
  selector: 'app-order-details',
  imports: [
    CurrencyPipe,
    DatePipe,
    DecimalPipe,
    TitleCasePipe,
    FormsModule,
    MatDialogModule,
  ],
  templateUrl: './order-details.html',
  styleUrl: './order-details.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class OrderDetails {
  readonly store = inject<PurchaseOrderStore>(MAT_DIALOG_DATA);
  readonly auth = inject(AuthService);

  private readonly dialogRef = inject(MatDialogRef<OrderDetails>);

  readonly statusLabels = PURCHASE_ORDER_STATUS_LABELS;
  readonly maxCommentLength = MAX_APPROVAL_COMMENT_LENGTH;

  readonly decision = signal<ApprovalDecision | null>(null);
  readonly comment = signal('');

  readonly approvalProgress = computed(() => {
    const history = this.store.approvalHistory();

    if (!history) {
      return [];
    }

    return history.required_approvals.map((role) => ({
      role,
      approved: history.decisions.some(
        (record) =>
          record.reviewer_role === role &&
          record.decision === 'approved',
      ),
    }));
  });

  readonly completedApprovals = computed(
    () => this.approvalProgress().filter((item) => item.approved).length,
  );

  readonly canConfirmDecision = computed(() => {
    const decision = this.decision();

    if (this.comment().trim().length > this.maxCommentLength) {
      return false;
    }

    if (decision === 'approved') {
      return this.store.canApprove();
    }

    if (decision === 'rejected') {
      return this.store.canReject();
    }

    return false;
  });

  prepareDecision(decision: ApprovalDecision): void {
    if (
      (decision === 'approved' && !this.store.canApprove()) ||
      (decision === 'rejected' && !this.store.canReject())
    ) {
      return;
    }

    this.comment.set('');
    this.decision.set(decision);
  }

  cancelDecision(): void {
    this.decision.set(null);
    this.comment.set('');
  }

  confirmDecision(): void {
    const decision = this.decision();

    if (!decision || !this.canConfirmDecision()) {
      return;
    }

    this.store.submitDecision(decision, this.comment());

    this.decision.set(null);
    this.comment.set('');
  }

  close(): void {
    if (this.store.busy() || this.store.outcomeUncertain()) {
      return;
    }

    this.dialogRef.close();
  }
}