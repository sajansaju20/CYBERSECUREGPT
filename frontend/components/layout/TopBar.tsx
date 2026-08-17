'use client';

import React, { useState } from 'react';
import { Menu, Sparkles, Shield, ChevronDown, RefreshCw } from 'lucide-react';
import { ModuleType } from '@/types/chat';
import { MODULES } from '@/lib/constants';
import { SecurityStatus } from '@/components/cyber/SecurityStatus';
import { SettingsModal } from '@/components/ui/SettingsModal';

import { Logo } from '@/components/ui/Logo';

interface TopBarProps {
  activeModule?: ModuleType;
  conversationTitle?: string;
  onOpenMobileMenu?: () => void;
  onToggleDesktopSidebar?: () => void;
  onNewSession?: () => void;
}

export const TopBar: React.FC<TopBarProps> = ({
  activeModule = 'chat',
  conversationTitle,
  onOpenMobileMenu,
  onToggleDesktopSidebar,
  onNewSession,
}) => {
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const currentModule = MODULES[activeModule] || MODULES.chat;

  return (
    <>
      <header className="h-14 px-4 md:px-6 flex items-center justify-between border-b border-white/[0.06] bg-[#07070b]/80 backdrop-blur-xl z-20 shrink-0 select-none">
        {/* Left Side: Mobile Menu, Module Badge, Title */}
        <div className="flex items-center gap-3 min-w-0">
          <button
            onClick={onOpenMobileMenu}
            className="p-2 -ml-2 text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.05] rounded-lg md:hidden"
            aria-label="Open navigation drawer"
          >
            <Menu className="w-5 h-5" />
          </button>

          {/* Module Identifier Capsule */}
          <div className="flex items-center gap-2">
            <span
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold border transition-all"
              style={{
                backgroundColor: `${currentModule.accentColor}15`,
                color: currentModule.accentColor,
                borderColor: `${currentModule.accentColor}30`,
              }}
            >
              <span
                className="w-1.5 h-1.5 rounded-full animate-pulse"
                style={{ backgroundColor: currentModule.accentColor }}
              />
              {currentModule.name}
            </span>

            {conversationTitle && (
              <span className="hidden sm:inline-block text-xs text-zinc-400 truncate max-w-[260px] border-l border-white/[0.08] pl-2.5">
                {conversationTitle}
              </span>
            )}
          </div>
        </div>

        {/* Right Side: Security Engine Status + CyberSecureGPT Brand Avatar */}
        <div className="flex items-center gap-3">
          <SecurityStatus className="hidden sm:inline-flex" />

          {/* CyberSecureGPT Logo Header Avatar with Dropdown */}
          <div className="relative">
            <button
              onClick={() => setProfileOpen(!profileOpen)}
              className="flex items-center gap-1.5 p-1 rounded-full hover:bg-white/[0.05] transition-colors cursor-pointer"
              title="CyberSecureGPT Profile & Settings"
              aria-label="CyberSecureGPT Profile and Settings"
            >
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-900/60 via-[#130f24] to-[#0a0a14] border border-purple-500/40 flex items-center justify-center p-1 shadow-[0_0_12px_rgba(168,85,247,0.35)] ring-1 ring-purple-400/40 hover:ring-purple-400/70 transition-all">
                <Logo size="sm" className="gap-0" />
              </div>
              <ChevronDown className="w-3.5 h-3.5 text-zinc-400 hidden sm:block" />
            </button>

            {profileOpen && (
              <div className="absolute right-0 mt-2 w-52 py-2 bg-[#0e0e16] border border-white/[0.1] rounded-2xl shadow-2xl z-50 animate-in fade-in zoom-in-95">
                <div className="px-3.5 py-2 border-b border-white/[0.06]">
                  <p className="text-xs font-semibold text-zinc-200">Security Analyst</p>
                  <p className="text-[11px] text-zinc-500">operator@cybersecuregpt.ai</p>
                </div>
                <button
                  onClick={() => {
                    setProfileOpen(false);
                    onNewSession?.();
                  }}
                  className="w-full text-left px-3.5 py-2 text-xs text-zinc-300 hover:bg-white/[0.05] hover:text-white flex items-center gap-2"
                >
                  <RefreshCw className="w-3.5 h-3.5 text-purple-400" />
                  New Investigation Session
                </button>
                <button
                  onClick={() => {
                    setProfileOpen(false);
                    setIsSettingsOpen(true);
                  }}
                  className="w-full text-left px-3.5 py-2 text-xs text-zinc-300 hover:bg-white/[0.05] hover:text-white flex items-center gap-2"
                >
                  <Shield className="w-3.5 h-3.5 text-indigo-400" />
                  Preferences & Engine Settings
                </button>
              </div>
            )}
          </div>
        </div>
      </header>

      <SettingsModal isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
    </>
  );
};
