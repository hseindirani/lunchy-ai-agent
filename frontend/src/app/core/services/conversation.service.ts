import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import {
  Conversation,
  ConversationDetail,
  SendMessageRequest,
  SendMessageResponse,
} from '../models/conversation.models';

import {
  PendingAction,
  ResolveActionRequest,
} from '../models/pending-action.models';

@Injectable({
  providedIn: 'root',
})
export class ConversationService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/conversations';

  listConversations(): Observable<Conversation[]> {
    return this.http.get<Conversation[]>(this.baseUrl);
  }

  createConversation(): Observable<Conversation> {
    return this.http.post<Conversation>(
      this.baseUrl,
      null,
    );
  }

  getConversation(
    conversationId: string,
  ): Observable<ConversationDetail> {
    return this.http.get<ConversationDetail>(
      `${this.baseUrl}/${conversationId}`,
    );
  }

  deleteConversation(
    conversationId: string,
  ): Observable<void> {
    return this.http.delete<void>(
      `${this.baseUrl}/${conversationId}`,
    );
  }

  sendMessage(
    conversationId: string,
    request: SendMessageRequest,
  ): Observable<SendMessageResponse> {
    return this.http.post<SendMessageResponse>(
      `${this.baseUrl}/${conversationId}/messages`,
      request,
    );
  }

  listActions(
    conversationId: string,
  ): Observable<PendingAction[]> {
    return this.http.get<PendingAction[]>(
      `${this.baseUrl}/${conversationId}/actions`,
    );
  }

  resolveAction(
    conversationId: string,
    actionId: string,
    request: ResolveActionRequest,
  ): Observable<PendingAction> {
    return this.http.post<PendingAction>(
      `${this.baseUrl}/${conversationId}/actions/${actionId}/resolve`,
      request,
    );
  }
}