'use client';

import React from 'react';
import { cn } from '@/lib/utils';
import { Tooltip } from '@/components/ui/Tooltip';
import { LucideIcon } from 'lucide-react';

interface SidebarItemProps {
  icon: LucideIcon;
  label: string;
  badge?: string | number;
  active?: boolean;
  collapsed?: boolean;
  accentColor?: string;
  onClick: () => void;
  className?: string;
}

export const SidebarItem: React.FC<SidebarItemProps> = ({
  icon: Icon,
  label,
  badge,
  active = false,
  collapsed = false,
  accentColor = '#A855F7',
  onClick,
  className,
}) => {
  const content = (
    <button
      onClick={onClick}
      className={cn(
        'group relative flex items-center transition-all duration-200 cursor-pointer select-none text-left rounded-xl overflow-hidden',
        collapsed
          ? 'w-11 h-11 justify-center mx-auto'
          : 'w-full px-3 py-2.5 gap-3 justify-start',
        active
          ? 'bg-purple-600/15 text-white border border-purple-500/30 shadow-[0_0_15px_rgba(168,85,247,0.15)]'
          : 'text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04] border border-transparent',
        className
      )}
    >
      {/* Active Left Indicator Bar */}
      {active && !collapsed && (
        <span
          className="absolute left-0 top-1/2 -translate-y-1/2 w-1 h-5 rounded-r-full"
          style={{ backgroundColor: accentColor }}
        />
      )}

      {/* Icon */}
      <Icon
        className={cn(
          'w-5 h-5 shrink-0 transition-transform duration-200 group-hover:scale-110',
          active ? 'text-purple-300' : 'text-zinc-400 group-hover:text-zinc-200'
        )}
        style={active ? { color: accentColor } : undefined}
      />

      {/* Label and Badge (when expanded) */}
      {!collapsed && (
        <div className="flex-1 flex items-center justify-between min-w-0">
          <span className="text-xs font-medium truncate group-hover:text-zinc-100">
            {label}
          </span>
          {badge !== undefined && (
            <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-white/[0.08] text-zinc-400 font-mono">
              {badge}
            </span>
          )}
        </div>
      )}
    </button>
  );

  if (collapsed) {
    return (
      <Tooltip content={label} position="right" delay={100}>
        {content}
      </Tooltip>
    );
  }

  return content;
};
