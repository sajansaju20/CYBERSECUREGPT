'use client';

import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import { api } from '@/lib/api';
import { ShieldCheck, ShieldAlert } from 'lucide-react';

interface SecurityStatusProps {
  className?: string;
  showText?: boolean;
}

export const SecurityStatus: React.FC<SecurityStatusProps> = ({ className, showText = true }) => {
  const [online, setOnline] = useState<boolean | null>(null);

  useEffect(() => {
    let isMounted = true;
    const check = async () => {
      try {
        const res = await api.checkHealth();
        if (isMounted) setOnline(res.status === 'online');
      } catch {
        if (isMounted) setOnline(false);
      }
    };
    check();
    const interval = setInterval(check, 30000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <div
      className={cn(
        'inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-[#12121c] border border-white/[0.08] text-xs select-none',
        className
      )}
    >
      <span className="relative flex h-2 w-2">
        {online && (
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
        )}
        <span
          className={cn(
            'relative inline-flex rounded-full h-2 w-2',
            online === null
              ? 'bg-zinc-500'
              : online
              ? 'bg-emerald-500 shadow-[0_0_8px_#10B981]'
              : 'bg-amber-500 shadow-[0_0_8px_#F59E0B]'
          )}
        />
      </span>
      {showText && (
        <span className="text-zinc-400 font-mono text-[11px] tracking-tight">
          {online === null ? 'Engine: Probing' : online ? 'Engine: Active' : 'Engine: Standalone'}
        </span>
      )}
    </div>
  );
};
