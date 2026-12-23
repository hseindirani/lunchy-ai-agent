import {
  ChangeDetectionStrategy,
  Component,
  OnInit,
  afterRenderEffect,
  ElementRef,
  TemplateRef,
  viewChild,
  inject,
  signal,
} from '@angular/core';

import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MarkdownComponent } from 'ngx-markdown';

import { MatMenuModule } from '@angular/material/menu';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';

import { ConversationStore } from './state/conversation.store';
import { ActionCard } from './components/action-card/action-card';

import { MAX_MESSAGE_LENGTH } from '../../core/models/conversation.models';

interface SuggestedPrompt {
  icon: string;
  title: string;
  description: string;
  prompt: string;
}

@Component({
  selector: 'app-assistant',
  imports: [
    DatePipe,
    FormsModule,
    MarkdownComponent,
    MatMenuModule,
    MatDialogModule,
    MatButtonModule,
    ActionCard,
  ],
  providers: [ConversationStore],
  templateUrl: './assistant.html',
  styleUrl: './assistant.scss',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class Assistant implements OnInit {
  readonly store = inject(ConversationStore);

  private readonly dialog = inject(MatDialog);

  private readonly messageArea =
    viewChild<ElementRef<HTMLDivElement>>('messageArea');

  private readonly deleteDialog =
    viewChild<TemplateRef<unknown>>('deleteDialog');

  readonly conversationToDelete = signal<{
    id: string;
    title: string;
  } | null>(null);

  readonly draft = signal('');
  readonly historyOpen = signal(false);
  readonly maxMessageLength = MAX_MESSAGE_LENGTH;

  readonly suggestions: SuggestedPrompt[] = [
    {
      icon: 'pi-chart-line',
      title: 'Sales performance',
      description: 'Understand your daily revenue.',
      prompt: 'How are our sales performing today?',
    },
    {
      icon: 'pi-box',
      title: 'Inventory insights',
      description: 'Identify products running low.',
      prompt: 'Which products or ingredients are running low?',
    },
    {
      icon: 'pi-chart-bar',
      title: 'Business analysis',
      description: 'Discover your best-selling products.',
      prompt: 'What are our best-selling products?',
    },
    {
      icon: 'pi-shopping-cart',
      title: 'Purchasing insights',
      description: 'Explore replenishment recommendations.',
      prompt: 'What should we consider reordering?',
    },
  ];

  constructor() {
    afterRenderEffect(() => {
      this.store.messages();
      this.store.pendingMessage();
      this.store.sending();
      this.store.loadingConversation();

      const area = this.messageArea()?.nativeElement;

      if (area) {
        area.scrollTop = area.scrollHeight;
      }
    });
  }

  ngOnInit(): void {
    this.store.loadConversations();
  }

  newConversation(): void {
    if (this.store.busy()) {
      return;
    }

    this.store.startNewConversation();
    this.draft.set('');
    this.historyOpen.set(false);
  }

  openConversation(id: string): void {
    if (this.store.busy()) {
      return;
    }

    this.store.selectConversation(id);
    this.draft.set('');
    this.historyOpen.set(false);
  }

  useSuggestion(prompt: string): void {
    if (!this.store.busy()) {
      this.draft.set(prompt);
    }
  }

  submitMessage(): void {
    const content = this.draft().trim();

    if (
      !content ||
      content.length > this.maxMessageLength ||
      this.store.busy() ||
      this.store.error() ||
      this.store.uncertainAction() !== null
    ) {
      return;
    }

    this.store.sendMessage(content, () => {
      this.draft.set('');
    });
  }

  handleComposerKeydown(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      this.submitMessage();
    }
  }

  confirmDelete(id: string, title: string): void {
    if (this.store.busy()) {
      return;
    }

    const template = this.deleteDialog();

    if (!template) {
      return;
    }

    this.conversationToDelete.set({ id, title });

    this.dialog.open(template, {
      width: '420px',
      maxWidth: '90vw',
      autoFocus: 'first-tabbable',
      restoreFocus: true,
    });
  }

  deleteSelectedConversation(): void {
    const conversation = this.conversationToDelete();

    if (!conversation || this.store.busy()) {
      return;
    }

    const isActive = this.store.selectedId() === conversation.id;

    this.store.deleteConversation(conversation.id, () => {
      if (isActive) {
        this.draft.set('');
      }
    });

    this.conversationToDelete.set(null);
  }

  toggleHistory(): void {
    this.historyOpen.update((open) => !open);
  }
}