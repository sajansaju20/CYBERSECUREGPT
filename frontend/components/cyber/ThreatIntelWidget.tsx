'use client';

import React from 'react';
import { ThreatIntelData } from '@/types/chat';
import { ThreatBadge } from './ThreatBadge';
import { Radar, Globe, Hash, ShieldAlert, ExternalLink, Bookmark } from 'lucide-react';
import { cn } from '@/lib/utils';

interface ThreatIntelWidgetProps {
  data: ThreatIntelData;
  className?: string;
}

export const ThreatIntelWidget: React.FC<ThreatIntelWidgetProps> = ({ data, className }) => {
  const getIocIcon = (type: string) => {
    switch (type) {
      case 'IP':
        return <Globe className="w-4 h-4 text-blue-400" />;
      case 'HASH':
        return <Hash className="w-4 h-4 text-purple-400" />;
      case 'CVE':
        return <ShieldAlert className="w-4 h-4 text-orange-400" />;
      default:
        return <Radar className="w-4 h-4 text-cyan-400" />;
    }
  };

  return (
    <div
      className={cn(
        'w-full rounded-2xl bg-[#090d14] border border-blue-500/25 shadow-[0_4px_30px_rgba(59,130,246,0.1)] overflow-hidden my-3',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-blue-950/40 via-[#0e1420] to-[#090d14] border-b border-blue-500/20">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-blue-500/15 border border-blue-500/30 flex items-center justify-center">
            {getIocIcon(data.ioc_type)}
          </div>
          <div>
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              Threat Intelligence Enrichment
            </h4>
            <span className="text-[11px] text-zinc-500">
              Type: {data.ioc_type} • Source: {data.source || 'Global Feeds'}
            </span>
          </div>
        </div>
        <ThreatBadge severity={data.threat_level || 'HIGH'} size="sm" />
      </div>

      {/* Body */}
      <div className="p-5 space-y-4 text-sm">
        {/* IOC Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3 p-3.5 rounded-xl bg-black/40 border border-white/[0.04]">
          <div className="flex items-center gap-2 font-mono text-sm text-blue-300">
            <span className="text-xs text-zinc-500 uppercase tracking-wider font-sans">Indicator:</span>
            <span className="bg-blue-950/40 px-2 py-0.5 rounded border border-blue-500/20">{data.ioc}</span>
          </div>
          <div className="flex items-center gap-2 text-xs">
            <span className="text-zinc-500">Confidence:</span>
            <span className="font-semibold text-zinc-200 font-mono">{data.confidence_score}%</span>
          </div>
        </div>

        {/* MITRE ATT&CK Attribution */}
        {data.mitre_technique && (
          <div className="flex items-center gap-2 p-2.5 rounded-xl bg-indigo-950/20 border border-indigo-500/20 text-xs">
            <Bookmark className="w-4 h-4 text-indigo-400 shrink-0" />
            <span className="text-zinc-400 font-medium">MITRE ATT&CK:</span>
            <span className="font-semibold text-indigo-300">
              {data.mitre_id ? `${data.mitre_id} - ` : ''}
              {data.mitre_technique}
            </span>
          </div>
        )}

        {/* Summary Description */}
        <div>
          <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-1.5">
            Threat Profile & Intelligence Summary
          </h5>
          <p className="text-zinc-300 leading-relaxed text-sm bg-black/30 p-3 rounded-xl border border-white/[0.04]">
            {data.summary}
          </p>
        </div>

        {/* Tags */}
        {data.tags && data.tags.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {data.tags.map((tag, i) => (
              <span
                key={i}
                className="px-2 py-0.5 text-[11px] font-medium rounded-full bg-blue-950/40 text-blue-300 border border-blue-500/20"
              >
                #{tag}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
