import React from 'react';
import { cn } from '@/lib/utils';

interface RiskScoreProps {
  score: number; // 0 to 100
  label?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
}

export const RiskScore: React.FC<RiskScoreProps> = ({
  score,
  label = 'Risk Score',
  size = 'md',
  className,
}) => {
  const clampedScore = Math.max(0, Math.min(100, score));

  const getColor = (val: number) => {
    if (val >= 80) return { text: 'text-red-400', stroke: '#EF4444', glow: 'rgba(239,68,68,0.35)' };
    if (val >= 55) return { text: 'text-orange-400', stroke: '#F97316', glow: 'rgba(249,115,22,0.3)' };
    if (val >= 30) return { text: 'text-amber-400', stroke: '#F59E0B', glow: 'rgba(245,158,11,0.25)' };
    return { text: 'text-emerald-400', stroke: '#10B981', glow: 'rgba(16,185,129,0.25)' };
  };

  const theme = getColor(clampedScore);

  const sizeConfig = {
    sm: { dimension: 44, strokeWidth: 4, radius: 18, text: 'text-xs' },
    md: { dimension: 64, strokeWidth: 5, radius: 26, text: 'text-base' },
    lg: { dimension: 88, strokeWidth: 6, radius: 36, text: 'text-xl' },
  };

  const current = sizeConfig[size];
  const circumference = 2 * Math.PI * current.radius;
  const strokeDashoffset = circumference - (clampedScore / 100) * circumference;

  return (
    <div className={cn('inline-flex items-center gap-3', className)}>
      <div
        className="relative flex items-center justify-center shrink-0"
        style={{ width: current.dimension, height: current.dimension }}
      >
        <svg className="w-full h-full -rotate-90" viewBox={`0 0 ${current.dimension} ${current.dimension}`}>
          {/* Background circle */}
          <circle
            cx={current.dimension / 2}
            cy={current.dimension / 2}
            r={current.radius}
            fill="none"
            stroke="rgba(255,255,255,0.08)"
            strokeWidth={current.strokeWidth}
          />
          {/* Progress circle */}
          <circle
            cx={current.dimension / 2}
            cy={current.dimension / 2}
            r={current.radius}
            fill="none"
            stroke={theme.stroke}
            strokeWidth={current.strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            style={{
              transition: 'stroke-dashoffset 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
              filter: `drop-shadow(0 0 6px ${theme.glow})`,
            }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className={cn('font-bold font-mono tracking-tighter', theme.text, current.text)}>
            {clampedScore}
          </span>
        </div>
      </div>
      {label && (
        <div className="flex flex-col">
          <span className="text-xs text-zinc-400 font-medium">{label}</span>
          <span className={cn('text-xs font-semibold uppercase tracking-wider', theme.text)}>
            {clampedScore >= 80 ? 'Critical' : clampedScore >= 55 ? 'Elevated' : clampedScore >= 30 ? 'Moderate' : 'Low Risk'}
          </span>
        </div>
      )}
    </div>
  );
};
