'use client';

import React, { useState, useEffect } from 'react';
import {
  MessageSquare,
  EyeOff,
  Code2,
  PackageSearch,
  Radar,
  Flag,
  Plus,
  Search,
  Settings,
  PanelLeftClose,
  PanelLeftOpen,
  Trash2,
  Shield,
  ChevronRight,
} from 'lucide-react';
import { Logo } from '@/components/ui/Logo';
import { SidebarItem } from './SidebarItem';
import { Tooltip } from '@/components/ui/Tooltip';
import { SearchModal } from '@/components/ui/SearchModal';
import { SettingsModal } from '@/components/ui/SettingsModal';
import { ModuleType, Conversation } from '@/types/chat';
import { MODULES } from '@/lib/constants';
import { ChatStorage } from '@/lib/chat';
import { cn, formatDate } from '@/lib/utils';
import { useRouter, useSearchParams } from 'next/navigation';

interface SidebarProps {
  collapsed?: boolean;
  onToggleCollapse?: () => void;
  activeModule?: ModuleType;
  onSelectModule?: (module: ModuleType) => void;
  onNewChat?: () => void;
  className?: string;
}

export const Sidebar: React.FC<SidebarProps> = ({
  collapsed = false,
  onToggleCollapse,
  activeModule = 'chat',
  onSelectModule,
  onNewChat,
  className,
}) => {
  const router = useRouter();
  const searchParams = useSearchParams();
  const activeId = searchParams.get('id');

  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [recentConversations, setRecentConversations] = useState<Conversation[]>([]);

  useEffect(() => {
    setRecentConversations(ChatStorage.getConversations());
  }, []);

  const handleModuleClick = (mod: ModuleType) => {
    if (onSelectModule) {
      onSelectModule(mod);
    } else {
      router.push(`/chat?module=${mod}`);
    }
  };

  const handleNewChatClick = () => {
    if (onNewChat) {
      onNewChat();
    } else {
      router.push(`/chat?module=${activeModule}&new=true`);
    }
  };

  const handleSelectConversation = (conv: Conversation) => {
    ChatStorage.setActiveConversationId(conv.id);
    router.push(`/chat?module=${conv.module}&id=${conv.id}`);
  };

  const handleDeleteConversation = (e: React.MouseEvent, id: string) => {
    e.stopPropagation();
    ChatStorage.deleteConversation(id);
    setRecentConversations(ChatStorage.getConversations());
  };

  const moduleItems: { id: ModuleType; label: string; icon: any; color: string }[] = [
    { id: 'chat', label: 'Chat Operations', icon: MessageSquare, color: MODULES.chat.accentColor },
    { id: 'blindspot', label: 'Blind Spot Analyzer', icon: EyeOff, color: MODULES.blindspot.accentColor },
    { id: 'autopatch', label: 'SOC Auto-Patcher', icon: Code2, color: MODULES.autopatch.accentColor },
    { id: 'apk', label: 'APK Investigation', icon: PackageSearch, color: MODULES.apk.accentColor },
    { id: 'threatintel', label: 'Threat Intelligence', icon: Radar, color: MODULES.threatintel.accentColor },
    { id: 'ctf', label: 'CTF Challenges', icon: Flag, color: MODULES.ctf.accentColor },
  ];

  return (
    <>
      <aside
        className={cn(
          'h-screen flex flex-col bg-[#08080d] border-r border-white/[0.07] transition-all duration-300 ease-in-out select-none relative z-30 shrink-0',
          collapsed ? 'w-[72px]' : 'w-[280px]',
          className
        )}
      >
        {/* Top Branding & Toggle */}
        <div className="flex items-center justify-between px-4 h-16 border-b border-white/[0.05] shrink-0">
          <div
            onClick={() => router.push('/')}
            className="flex items-center gap-3 cursor-pointer overflow-hidden"
          >
            <Logo size="sm" showText={!collapsed} />
          </div>

          <Tooltip
            content={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            position="right"
            delay={200}
          >
            <button
              onClick={onToggleCollapse}
              className="p-1.5 text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.05] rounded-lg transition-colors"
            >
              {collapsed ? (
                <PanelLeftOpen className="w-4 h-4" />
              ) : (
                <PanelLeftClose className="w-4 h-4" />
              )}
            </button>
          </Tooltip>
        </div>

        {/* Primary Actions: New Session & Search */}
        <div className="p-3 space-y-2 shrink-0">
          {/* New Session Button */}
          {collapsed ? (
            <Tooltip content="New Session" position="right">
              <button
                onClick={handleNewChatClick}
                className="w-11 h-11 mx-auto flex items-center justify-center rounded-xl bg-purple-600/20 text-purple-300 hover:bg-purple-600/30 hover:text-white border border-purple-500/30 shadow-[0_0_15px_rgba(168,85,247,0.2)] transition-all cursor-pointer"
              >
                <Plus className="w-5 h-5 text-purple-400" />
              </button>
            </Tooltip>
          ) : (
            <button
              onClick={handleNewChatClick}
              className="w-full flex items-center justify-between px-3.5 py-2.5 rounded-xl bg-gradient-to-r from-purple-900/40 via-purple-800/30 to-zinc-900/40 hover:from-purple-800/50 hover:to-zinc-800/50 text-zinc-100 border border-purple-500/30 shadow-[0_0_20px_rgba(168,85,247,0.15)] transition-all group cursor-pointer"
            >
              <div className="flex items-center gap-2.5">
                <div className="w-6 h-6 rounded-lg bg-purple-500/20 border border-purple-400/30 flex items-center justify-center text-purple-300 group-hover:scale-105 transition-transform">
                  <Plus className="w-3.5 h-3.5 text-purple-300" />
                </div>
                <span className="text-xs font-semibold tracking-wide">New Session</span>
              </div>
              <span className="text-[10px] text-zinc-400 font-mono">⌘N</span>
            </button>
          )}

          {/* Search Trigger */}
          {collapsed ? (
            <Tooltip content="Search chats (Ctrl+K)" position="right">
              <button
                onClick={() => setIsSearchOpen(true)}
                className="w-11 h-11 mx-auto flex items-center justify-center rounded-xl text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.04] transition-colors cursor-pointer"
              >
                <Search className="w-4 h-4" />
              </button>
            </Tooltip>
          ) : (
            <button
              onClick={() => setIsSearchOpen(true)}
              className="w-full flex items-center justify-between px-3 py-2 rounded-xl text-zinc-400 hover:text-zinc-200 bg-white/[0.02] hover:bg-white/[0.05] border border-white/[0.05] transition-colors text-xs cursor-pointer"
            >
              <div className="flex items-center gap-2.5">
                <Search className="w-3.5 h-3.5 text-zinc-400" />
                <span>Search sessions...</span>
              </div>
              <kbd className="text-[10px] px-1.5 py-0.5 bg-zinc-800/80 rounded border border-zinc-700 font-mono text-zinc-400">
                ⌘K
              </kbd>
            </button>
          )}
        </div>

        {/* Navigation Modules */}
        <div className="px-2 py-1.5 space-y-1 shrink-0">
          {!collapsed && (
            <p className="px-2.5 py-1 text-[10px] font-bold text-zinc-400 uppercase tracking-wider">
              Security Operations
            </p>
          )}
          {moduleItems.map((item) => (
            <SidebarItem
              key={item.id}
              icon={item.icon}
              label={item.label}
              active={activeModule === item.id}
              collapsed={collapsed}
              accentColor={item.color}
              onClick={() => handleModuleClick(item.id)}
            />
          ))}
        </div>

        {/* Dynamic Recent Conversations Section */}
        {!collapsed && (
          <div className="flex-1 overflow-y-auto px-2 py-3 divide-y divide-transparent min-h-0">
            <div className="flex items-center justify-between px-2.5 py-1 mb-1">
              <p className="text-[10px] font-bold text-zinc-400 uppercase tracking-wider">
                Recent Investigations
              </p>
              <span className="text-[10px] text-zinc-400 font-mono">
                {recentConversations.length}
              </span>
            </div>

            <div className="space-y-0.5">
              {recentConversations.length === 0 ? (
                <div className="px-3 py-4 text-center text-xs text-zinc-400">
                  No previous sessions yet
                </div>
              ) : (
                recentConversations.slice(0, 8).map((conv) => {
                  const isSelected = activeId === conv.id;
                  return (
                    <div
                      key={conv.id}
                      onClick={() => handleSelectConversation(conv)}
                      className={cn(
                        'group flex items-center justify-between px-3 py-2 rounded-xl text-xs cursor-pointer transition-all',
                        isSelected
                          ? 'bg-purple-600/15 text-purple-200 border border-purple-500/20 font-medium'
                          : 'text-zinc-400 hover:text-zinc-200 hover:bg-white/[0.03]'
                      )}
                    >
                      <div className="flex items-center gap-2 min-w-0 flex-1">
                        <MessageSquare className="w-3 h-3 text-zinc-400 shrink-0 group-hover:text-purple-400" />
                        <span className="truncate">{conv.title}</span>
                      </div>
                      <button
                        onClick={(e) => handleDeleteConversation(e, conv.id)}
                        className="opacity-0 group-hover:opacity-100 p-1 text-zinc-400 hover:text-red-400 transition-opacity ml-1 rounded"
                      >
                        <Trash2 className="w-3 h-3" />
                      </button>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        )}

        {/* Collapsed spacer */}
        {collapsed && <div className="flex-1" />}

        {/* Bottom Bar: Settings & User Identity */}
        <div className="p-3 border-t border-white/[0.06] bg-[#07070b] space-y-2 shrink-0">
          <SidebarItem
            icon={Settings}
            label="Settings"
            collapsed={collapsed}
            onClick={() => setIsSettingsOpen(true)}
          />

          {/* User Profile Capsule */}
          {!collapsed ? (
            <div className="flex items-center justify-between p-2 rounded-xl bg-white/[0.02] border border-white/[0.04]">
              <div className="flex items-center gap-2.5 min-w-0">
                <div className="w-7 h-7 rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-xs font-bold text-white shadow-sm ring-1 ring-purple-400/30">
                  N
                </div>
                <div className="min-w-0 flex flex-col">
                  <span className="text-xs font-medium text-zinc-200 truncate">Security Analyst</span>
                  <span className="text-[10px] text-zinc-400 truncate">Nexus Operator</span>
                </div>
              </div>
              <Shield className="w-3.5 h-3.5 text-purple-400/70" />
            </div>
          ) : (
            <Tooltip content="Profile: Nexus Operator" position="right">
              <div className="w-9 h-9 mx-auto rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-xs font-bold text-white shadow-sm ring-1 ring-purple-400/30 cursor-pointer">
                N
              </div>
            </Tooltip>
          )}
        </div>
      </aside>

      {/* Interactive Modals */}
      <SearchModal isOpen={isSearchOpen} onClose={() => setIsSearchOpen(false)} />
      <SettingsModal isOpen={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
    </>
  );
};
