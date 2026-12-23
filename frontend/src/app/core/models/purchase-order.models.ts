import { UserRole } from '../auth/auth.models';

export type PurchaseOrderStatus =
  | 'draft'
  | 'pending_approval'
  | 'approved'
  | 'rejected';

export type ApprovalDecision = 'approved' | 'rejected';

export interface PurchaseOrder {
  order_id: number;
  supplier: string;
  status: PurchaseOrderStatus;
  historical_start_date: string;
  historical_end_date: string;
  estimated_cost: string;
  expected_delivery_date: string | null;
  created_at: string;
}

export interface PurchaseOrderItem {
  ingredient: string;
  unit: string;
  required_quantity: string;
  package_quantity: string;
  package_count: number;
  package_price: string;
  order_quantity: string;
  estimated_cost: string;
}

export interface PurchaseOrderDetail extends PurchaseOrder {
  items: PurchaseOrderItem[];
}

export interface ApprovalRecord {
  reviewer_id: string;
  reviewer_role: UserRole;
  decision: ApprovalDecision;
  comment: string | null;
  created_at: string;
}

export interface ApprovalHistory {
  order_id: number;
  status: PurchaseOrderStatus;
  estimated_cost: string;
  currency: string;
  required_approvals: UserRole[];
  decisions: ApprovalRecord[];
}

export interface ApprovalDecisionRequest {
  decision: ApprovalDecision;
  comment?: string | null;
}

export interface ApprovalDecisionResponse {
  order_id: number;
  approval_id: number;
  reviewer_id: string;
  reviewer_role: UserRole;
  decision: ApprovalDecision;
  status: PurchaseOrderStatus;
  received_approvals: UserRole[];
  remaining_approvals: UserRole[];
}

export const MAX_APPROVAL_COMMENT_LENGTH = 500;

export const PURCHASE_ORDER_STATUS_LABELS:
  Record<PurchaseOrderStatus, string> = {
    draft: 'Draft',
    pending_approval: 'Awaiting approval',
    approved: 'Approved',
    rejected: 'Rejected',
  };