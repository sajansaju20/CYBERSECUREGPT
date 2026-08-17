'use client';

import React, { useState } from 'react';
import { AutoPatchData } from '@/types/chat';
import { ThreatBadge } from './ThreatBadge';
import { Code2, Copy, Check, ShieldCheck } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

interface AutoPatchWidgetProps {
  data: AutoPatchData;
  className?: string;
}

export const AutoPatchWidget: React.FC<AutoPatchWidgetProps> = ({ data, className }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (!data.patched_code) return;
    navigator.clipboard.writeText(data.patched_code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={cn(
        'w-full rounded-2xl bg-[#0a0f12] border border-emerald-500/25 shadow-[0_4px_30px_rgba(16,185,129,0.1)] overflow-hidden my-3',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-emerald-950/40 via-[#0e1616] to-[#0a0f12] border-b border-emerald-500/20">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <Code2 className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              SOC Auto-Patcher & Code Remediation
            </h4>
            <span className="text-[11px] text-zinc-500">{data.vulnerability_name || 'Vulnerability Fix'}</span>
          </div>
        </div>
        <ThreatBadge severity={data.severity || 'HIGH'} size="sm" />
      </div>

      {/* Body */}
      <div className="p-5 space-y-4 text-sm">
        {/* Explanation */}
        <div>
          <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-1.5">
            Vulnerability & Fix Analysis
          </h5>
          <p className="text-zinc-300 leading-relaxed text-sm bg-black/30 p-3 rounded-xl border border-white/[0.04]">
            {data.explanation}
          </p>
        </div>

        {/* Patched Code Block */}
        {data.patched_code && (
          <div className="rounded-xl border border-emerald-500/20 overflow-hidden bg-[#060a0c]">
            <div className="flex items-center justify-between px-4 py-2 bg-emerald-950/30 border-b border-emerald-500/15">
              <span className="text-xs font-semibold text-emerald-400 flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5" />
                Hardened Secure Code
              </span>
              <button
                onClick={handleCopy}
                className="inline-flex items-center gap-1 text-[11px] text-zinc-400 hover:text-emerald-300 transition-colors px-2 py-0.5 rounded-md hover:bg-white/[0.05]"
              >
                {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                <span>{copied ? 'Copied' : 'Copy Code'}</span>
              </button>
            </div>
            <div className="p-1 text-xs">
              <SyntaxHighlighter
                language="python"
                style={vscDarkPlus}
                customStyle={{
                  margin: 0,
                  padding: '1rem',
                  backgroundColor: 'transparent',
                  fontSize: '0.8rem',
                }}
              >
                {data.patched_code}
              </SyntaxHighlighter>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
