'use client';

import React from 'react';
import { ApkAnalysisData } from '@/types/chat';
import { ThreatBadge } from './ThreatBadge';
import { RiskScore } from './RiskScore';
import { PackageSearch, AlertTriangle, ShieldCheck, ShieldAlert, FileCode } from 'lucide-react';
import { cn } from '@/lib/utils';

interface ApkAnalysisWidgetProps {
  data: ApkAnalysisData;
  className?: string;
}

export const ApkAnalysisWidget: React.FC<ApkAnalysisWidgetProps> = ({ data, className }) => {
  return (
    <div
      className={cn(
        'w-full rounded-2xl bg-[#090f14] border border-cyan-500/25 shadow-[0_4px_30px_rgba(6,182,212,0.1)] overflow-hidden my-3',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between px-5 py-3.5 bg-gradient-to-r from-cyan-950/40 via-[#0e171c] to-[#090f14] border-b border-cyan-500/20">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-cyan-500/15 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
            <PackageSearch className="w-4 h-4" />
          </div>
          <div>
            <h4 className="text-sm font-semibold text-zinc-100 flex items-center gap-2">
              APK Static Analysis Report
            </h4>
            <span className="text-[11px] text-zinc-500">
              {data.application_name} {data.package_name ? `(${data.package_name})` : ''}
            </span>
          </div>
        </div>
        <ThreatBadge
          severity={data.verdict === 'MALICIOUS' ? 'CRITICAL' : data.verdict === 'SUSPICIOUS' ? 'HIGH' : 'SAFE'}
          size="sm"
        />
      </div>

      {/* Body */}
      <div className="p-5 space-y-4 text-sm">
        {/* Top Summary: Risk Score + Verdict */}
        <div className="flex flex-wrap items-center justify-between gap-4 p-4 rounded-xl bg-black/40 border border-white/[0.04]">
          <RiskScore score={data.risk_score} label="App Risk Index" size="md" />
          <div className="flex flex-col items-end">
            <span className="text-xs text-zinc-400">Security Verdict</span>
            <span
              className={cn(
                'text-sm font-bold tracking-wide mt-0.5',
                data.verdict === 'MALICIOUS'
                  ? 'text-red-400'
                  : data.verdict === 'SUSPICIOUS'
                  ? 'text-amber-400'
                  : 'text-emerald-400'
              )}
            >
              {data.verdict}
            </span>
          </div>
        </div>

        {/* AI Analysis Summary */}
        <div>
          <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-1.5">
            Static Triage & Behavior Summary
          </h5>
          <p className="text-zinc-300 leading-relaxed text-sm bg-black/30 p-3 rounded-xl border border-white/[0.04]">
            {data.ai_analysis}
          </p>
        </div>

        {/* Suspicious Components */}
        {data.suspicious_components && data.suspicious_components.length > 0 && (
          <div>
            <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
              Flagged Components & Receivers
            </h5>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
              {data.suspicious_components.map((comp, i) => (
                <div
                  key={i}
                  className="flex items-center gap-2 p-2 rounded-lg bg-amber-950/20 border border-amber-500/20 text-xs text-zinc-300 font-mono truncate"
                >
                  <FileCode className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                  <span className="truncate">{comp}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Permissions */}
        {data.permissions && data.permissions.length > 0 && (
          <div>
            <h5 className="text-xs font-semibold text-zinc-400 uppercase tracking-wider mb-2">
              Manifest Permissions ({data.permissions.length})
            </h5>
            <div className="flex flex-wrap gap-1.5">
              {data.permissions.map((perm, i) => {
                const isDangerous =
                  perm.includes('RECEIVE_BOOT') ||
                  perm.includes('SYSTEM_ALERT_WINDOW') ||
                  perm.includes('READ_SMS') ||
                  perm.includes('ACCESSIBILITY');
                return (
                  <span
                    key={i}
                    className={cn(
                      'px-2 py-0.5 rounded-md text-[11px] font-mono border',
                      isDangerous
                        ? 'bg-red-950/30 text-red-300 border-red-500/30'
                        : 'bg-zinc-900 text-zinc-400 border-zinc-800'
                    )}
                  >
                    {perm.replace('android.permission.', '')}
                  </span>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
