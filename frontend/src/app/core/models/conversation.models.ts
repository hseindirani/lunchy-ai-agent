import { PendingAction } from './pending-action.models';

export type MessageRole = 'user' | 'assistant';

export interface Message {
  id: number;
  role: MessageRole;
  content: string;
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail extends Conversation {
  messages: Message[];
}

export interface SendMessageRequest {
  content: string;
}

export interface SendMessageResponse {
  conversation_id: string;
  title: string;
  user_message: Message;
  assistant_message: Message;
  pending_actions?: PendingAction[];
}

export const MAX_MESSAGE_LENGTH = 2000;