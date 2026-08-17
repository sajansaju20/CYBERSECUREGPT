'use client';

import React from 'react';
import { X } from 'lucide-react';
import { Sidebar } from './Sidebar';
import { ModuleType } from '@/types/chat';

interface MobileSidebarProps {
  isOpen: boolean;
  onClose: () => void;
  activeModule?: ModuleType;
  onSelectModule?: (module: ModuleType) => void;
  onNewChat?: () => void;
}

export const MobileSidebar: React.FC<MobileSidebarProps> = ({
  isOpen,
  onClose,
  activeModule,
  onSelectModule,
  onNewChat,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 md:hidden animate-in fade-in duration-200">
      {/* Backdrop */}
      <div className="fixed inset-0 bg-black/80 backdrop-blur-sm" onClick={onClose} />

      {/* Drawer */}
      <div className="fixed inset-y-0 left-0 w-[280px] bg-[#08080d] border-r border-white/[0.08] shadow-2xl flex flex-col z-10 animate-in slide-in-from-left duration-300">
        <div className="absolute top-4 right-4 z-20">
          <button
            onClick={onClose}
            className="p-2 text-zinc-400 hover:text-white rounded-lg bg-white/[0.05]"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <Sidebar
          collapsed={false}
          activeModule={activeModule}
          onSelectModule={(mod) => {
            onSelectModule?.(mod);
            onClose();
          }}
          onNewChat={() => {
            onNewChat?.();
            onClose();
          }}
          className="border-none w-full"
        />
      </div>
    </div>
  );
};
