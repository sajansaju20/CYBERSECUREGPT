'use client';

import React, { useState, useEffect, useRef } from 'react';
import { Search, X, MessageSquare, ArrowRight, Shield, Command } from 'lucide-react';
import { Conversation } from '@/types/chat';
import { ChatStorage } from '@/lib/chat';
import { MODULES } from '@/lib/constants';
import { formatDate } from '@/lib/utils';
import { useRouter } from 'next/navigation';

interface SearchModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const SearchModal: React.FC<SearchModalProps> = ({ isOpen, onClose }) => {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<Conversation[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  useEffect(() => {
    if (isOpen) {
      setQuery('');
      setResults(ChatStorage.getConversations());
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [isOpen]);

  useEffect(() => {
    if (!isOpen) return;
    const list = ChatStorage.searchConversations(query);
    setResults(list);
  }, [query, isOpen]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        if (isOpen) onClose();
      }
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const handleSelect = (conv: Conversation) => {
    ChatStorage.setActiveConversationId(conv.id);
    router.push(`/chat?module=${conv.module}&id=${conv.id}`);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-24 px-4 bg-black/75 backdrop-blur-md animate-in fade-in duration-200">
      <div className="relative w-full max-w-xl bg-[#0e0e16] border border-white/[0.1] rounded-2xl shadow-[0_20px_50px_rgba(0,0,0,0.8)] overflow-hidden">
        {/* Search Header */}
        <div className="flex items-center px-4 py-3.5 border-b border-white/[0.06] bg-[#12121c]">
          <Search className="w-5 h-5 text-purple-400 shrink-0 mr-3" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search conversations, threats, findings, CTFs..."
            className="flex-1 bg-transparent text-zinc-100 placeholder:text-zinc-500 text-sm focus:outline-none"
          />
          {query && (
            <button
              onClick={() => setQuery('')}
              className="p-1 text-zinc-500 hover:text-zinc-300 rounded-md transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          )}
          <div className="ml-2 pl-2 border-l border-white/[0.08] flex items-center gap-1 text-[11px] text-zinc-500">
            <kbd className="px-1.5 py-0.5 bg-zinc-800/80 rounded border border-zinc-700 font-mono">ESC</kbd>
          </div>
        </div>

        {/* Results List */}
        <div className="max-h-[380px] overflow-y-auto p-2 divide-y divide-white/[0.03]">
          {results.length === 0 ? (
            <div className="py-12 text-center text-zinc-500 text-sm flex flex-col items-center">
              <Shield className="w-8 h-8 text-zinc-600 mb-2 opacity-50" />
              <p>No matching security investigations found</p>
              <span className="text-xs text-zinc-600 mt-1">Try searching for keywords like "SQL", "APK", or "CTF"</span>
            </div>
          ) : (
            results.map((conv) => {
              const moduleConf = MODULES[conv.module] || MODULES.chat;
              return (
                <button
                  key={conv.id}
                  onClick={() => handleSelect(conv)}
                  className="w-full flex items-center justify-between p-3 rounded-xl text-left hover:bg-white/[0.05] hover:border-purple-500/20 border border-transparent transition-all group"
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div
                      className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0 border border-white/[0.06]"
                      style={{ backgroundColor: `${moduleConf.accentColor}15` }}
                    >
                      <MessageSquare className="w-4 h-4" style={{ color: moduleConf.accentColor }} />
                    </div>
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-zinc-200 group-hover:text-purple-300 truncate">
                        {conv.title}
                      </p>
                      <div className="flex items-center gap-2 text-xs text-zinc-500 mt-0.5">
                        <span className="text-zinc-400">{moduleConf.name}</span>
                        <span>•</span>
                        <span>{formatDate(conv.updatedAt)}</span>
                      </div>
                    </div>
                  </div>
                  <ArrowRight className="w-4 h-4 text-zinc-600 group-hover:text-purple-400 opacity-0 group-hover:opacity-100 transition-all shrink-0 ml-2" />
                </button>
              );
            })
          )}
        </div>

        {/* Footer */}
        <div className="px-4 py-2.5 bg-[#09090f] border-t border-white/[0.05] flex items-center justify-between text-[11px] text-zinc-500">
          <div className="flex items-center gap-3">
            <span className="flex items-center gap-1">
              <kbd className="px-1 bg-zinc-800 rounded font-mono">↑</kbd>
              <kbd className="px-1 bg-zinc-800 rounded font-mono">↓</kbd> to navigate
            </span>
            <span className="flex items-center gap-1">
              <kbd className="px-1.5 bg-zinc-800 rounded font-mono">↵</kbd> to select
            </span>
          </div>
          <span>CyberSecureGPT Quick Search</span>
        </div>
      </div>
    </div>
  );
};
