'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { QUICK_ACTIONS } from '@/lib/constants';
import { Radar, ShieldAlert, EyeOff, Flag, PackageSearch, LucideIcon } from 'lucide-react';
import { ModuleType } from '@/types/chat';

const iconMap: Record<string, LucideIcon> = {
  Radar,
  ShieldAlert,
  EyeOff,
  Flag,
  PackageSearch,
};

export const QuickActions: React.FC = () => {
  const router = useRouter();

  const handleAction = (module: ModuleType, prompt: string) => {
    localStorage.setItem('initialMessage', prompt);
    router.push(`/chat?module=${module}`);
  };

  return (
    <div className="w-full max-w-3xl mx-auto px-4 mt-6 select-none relative z-20">
      <div className="flex flex-wrap items-center justify-center gap-2">
        {QUICK_ACTIONS.map((act) => {
          const Icon = iconMap[act.icon] || Radar;
          return (
            <button
              key={act.id}
              onClick={() => handleAction(act.module, act.prompt)}
              className="inline-flex items-center gap-2 px-3.5 py-2 rounded-full bg-[#0f0f18]/80 hover:bg-[#161628] text-xs font-medium text-zinc-300 hover:text-white border border-white/[0.06] hover:border-purple-500/30 transition-all duration-200 shadow-sm hover:shadow-[0_0_15px_rgba(168,85,247,0.15)] hover:-translate-y-0.5 cursor-pointer"
            >
              <Icon className="w-3.5 h-3.5 text-purple-400 shrink-0" />
              <span>{act.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
