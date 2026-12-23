export type PendingActionStatus =
  | 'pending'
  | 'executing'
  | 'completed'
  | 'declined'
  | 'expired'
  | 'failed';

export interface PendingAction {
  id: string;
  conversation_id: string;
  user_id: number;
  tool_name: string;
  arguments: Record<string, unknown>;
  status: PendingActionStatus;
  result: Record<string, unknown> | null;
  created_at: string;
  expires_at: string;
  resolved_at: string | null;
}

export interface ResolveActionRequest {
  confirmed: boolean;
}