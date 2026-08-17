import React from 'react';
import { cn } from '@/lib/utils';

interface GlassCardProps extends React.HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  glow?: boolean;
  glowColor?: 'purple' | 'cyan' | 'emerald' | 'amber' | 'default';
  hoverEffect?: boolean;
  className?: string;
}

export const GlassCard: React.FC<GlassCardProps> = ({
  children,
  glow = false,
  glowColor = 'default',
  hoverEffect = false,
  className,
  ...props
}) => {
  const glowMap = {
    default: 'shadow-[0_0_20px_rgba(168,85,247,0.12)] border-purple-500/20',
    purple: 'shadow-[0_0_25px_rgba(168,85,247,0.18)] border-purple-500/30',
    cyan: 'shadow-[0_0_25px_rgba(6,182,212,0.18)] border-cyan-500/30',
    emerald: 'shadow-[0_0_25px_rgba(16,185,129,0.18)] border-emerald-500/30',
    amber: 'shadow-[0_0_25px_rgba(245,158,11,0.18)] border-amber-500/30',
  };

  return (
    <div
      className={cn(
        'relative rounded-2xl bg-[#0e0e14]/75 backdrop-blur-xl border border-white/[0.08] transition-all duration-300',
        glow && glowMap[glowColor],
        hoverEffect &&
          'hover:border-purple-500/30 hover:bg-[#12121c]/85 hover:shadow-[0_4px_25px_rgba(0,0,0,0.5)] hover:-translate-y-0.5',
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
};
