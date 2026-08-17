'use client';

import React, { useState, useEffect, useRef, useCallback } from 'react';
import { Message, ModuleType, AttachmentFile } from '@/types/chat';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { api } from '@/lib/api';
import { ChatStorage } from '@/lib/chat';
import { generateId } from '@/lib/utils';
import { MODULES } from '@/lib/constants';
import { useRouter, useSearchParams } from 'next/navigation';

interface ChatContainerProps {
  initialModule?: ModuleType;
  initialConversationId?: string;
  initialMessage?: string;
}

export const ChatContainer: React.FC<ChatContainerProps> = ({
  initialModule = 'chat',
  initialConversationId,
  initialMessage,
}) => {
  const router = useRouter();
  const searchParams = useSearchParams();

  const [activeModule, setActiveModule] = useState<ModuleType>(initialModule);
  const [conversationId, setConversationId] = useState<string>(
    initialConversationId || generateId()
  );
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [typingStatus, setTypingStatus] = useState<string>('Analyzing system...');

  const abortControllerRef = useRef<AbortController | null>(null);
  const initialMessageHandledRef = useRef<boolean>(false);
  const isSubmittingRef = useRef<boolean>(false);

  // Sync module and ID from URL search params
  useEffect(() => {
    const modParam = searchParams.get('module') as ModuleType;
    if (modParam && MODULES[modParam]) {
      setActiveModule(modParam);
    }
    const idParam = searchParams.get('id');
    if (idParam) {
      setConversationId(idParam);
      const existing = ChatStorage.getConversationById(idParam);
      if (existing) {
        setMessages(existing.messages || []);
        if (existing.module) setActiveModule(existing.module);
      }
    }
  }, [searchParams]);

  // Handle initial message passed from Homepage / PromptBox strictly once
  useEffect(() => {
    if (initialMessageHandledRef.current) return;

    const pendingMsg = initialMessage || localStorage.getItem('initialMessage');
    if (pendingMsg && pendingMsg.trim()) {
      initialMessageHandledRef.current = true;
      localStorage.removeItem('initialMessage');
      handleSendMessage(pendingMsg.trim());
    }
  }, [initialMessage]);

  // Save conversation updates to local storage
  const persistMessages = useCallback(
    (newMessages: Message[], mod: ModuleType = activeModule) => {
      ChatStorage.updateConversationMessages(conversationId, newMessages, mod);
    },
    [conversationId, activeModule]
  );

  const handleStopStreaming = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
    isSubmittingRef.current = false;
  };

  const handleSendMessage = async (text: string, attachments: AttachmentFile[] = []) => {
    const trimmed = text.trim();
    if ((!trimmed && attachments.length === 0) || isSubmittingRef.current) return;

    isSubmittingRef.current = true;

    const userMessage: Message = {
      id: generateId(),
      role: 'user',
      content: trimmed,
      timestamp: new Date().toISOString(),
      module: activeModule,
      attachments,
    };

    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    persistMessages(updatedMessages);

    setIsLoading(true);
    setTypingStatus(
      activeModule === 'blindspot'
        ? 'Investigating SIEM logs & detection gaps...'
        : activeModule === 'autopatch'
        ? 'Scanning vulnerability & synthesizing secure patch...'
        : activeModule === 'apk'
        ? 'Analyzing APK permissions & manifest components...'
        : activeModule === 'threatintel'
        ? 'Enriching IOC & correlating threat actors...'
        : activeModule === 'ctf'
        ? 'Preparing Socratic CTF hint guidance...'
        : 'Consulting CyberSecureGPT intelligence core...'
    );

    // Create placeholder assistant message for streaming
    const assistantMessageId = generateId();
    const initialAssistantMessage: Message = {
      id: assistantMessageId,
      role: 'assistant',
      content: '',
      timestamp: new Date().toISOString(),
      module: activeModule,
      isStreaming: true,
    };

    const messagesWithAssistant = [...updatedMessages, initialAssistantMessage];
    setMessages(messagesWithAssistant);

    const abortController = new AbortController();
    abortControllerRef.current = abortController;

    try {
      // 1. Vision file upload analysis
      const attachedImage = attachments.find(
        (a) => a.file && (a.type.startsWith('image/') || a.type.includes('pdf'))
      );
      if (attachedImage && attachedImage.file) {
        setTypingStatus('Analyzing uploaded visual/document...');
        const visionRes = await api.analyzeVision(trimmed, attachedImage.file);

        const finalizedMessages = messagesWithAssistant.map((m) =>
          m.id === assistantMessageId
            ? {
                ...m,
                content: visionRes.response,
                isStreaming: false,
              }
            : m
        );
        setMessages(finalizedMessages);
        persistMessages(finalizedMessages);
        setIsLoading(false);
        isSubmittingRef.current = false;
        return;
      }

      // 2. Specialized Blind Spot Analyzer
      if (activeModule === 'blindspot') {
        try {
          const blindSpotRes = await api.analyzeBlindSpot(trimmed);
          const finalizedMessages = messagesWithAssistant.map((m) =>
            m.id === assistantMessageId
              ? {
                  ...m,
                  content: blindSpotRes.analysis,
                  isBlindSpotWidget: true,
                  blindSpotData: blindSpotRes,
                  isStreaming: false,
                }
              : m
          );
          setMessages(finalizedMessages);
          persistMessages(finalizedMessages);
          setIsLoading(false);
          isSubmittingRef.current = false;
          return;
        } catch (blindErr) {
          console.warn('Specialized blindspot endpoint failed, falling back to stream', blindErr);
        }
      }

      // 3. Specialized Auto-Patcher
      if (activeModule === 'autopatch') {
        try {
          const autoPatchRes = await api.analyzeAutoPatch(trimmed);
          const finalizedMessages = messagesWithAssistant.map((m) =>
            m.id === assistantMessageId
              ? {
                  ...m,
                  content: autoPatchRes.explanation,
                  isAutoPatchWidget: true,
                  autoPatchData: autoPatchRes,
                  isStreaming: false,
                }
              : m
          );
          setMessages(finalizedMessages);
          persistMessages(finalizedMessages);
          setIsLoading(false);
          isSubmittingRef.current = false;
          return;
        } catch (patchErr) {
          console.warn('Specialized autopatch endpoint failed, falling back to stream', patchErr);
        }
      }

      // 4. Default / General Streaming Chat Request
      let accumulatedResponse = '';

      await api.streamChat(
        {
          message: trimmed,
          conversation_id: conversationId,
          temperature: 0.7,
          module: activeModule,
        },
        {
          onChunk: (delta) => {
            accumulatedResponse += delta;
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMessageId
                  ? {
                      ...m,
                      content: accumulatedResponse,
                      isStreaming: true,
                    }
                  : m
              )
            );
          },
          onDone: (finalText) => {
            const finalContent = finalText || accumulatedResponse;
            setMessages((prev) => {
              const updated = prev.map((m) =>
                m.id === assistantMessageId
                  ? {
                      ...m,
                      content: finalContent,
                      isStreaming: false,
                    }
                  : m
              );
              persistMessages(updated);
              return updated;
            });
            setIsLoading(false);
            isSubmittingRef.current = false;
          },
          onCursor: (state) => {
            if (state === 'done') {
              setIsLoading(false);
              isSubmittingRef.current = false;
            }
          },
          onError: (err) => {
            console.error('Chat error:', err);
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMessageId
                  ? {
                      ...m,
                      content: '',
                      error: true,
                      errorMessage:
                        err.message || 'CyberSecureGPT encountered an issue completing this request.',
                      isStreaming: false,
                    }
                  : m
              )
            );
            setIsLoading(false);
            isSubmittingRef.current = false;
          },
        },
        abortController.signal
      );
    } catch (err: any) {
      if (abortController.signal.aborted) {
        isSubmittingRef.current = false;
        return;
      }
      console.error('Failed to complete chat operation', err);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantMessageId
            ? {
                ...m,
                content: '',
                error: true,
                errorMessage: err.message || 'Unable to connect to CyberSecureGPT backend.',
                isStreaming: false,
              }
            : m
        )
      );
      setIsLoading(false);
      isSubmittingRef.current = false;
    }
  };

  const handleRetryMessage = (index: number) => {
    // Find preceding user message
    for (let i = index - 1; i >= 0; i--) {
      if (messages[i].role === 'user') {
        const text = messages[i].content;
        const atts = messages[i].attachments || [];
        // Remove error message and retry
        const pruned = messages.slice(0, index);
        setMessages(pruned);
        isSubmittingRef.current = false;
        handleSendMessage(text, atts);
        break;
      }
    }
  };

  return (
    <div className="flex-1 flex flex-col h-full min-w-0 bg-[#050505] relative overflow-hidden">
      {/* Background radial gradient glow */}
      <div className="absolute inset-0 ambient-glow-top pointer-events-none" />

      {/* Message List */}
      <MessageList
        messages={messages}
        isLoading={isLoading}
        activeModule={activeModule}
        onSelectPrompt={(p) => handleSendMessage(p)}
        onRetryMessage={handleRetryMessage}
        typingStatus={typingStatus}
      />

      {/* Chat Input */}
      <ChatInput
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        activeModule={activeModule}
        onStopStreaming={handleStopStreaming}
      />
    </div>
  );
};
