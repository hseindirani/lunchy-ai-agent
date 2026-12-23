export type PendingActionStatus =
  | 'pending'
  | 'executing'
  | 'completed'
  | 'declined'
  | 'expired'
  | 'failed';

export interface ActionResult {
  content: string;
  is_error: boolean;
  error_type?: string;
}

export interface PendingAction {
  id: string;
  conversation_id: string;
  user_id: number;
  tool_name: string;
  arguments: Record<string, unknown>;
  status: PendingActionStatus;
  result: ActionResult | null;
  created_at: string;
  expires_at: string;
  resolved_at: string | null;
}

export interface ResolveActionRequest {
  confirmed: boolean;
}

export interface CreatedPurchaseOrder {
  order_id: number;
  supplier: string;
  status: string;
  estimated_cost: string;
  item_count: number;
}

export interface CreatePurchaseOrderDraftsResult {
  created_orders: CreatedPurchaseOrder[];
  total_estimated_cost: string;
  message: string;
}

export interface RequestPurchaseOrderApprovalResult {
  order_id: number;
  status: string;
  estimated_cost: string;
  currency: string;
  required_approvals: string[];
  message: string;
}