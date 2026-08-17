'use client';

import React from 'react';
import { Logo } from '@/components/ui/Logo';
import { cn } from '@/lib/utils';

interface TypingIndicatorProps {
  statusText?: string;
  className?: string;
}

export const TypingIndicator: React.FC<TypingIndicatorProps> = ({
  statusText = 'Analyzing security telemetry...',
  className,
}) => {
  return (
    <div className={cn('flex items-center gap-3.5 my-4 animate-in fade-in duration-300', className)}>
      <div className="w-8 h-8 shrink-0">
        <Logo size="sm" animated />
      </div>

      <div className="flex items-center gap-3 px-4 py-2.5 rounded-2xl bg-[#0f0f18]/80 border border-purple-500/20 backdrop-blur-md shadow-[0_0_15px_rgba(168,85,247,0.1)]">
        {/* Pulsing Dots */}
        <div className="flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-purple-400 animate-bounce [animation-delay:-0.3s]" />
          <span className="w-2 h-2 rounded-full bg-violet-400 animate-bounce [animation-delay:-0.15s]" />
          <span className="w-2 h-2 rounded-full bg-cyan-400 animate-bounce" />
        </div>

        <span className="text-xs font-medium text-purple-300 tracking-wide">
          {statusText}
        </span>
      </div>
    </div>
  );
};
