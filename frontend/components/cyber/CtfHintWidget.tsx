'use client';

import React from 'react';
import { CtfHintData } from '@/types/chat';
import { ThreatBadge } from './ThreatBadge';
import { Flag, Lightbulb, Wrench, ChevronRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface CtfHintWidgetProps {
  data: CtfHintData;
  className?: string;
}

export const CtfHintWidget: React.FC<CtfHintWidgetProps> = ({ data, className }) => {
  return (
    <div
      className={cn(
        'w-full rounded-2xl bg-[#0e0c08] border border-amber-500/25 shadow-[0_4px_30px_rgba(245,158,11,0.1)] overflow-hidden my-3',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-amber-950/40 via-[#18130a] to-[#0e0c08] border-b border-amber-500/20">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-amber-400">
            <Flag className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              CTF Mentor Guidance
            </h4>
            <span className="text-[11px] text-zinc-500">
              {data.category || 'General'} • Hint #{data.hint_level}
            </span>
          </div>
        </div>
        <ThreatBadge severity={data.difficulty || 'MEDIUM'} size="sm" />
      </div>

      {/* Body */}
      <div className="p-5 space-y-4 text-sm">
        {/* Socratic Hint */}
        <div>
          <h5 className="text-xs font-semibold text-amber-400 uppercase tracking-wider mb-1.5 flex items-center gap-1.5">
            <Lightbulb className="w-3.5 h-3.5" />
            Socratic Hint
          </h5>
          <p className="text-zinc-200 leading-relaxed text-sm bg-black/40 p-3.5 rounded-xl border border-white/[0.04]">
            {data.hint_text}
          </p>
        </div>

        {/* Suggested Tools / Approach */}
        {data.suggested_tool && (
          <div className="flex items-center gap-2 p-2.5 rounded-xl bg-amber-950/20 border border-amber-500/15 text-xs text-zinc-300">
            <Wrench className="w-3.5 h-3.5 text-amber-400 shrink-0" />
            <span className="text-zinc-500">Suggested Toolkit:</span>
            <span className="font-mono font-semibold text-amber-300">{data.suggested_tool}</span>
          </div>
        )}

        {/* Next Step */}
        {data.next_step && (
          <div className="flex items-start gap-2 p-2.5 rounded-xl bg-black/30 border border-white/[0.04] text-xs text-zinc-300">
            <ChevronRight className="w-3.5 h-3.5 text-amber-400 shrink-0 mt-0.5" />
            <span>{data.next_step}</span>
          </div>
        )}
      </div>
    </div>
  );
};
