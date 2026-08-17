'use client';

import React from 'react';
import { Logo } from '@/components/ui/Logo';
import { ModuleType } from '@/types/chat';
import { MODULES } from '@/lib/constants';
import { ArrowUpRight, Sparkles } from 'lucide-react';

interface EmptyChatStateProps {
  module?: ModuleType;
  onSelectPrompt: (promptText: string) => void;
}

export const EmptyChatState: React.FC<EmptyChatStateProps> = ({
  module = 'chat',
  onSelectPrompt,
}) => {
  const currentModule = MODULES[module] || MODULES.chat;

  return (
    <div className="flex-1 flex flex-col items-center justify-center text-center px-4 py-8 max-w-2xl mx-auto w-full select-none animate-in fade-in duration-300">
      {/* Center AI Nexus Visual */}
      <div className="relative mb-6">
        <div
          className="absolute -inset-4 rounded-full blur-2xl opacity-25 animate-pulse"
          style={{ backgroundColor: currentModule.accentColor }}
        />
        <Logo size="xl" animated />
      </div>

      {/* Greeting */}
      <h2 className="text-2xl sm:text-3xl font-bold tracking-tight bg-gradient-to-r from-zinc-100 via-purple-200 to-zinc-300 bg-clip-text text-transparent mb-2">
        How can I help you secure today?
      </h2>

      <p className="text-sm sm:text-base text-zinc-400 max-w-lg mb-8 leading-relaxed">
        {currentModule.shortDescription}
      </p>

      {/* Starter Prompts Grid */}
      <div className="w-full grid grid-cols-1 sm:grid-cols-2 gap-3 text-left">
        {currentModule.starterPrompts.map((prompt, idx) => (
          <button
            key={idx}
            onClick={() => onSelectPrompt(prompt)}
            className="group flex flex-col justify-between p-3.5 rounded-2xl bg-[#0e0e16]/80 hover:bg-[#141422] border border-white/[0.06] hover:border-purple-500/30 transition-all duration-200 shadow-sm hover:shadow-[0_4px_20px_rgba(0,0,0,0.5)] hover:-translate-y-0.5 cursor-pointer text-left"
          >
            <div className="flex items-start justify-between gap-2 mb-2">
              <span className="text-xs font-medium text-zinc-200 group-hover:text-purple-200 line-clamp-2">
                {prompt}
              </span>
              <ArrowUpRight className="w-4 h-4 text-zinc-600 group-hover:text-purple-400 transition-colors shrink-0 mt-0.5" />
            </div>
            <div className="flex items-center gap-1.5 text-[11px] text-zinc-500 group-hover:text-purple-400/80 transition-colors">
              <Sparkles className="w-3 h-3" />
              <span>Investigate</span>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
};
