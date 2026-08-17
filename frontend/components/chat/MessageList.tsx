'use client';

import React, { useRef, useEffect } from 'react';
import { Message, ModuleType } from '@/types/chat';
import { UserMessage } from './UserMessage';
import { AssistantMessage } from './AssistantMessage';
import { TypingIndicator } from './TypingIndicator';
import { EmptyChatState } from './EmptyChatState';

interface MessageListProps {
  messages: Message[];
  isLoading?: boolean;
  activeModule?: ModuleType;
  onSelectPrompt: (promptText: string) => void;
  onRetryMessage?: (messageIndex: number) => void;
  typingStatus?: string;
}

export const MessageList: React.FC<MessageListProps> = ({
  messages,
  isLoading = false,
  activeModule = 'chat',
  onSelectPrompt,
  onRetryMessage,
  typingStatus,
}) => {
  const scrollEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = (behavior: ScrollBehavior = 'smooth') => {
    scrollEndRef.current?.scrollIntoView({ behavior });
  };

  useEffect(() => {
    scrollToBottom('smooth');
  }, [messages, isLoading, typingStatus]);

  if (messages.length === 0) {
    return (
      <div className="flex-1 flex flex-col justify-center overflow-y-auto px-4">
        <EmptyChatState module={activeModule} onSelectPrompt={onSelectPrompt} />
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 md:px-8 py-6 space-y-4">
      <div className="max-w-4xl mx-auto w-full flex flex-col">
        {messages.map((message, index) => {
          if (message.role === 'user') {
            return <UserMessage key={message.id || index} message={message} />;
          }

          return (
            <AssistantMessage
              key={message.id || index}
              message={message}
              onRetry={onRetryMessage ? () => onRetryMessage(index) : undefined}
            />
          );
        })}

        {/* Typing / Analyzing Indicator */}
        {isLoading && !messages[messages.length - 1]?.isStreaming && (
          <TypingIndicator statusText={typingStatus || 'Investigating security telemetry...'} />
        )}

        {/* Scroll anchor */}
        <div ref={scrollEndRef} className="h-4 shrink-0" />
      </div>
    </div>
  );
};
