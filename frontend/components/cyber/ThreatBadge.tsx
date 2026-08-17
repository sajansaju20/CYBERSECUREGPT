import React from 'react';
import { cn } from '@/lib/utils';
import { AlertTriangle, ShieldCheck, ShieldAlert, Info } from 'lucide-react';

export type SeverityType = 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO' | 'SAFE' | 'UNKNOWN';

interface ThreatBadgeProps {
  severity: SeverityType | string;
  size?: 'sm' | 'md';
  showIcon?: boolean;
  className?: string;
}

export const ThreatBadge: React.FC<ThreatBadgeProps> = ({
  severity,
  size = 'sm',
  showIcon = true,
  className,
}) => {
  const norm = (severity || 'UNKNOWN').toUpperCase() as SeverityType;

  const styleConfig: Record<
    SeverityType,
    { bg: string; text: string; border: string; icon: React.ReactNode; label: string }
  > = {
    CRITICAL: {
      bg: 'bg-red-500/15',
      text: 'text-red-400',
      border: 'border-red-500/35 shadow-[0_0_12px_rgba(239,68,68,0.25)]',
      icon: <AlertTriangle className="w-3 h-3 text-red-400 shrink-0" />,
      label: 'CRITICAL',
    },
    HIGH: {
      bg: 'bg-orange-500/15',
      text: 'text-orange-400',
      border: 'border-orange-500/35 shadow-[0_0_12px_rgba(249,115,22,0.2)]',
      icon: <ShieldAlert className="w-3 h-3 text-orange-400 shrink-0" />,
      label: 'HIGH RISK',
    },
    MEDIUM: {
      bg: 'bg-amber-500/15',
      text: 'text-amber-400',
      border: 'border-amber-500/30',
      icon: <AlertTriangle className="w-3 h-3 text-amber-400 shrink-0" />,
      label: 'MEDIUM',
    },
    LOW: {
      bg: 'bg-blue-500/15',
      text: 'text-blue-400',
      border: 'border-blue-500/30',
      icon: <Info className="w-3 h-3 text-blue-400 shrink-0" />,
      label: 'LOW RISK',
    },
    SAFE: {
      bg: 'bg-emerald-500/15',
      text: 'text-emerald-400',
      border: 'border-emerald-500/30',
      icon: <ShieldCheck className="w-3 h-3 text-emerald-400 shrink-0" />,
      label: 'VERIFIED SAFE',
    },
    INFO: {
      bg: 'bg-purple-500/15',
      text: 'text-purple-400',
      border: 'border-purple-500/30',
      icon: <Info className="w-3 h-3 text-purple-400 shrink-0" />,
      label: 'INFORMATIONAL',
    },
    UNKNOWN: {
      bg: 'bg-zinc-800/60',
      text: 'text-zinc-400',
      border: 'border-zinc-700/40',
      icon: <Info className="w-3 h-3 text-zinc-400 shrink-0" />,
      label: 'EVALUATING',
    },
  };

  const current = styleConfig[norm] || styleConfig.UNKNOWN;
  const sizeClass = size === 'sm' ? 'px-2 py-0.5 text-[11px]' : 'px-3 py-1 text-xs';

  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 font-bold tracking-wider rounded-full border transition-all select-none',
        current.bg,
        current.text,
        current.border,
        sizeClass,
        className
      )}
    >
      {showIcon && current.icon}
      <span>{current.label}</span>
    </span>
  );
};
