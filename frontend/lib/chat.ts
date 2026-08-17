import { Conversation, Message, ModuleType } from '@/types/chat';
import { generateId } from './utils';
import { RECENT_CONVERSATIONS_KEY, ACTIVE_CONVERSATION_ID_KEY } from './constants';

export class ChatStorage {
  /**
   * Load all saved conversations from localStorage
   */
  static getConversations(): Conversation[] {
    if (typeof window === 'undefined') return [];
    try {
      const data = localStorage.getItem(RECENT_CONVERSATIONS_KEY);
      if (!data) return this.getDefaultInitialConversations();
      return JSON.parse(data);
    } catch {
      return this.getDefaultInitialConversations();
    }
  }

  /**
   * Save conversations array to localStorage
   */
  static saveConversations(conversations: Conversation[]): void {
    if (typeof window === 'undefined') return;
    try {
      localStorage.setItem(RECENT_CONVERSATIONS_KEY, JSON.stringify(conversations));
    } catch (e) {
      console.error('Failed to save conversations to localStorage', e);
    }
  }

  /**
   * Get single conversation by ID
   */
  static getConversationById(id: string): Conversation | undefined {
    const list = this.getConversations();
    return list.find((c) => c.id === id);
  }

  /**
   * Create a new conversation session
   */
  static createConversation(module: ModuleType = 'chat', initialTitle?: string): Conversation {
    const newConv: Conversation = {
      id: generateId(),
      title: initialTitle || 'New Investigation',
      module,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      messages: [],
    };

    const list = this.getConversations();
    const updated = [newConv, ...list];
    this.saveConversations(updated);
    this.setActiveConversationId(newConv.id);
    return newConv;
  }

  /**
   * Update messages in a conversation
   */
  static updateConversationMessages(
    id: string,
    messages: Message[],
    module?: ModuleType,
    customTitle?: string
  ): void {
    const list = this.getConversations();
    const index = list.findIndex((c) => c.id === id);

    // If conversation doesn't exist, create it
    if (index === -1) {
      const newConv: Conversation = {
        id,
        title: customTitle || this.generateTitleFromMessages(messages) || 'New Investigation',
        module: module || 'chat',
        createdAt: new Date().toISOString(),
        updatedAt: new Date().toISOString(),
        messages,
      };
      this.saveConversations([newConv, ...list]);
      return;
    }

    const current = list[index];
    const generatedTitle =
      customTitle ||
      (current.title === 'New Investigation' || current.title === 'New Session'
        ? this.generateTitleFromMessages(messages)
        : current.title);

    list[index] = {
      ...current,
      title: generatedTitle || current.title,
      module: module || current.module,
      messages,
      updatedAt: new Date().toISOString(),
    };

    this.saveConversations(list);
  }

  /**
   * Delete a conversation
   */
  static deleteConversation(id: string): void {
    const list = this.getConversations();
    const updated = list.filter((c) => c.id !== id);
    this.saveConversations(updated);
  }

  /**
   * Search conversations by keyword in title or messages
   */
  static searchConversations(query: string): Conversation[] {
    if (!query.trim()) return this.getConversations();
    const q = query.toLowerCase().trim();
    const list = this.getConversations();

    return list.filter((c) => {
      const inTitle = c.title.toLowerCase().includes(q);
      const inMessages = c.messages.some((m) => m.content.toLowerCase().includes(q));
      return inTitle || inMessages;
    });
  }

  /**
   * Active conversation ID getters and setters
   */
  static getActiveConversationId(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem(ACTIVE_CONVERSATION_ID_KEY);
  }

  static setActiveConversationId(id: string): void {
    if (typeof window === 'undefined') return;
    localStorage.setItem(ACTIVE_CONVERSATION_ID_KEY, id);
  }

  private static generateTitleFromMessages(messages: Message[]): string {
    const firstUserMsg = messages.find((m) => m.role === 'user');
    if (!firstUserMsg || !firstUserMsg.content) return 'New Investigation';
    const clean = firstUserMsg.content.trim().split('\n')[0];
    return clean.length > 36 ? clean.substring(0, 36) + '...' : clean;
  }

  private static getDefaultInitialConversations(): Conversation[] {
    return [
      {
        id: 'recent-1',
        title: 'Network Sniffing & PCAP Analysis',
        module: 'chat',
        createdAt: new Date(Date.now() - 3600000 * 4).toISOString(),
        updatedAt: new Date(Date.now() - 3600000 * 4).toISOString(),
        messages: [],
      },
      {
        id: 'recent-2',
        title: 'SQL Injection Vulnerability Review',
        module: 'autopatch',
        createdAt: new Date(Date.now() - 3600000 * 24).toISOString(),
        updatedAt: new Date(Date.now() - 3600000 * 24).toISOString(),
        messages: [],
      },
      {
        id: 'recent-3',
        title: 'CTF Web Challenge JWT Bypass',
        module: 'ctf',
        createdAt: new Date(Date.now() - 3600000 * 48).toISOString(),
        updatedAt: new Date(Date.now() - 3600000 * 48).toISOString(),
        messages: [],
      },
      {
        id: 'recent-4',
        title: 'Suspicious Banking APK Investigation',
        module: 'apk',
        createdAt: new Date(Date.now() - 3600000 * 72).toISOString(),
        updatedAt: new Date(Date.now() - 3600000 * 72).toISOString(),
        messages: [],
      },
    ];
  }
}
