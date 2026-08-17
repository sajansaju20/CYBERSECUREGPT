'use client';

import React, { useState } from 'react';
import { BlindSpotData } from '@/types/chat';
import { ThreatBadge } from './ThreatBadge';
import { EyeOff, Terminal, Copy, Check, AlertCircle, ArrowRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface BlindSpotWidgetProps {
  data: BlindSpotData;
  className?: string;
}

export const BlindSpotWidget: React.FC<BlindSpotWidgetProps> = ({ data, className }) => {
  const [copied, setCopied] = useState(false);

  const handleCopyCommand = () => {
    if (!data.next_command) return;
    navigator.clipboard.writeText(data.next_command);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={cn(
        'w-full rounded-2xl bg-[#0c0c14] border border-fuchsia-500/25 shadow-[0_4px_30px_rgba(217,70,239,0.1)] overflow-hidden my-3',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-fuchsia-950/40 via-[#120f1c] to-[#0c0c14] border-b border-fuchsia-500/20">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-fuchsia-500/15 border border-fuchsia-500/30 flex items-center justify-center text-fuchsia-400">
            <EyeOff className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              Blind Spot Gap Analysis
            </h4>
            <span className="text-[11px] text-zinc-500">SOC Telemetry & Detection Coverage</span>
          </div>
        </div>
        <ThreatBadge severity={data.severity || 'HIGH'} size="sm" />
      </div>

      {/* Body */}
      <div className="p-5 space-y-4 text-sm">
        {/* Core Analysis */}
        <div>
          <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-1.5">
            Analysis Overview
          </h5>
          <p className="text-zinc-300 leading-relaxed text-sm bg-black/30 p-3 rounded-xl border border-white/[0.04]">
            {data.analysis}
          </p>
        </div>

        {/* Identified Gaps / Blind Spots */}
        {data.blind_spots_found && data.blind_spots_found.length > 0 && (
          <div>
            <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <AlertCircle className="w-3.5 h-3.5 text-fuchsia-400" />
              Detected Coverage Gaps
            </h5>
            <div className="grid grid-cols-1 gap-2">
              {data.blind_spots_found.map((spot, i) => (
                <div
                  key={i}
                  className="flex items-start gap-2.5 p-2.5 rounded-xl bg-fuchsia-950/20 border border-fuchsia-500/15 text-xs text-zinc-200"
                >
                  <ArrowRight className="w-3.5 h-3.5 text-fuchsia-400 shrink-0 mt-0.5" />
                  <span>{spot}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recommended Command */}
        {data.next_command && (
          <div>
            <div className="flex items-center justify-between mb-1.5">
              <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider flex items-center gap-1.5">
                <Terminal className="w-3.5 h-3.5 text-purple-400" />
                Recommended Investigation Command
              </h5>
              <button
                onClick={handleCopyCommand}
                className="inline-flex items-center gap-1 text-[11px] text-fuchsia-400 hover:text-fuchsia-300 transition-colors"
              >
                {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                <span>{copied ? 'Copied' : 'Copy'}</span>
              </button>
            </div>
            <div className="bg-[#06060a] border border-white/[0.08] rounded-xl p-3 font-mono text-xs text-purple-300 overflow-x-auto select-all">
              <code>{data.next_command}</code>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
