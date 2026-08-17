'use client';

import React from 'react';
import { useRouter } from 'next/navigation';
import { MODULES } from '@/lib/constants';
import { ModuleType } from '@/types/chat';
import {
  MessageSquare,
  EyeOff,
  Code2,
  PackageSearch,
  Radar,
  Flag,
  ArrowUpRight,
  LucideIcon,
} from 'lucide-react';

const iconMap: Record<string, LucideIcon> = {
  MessageSquare,
  EyeOff,
  Code2,
  PackageSearch,
  Radar,
  Flag,
};

export const FeatureCards: React.FC = () => {
  const router = useRouter();

  const moduleList = Object.values(MODULES);

  const handleSelectModule = (id: ModuleType) => {
    router.push(`/chat?module=${id}`);
  };

  return (
    <div className="w-full max-w-4xl mx-auto px-4 mt-12 mb-8 select-none relative z-10">
      <div className="text-center mb-6">
        <span className="text-[11px] font-bold text-zinc-400 uppercase tracking-widest">
          Specialized AI Defense Modules
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
        {moduleList.map((mod) => {
          const Icon = iconMap[mod.iconName] || MessageSquare;
          return (
            <div
              key={mod.id}
              onClick={() => handleSelectModule(mod.id)}
              className="group p-4 rounded-2xl bg-[#0b0b12]/70 hover:bg-[#121220] border border-white/[0.06] hover:border-purple-500/30 transition-all duration-300 shadow-sm hover:shadow-[0_8px_30px_rgba(0,0,0,0.5)] hover:-translate-y-1 cursor-pointer flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div
                    className="w-9 h-9 rounded-xl flex items-center justify-center border border-white/[0.08]"
                    style={{ backgroundColor: `${mod.accentColor}18` }}
                  >
                    <Icon className="w-4 h-4" style={{ color: mod.accentColor }} />
                  </div>
                  <ArrowUpRight className="w-4 h-4 text-zinc-600 group-hover:text-purple-400 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-all" />
                </div>

                <h3 className="text-sm font-semibold text-zinc-200 group-hover:text-white mb-1">
                  {mod.name}
                </h3>
                <p className="text-xs text-zinc-400 leading-relaxed line-clamp-2">
                  {mod.shortDescription}
                </p>
              </div>

              <div className="mt-4 pt-3 border-t border-white/[0.04] flex items-center justify-between text-[11px] text-zinc-400 group-hover:text-purple-400/90 font-medium">
                <span>Launch Mode</span>
                <span className="font-mono text-[10px] opacity-70">
                  {mod.id.toUpperCase()}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
