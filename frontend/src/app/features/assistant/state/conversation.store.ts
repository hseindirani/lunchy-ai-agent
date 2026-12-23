import { Injectable, DestroyRef, computed, inject, signal } from '@angular/core';

import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { finalize, forkJoin, switchMap, of } from 'rxjs';

import {
  Conversation,
  ConversationDetail,
  Message,
  MAX_MESSAGE_LENGTH,
} from '../../../core/models/conversation.models';

import { PendingAction } from '../../../core/models/pending-action.models';

import { ConversationService } from '../../../core/services/conversation.service';

@Injectable()
export class ConversationStore {
  private readonly api = inject(ConversationService);
  private readonly destroyRef = inject(DestroyRef);

  private readonly conversationList = signal<Conversation[]>([]);
  private readonly activeConversation = signal<ConversationDetail | null>(null);
  private readonly actionList = signal<PendingAction[]>([]);

  private readonly historyLoading = signal(false);
  private readonly conversationLoading = signal(false);
  private readonly messageSending = signal(false);
  private readonly conversationDeleting = signal(false);

  private readonly currentError = signal<string | null>(null);
  private readonly outgoingMessage = signal<string | null>(null);

  private readonly resolvingActionId = signal<string | null>(null);
  private readonly actionsRefreshing = signal(false);
  private readonly actionError = signal<string | null>(null);
  private readonly uncertainActionId = signal<string | null>(null);

  readonly conversations = this.conversationList.asReadonly();
  readonly selectedConversation = this.activeConversation.asReadonly();
  readonly pendingActions = this.actionList.asReadonly();

  readonly loadingHistory = this.historyLoading.asReadonly();
  readonly loadingConversation = this.conversationLoading.asReadonly();
  readonly sending = this.messageSending.asReadonly();
  readonly deleting = this.conversationDeleting.asReadonly();

  readonly error = this.currentError.asReadonly();
  readonly pendingMessage = this.outgoingMessage.asReadonly();

  readonly resolvingAction = this.resolvingActionId.asReadonly();
  readonly refreshingActions = this.actionsRefreshing.asReadonly();
  readonly actionResolutionError = this.actionError.asReadonly();
  readonly uncertainAction = this.uncertainActionId.asReadonly();

  readonly selectedId = computed(() => this.activeConversation()?.id ?? null);

  readonly messages = computed<Message[]>(
    () => this.activeConversation()?.messages ?? [],
  );

  readonly hasUnresolvedAction = computed(() =>
    this.pendingActions().some(
      (action) =>
        action.status === 'pending' ||
        action.status === 'executing',
    ),
  );

  readonly actionBusy = computed(
    () =>
      this.resolvingAction() !== null ||
      this.refreshingActions(),
  );

  readonly busy = computed(
    () =>
      this.loadingHistory() ||
      this.loadingConversation() ||
      this.sending() ||
      this.deleting() ||
      this.actionBusy(),
  );

  readonly isEmpty = computed(
    () => this.messages().length === 0 && !this.pendingMessage(),
  );

  loadConversations(): void {
    if (this.loadingHistory()) {
      return;
    }

    this.historyLoading.set(true);
    this.currentError.set(null);

    this.api
      .listConversations()
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.historyLoading.set(false)),
      )
      .subscribe({
        next: (conversations) => {
          this.conversationList.set(
            this.sortConversations(conversations),
          );
        },
        error: () => {
          this.currentError.set(
            'Unable to load conversation history.',
          );
        },
      });
  }

  startNewConversation(): void {
    if (this.busy()) {
      return;
    }

    this.activeConversation.set(null);
    this.actionList.set([]);
    this.clearActionState();
    this.outgoingMessage.set(null);
    this.currentError.set(null);
  }

  selectConversation(conversationId: string, force = false): void {
    if (this.busy() || (!force && this.selectedId() === conversationId)) {
      return;
    }

    this.conversationLoading.set(true);
    this.currentError.set(null);

    forkJoin({
      conversation: this.api.getConversation(conversationId),
      actions: this.api.listActions(conversationId),
    })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.conversationLoading.set(false)),
      )
      .subscribe({
        next: ({ conversation, actions }) => {
          this.activeConversation.set(conversation);
          this.upsertConversation(conversation);
          this.actionList.set(actions);
          this.clearActionState();
          this.outgoingMessage.set(null);
        },
        error: () => {
          this.currentError.set(
            'Unable to open this conversation.',
          );
        },
      });
  }

  sendMessage(content: string, onSuccess?: () => void): void {
    const message = content.trim();

    if (
      this.busy() ||
      this.uncertainAction() !== null ||
      !message ||
      message.length > MAX_MESSAGE_LENGTH
    ) {
      return;
    }

    this.messageSending.set(true);
    this.currentError.set(null);
    this.outgoingMessage.set(message);

    const selected = this.activeConversation();

    const conversation$ = selected
      ? of(selected)
      : this.api.createConversation();

    conversation$
      .pipe(
        switchMap((conversation) => {
          if (!selected) {
            this.activeConversation.set({
              ...conversation,
              messages: [],
            });

            this.upsertConversation(conversation);
          }

          return this.api.sendMessage(conversation.id, {
            content: message,
          });
        }),
        takeUntilDestroyed(this.destroyRef),
        finalize(() => {
          this.messageSending.set(false);
          this.outgoingMessage.set(null);
        }),
      )
      .subscribe({
        next: (response) => {
          const current = this.activeConversation();

          if (!current) {
            return;
          }

          const updated: ConversationDetail = {
            ...current,
            title: response.title,
            updated_at: response.assistant_message.created_at,
            messages: [
              ...current.messages,
              response.user_message,
              response.assistant_message,
            ],
          };

          this.activeConversation.set(updated);
          this.upsertConversation(updated);

          this.actionList.update((existing) => {
            const actions = new Map(
              existing.map((action) => [action.id, action]),
            );

            for (const action of response.pending_actions ?? []) {
              actions.set(action.id, action);
            }

            return Array.from(actions.values());
          });

          onSuccess?.();
        },
        error: () => {
          this.currentError.set(
            'The message could not be confirmed. ' +
              'Your draft has been preserved. Refresh the conversation ' +
              'and check whether the message was processed before resending.',
          );
        },
      });
  }

  deleteConversation(
    conversationId: string,
    onSuccess?: () => void,
  ): void {
    if (this.busy()) {
      return;
    }

    this.conversationDeleting.set(true);
    this.currentError.set(null);

    this.api
      .deleteConversation(conversationId)
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.conversationDeleting.set(false)),
      )
      .subscribe({
        next: () => {
          this.conversationList.update((conversations) =>
            conversations.filter(
              (conversation) => conversation.id !== conversationId,
            ),
          );

          if (this.selectedId() === conversationId) {
            this.activeConversation.set(null);
            this.actionList.set([]);
            this.clearActionState();
            this.outgoingMessage.set(null);
          }

          onSuccess?.();
        },
        error: () => {
          this.currentError.set(
            'Unable to delete the conversation.',
          );
        },
      });
  }

  resolveAction(actionId: string, confirmed: boolean): void {
    const conversationId = this.selectedId();

    const action = this.pendingActions().find(
      (item) => item.id === actionId,
    );

    if (
      !conversationId ||
      !action ||
      this.busy() ||
      this.uncertainAction() === actionId ||
      action.status !== 'pending'
    ) {
      return;
    }

    if (Date.parse(action.expires_at) <= Date.now()) {
      this.refreshActions();
      return;
    }

    this.resolvingActionId.set(actionId);
    this.actionError.set(null);

    this.api
      .resolveAction(conversationId, actionId, { confirmed })
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.resolvingActionId.set(null)),
      )
      .subscribe({
        next: (updatedAction) => {
          this.updateAction(updatedAction);
          this.uncertainActionId.set(null);
        },

        error: () => {
          this.uncertainActionId.set(actionId);

          this.actionError.set(
            'The action outcome could not be confirmed. ' +
              'Checking its current status before allowing another operation.',
          );

          this.refreshActions();
        },
      });
  }

  refreshActions(): void {
    const conversationId = this.selectedId();

    if (
      !conversationId ||
      this.refreshingActions() ||
      this.loadingConversation() ||
      this.deleting() ||
      this.sending()
    ) {
      return;
    }

    this.actionsRefreshing.set(true);

    this.api
      .listActions(conversationId)
      .pipe(
        takeUntilDestroyed(this.destroyRef),
        finalize(() => this.actionsRefreshing.set(false)),
      )
      .subscribe({
        next: (actions) => {
          this.actionList.set(actions);

          const uncertainId = this.uncertainAction();

          if (!uncertainId) {
            this.actionError.set(null);
            return;
          }

          const action = actions.find(
            (item) => item.id === uncertainId,
          );

          if (!action) {
            this.actionError.set(
              'The action could not be located. ' +
                'Review the conversation and business records.',
            );
            return;
          }

          if (action.status === 'pending') {
            this.actionError.set(
              'The action is still pending. Its previous request ' +
                'may not have finished. Check its status again before proceeding.',
            );
            return;
          }

          this.uncertainActionId.set(null);
          this.actionError.set(null);
        },

        error: () => {
          this.actionError.set(
            'Unable to retrieve the latest action status. ' +
              'Refresh the status before attempting another operation.',
          );
        },
      });
  }

  private updateAction(updatedAction: PendingAction): void {
    this.actionList.update((actions) => {
      const existing = actions.some(
        (action) => action.id === updatedAction.id,
      );

      if (!existing) {
        return [...actions, updatedAction];
      }

      return actions.map((action) =>
        action.id === updatedAction.id
          ? updatedAction
          : action,
      );
    });
  }

  private clearActionState(): void {
    this.actionError.set(null);
    this.uncertainActionId.set(null);
  }

  refreshConversation(): void {
    const id = this.selectedId();

    if (id) {
      this.selectConversation(id, true);
    } else {
      this.loadConversations();
    }
  }

  clearError(): void {
    this.currentError.set(null);
  }

  private upsertConversation(conversation: Conversation): void {
    const summary: Conversation = {
      id: conversation.id,
      title: conversation.title,
      created_at: conversation.created_at,
      updated_at: conversation.updated_at,
    };

    this.conversationList.update((conversations) =>
      this.sortConversations([
        summary,
        ...conversations.filter(
          (item) => item.id !== summary.id,
        ),
      ]),
    );
  }

  private sortConversations(
    conversations: Conversation[],
  ): Conversation[] {
    return [...conversations].sort(
      (a, b) =>
        new Date(b.updated_at).getTime() -
        new Date(a.updated_at).getTime(),
    );
  }
}