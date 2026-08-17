'use client';

import React, { useState, useEffect } from 'react';
import { X, Sliders, Sparkles, Mic, Shield, Trash2, Check } from 'lucide-react';
import { USER_SETTINGS_KEY } from '@/lib/constants';
import { GlowButton } from './GlowButton';
import { api } from '@/lib/api';

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
}

type TabType = 'model' | 'preferences' | 'privacy' | 'about';

export const SettingsModal: React.FC<SettingsModalProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<TabType>('model');
  const [model, setModel] = useState('CyberSecureGPT Core (FastAPI)');
  const [streaming, setStreaming] = useState(true);
  const [responseStyle, setResponseStyle] = useState('tactical');
  const [healthStatus, setHealthStatus] = useState<string>('checking...');
  const [savedToast, setSavedToast] = useState(false);

  useEffect(() => {
    if (!isOpen) return;

    const stored = typeof window !== 'undefined' ? localStorage.getItem(USER_SETTINGS_KEY) : null;
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        if (parsed.model) setModel(parsed.model);
        if (parsed.streaming !== undefined) setStreaming(parsed.streaming);
        if (parsed.responseStyle) setResponseStyle(parsed.responseStyle);
      } catch {
        // Ignore JSON parsing errors
      }
    }

    let isMounted = true;
    api.checkHealth().then((h) => {
      if (isMounted) {
        setHealthStatus(h.status === 'online' ? `Online (${h.provider || 'FastAPI'})` : 'Offline / Standalone');
      }
    });

    return () => {
      isMounted = false;
    };
  }, [isOpen]);

  const handleSave = () => {
    if (typeof window !== 'undefined') {
      localStorage.setItem(
        USER_SETTINGS_KEY,
        JSON.stringify({
          model,
          streaming,
          responseStyle,
        })
      );
    }
    setSavedToast(true);
    setTimeout(() => {
      setSavedToast(false);
      onClose();
    }, 600);
  };

  const handleClearCache = () => {
    if (confirm('Clear local conversation cache and history?')) {
      if (typeof window !== 'undefined') {
        localStorage.clear();
        window.location.reload();
      }
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-in fade-in duration-200">
      <div
        className="relative w-full max-w-xl bg-[#0c0c14] border border-white/[0.1] rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.08] bg-[#0e0e18]">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-purple-500/10 border border-purple-500/20 text-purple-400">
              <Sliders className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-semibold text-zinc-100 text-base">CyberSecureGPT Settings</h3>
              <p className="text-xs text-zinc-400">Configure local model, engine, and responses</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-zinc-400 hover:text-zinc-200 hover:bg-white/[0.05] rounded-lg transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Content Tabs */}
        <div className="flex flex-1 min-h-[380px] divide-x divide-white/[0.06] overflow-hidden">
          {/* Navigation Sidebar */}
          <div className="w-48 p-3 space-y-1 bg-[#0a0a10] shrink-0">
            {[
              { id: 'model' as TabType, label: 'Model & Engine', icon: Sparkles },
              { id: 'preferences' as TabType, label: 'Response Style', icon: Sliders },
              { id: 'privacy' as TabType, label: 'Privacy & Storage', icon: Shield },
              { id: 'about' as TabType, label: 'About', icon: Mic },
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 text-xs font-medium rounded-xl transition-all ${
                    activeTab === tab.id
                      ? 'bg-purple-600/20 text-purple-300 border border-purple-500/30'
                      : 'text-zinc-400 hover:text-zinc-200 hover:bg-white/[0.03]'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </button>
              );
            })}
          </div>

          {/* Tab Panel */}
          <div className="flex-1 p-6 overflow-y-auto bg-[#0e0e16]">
            {activeTab === 'model' && (
              <div className="space-y-6">
                <div>
                  <label className="block text-xs font-medium text-zinc-400 mb-2">Backend AI Provider</label>
                  <select
                    value={model}
                    onChange={(e) => setModel(e.target.value)}
                    className="w-full bg-[#141420] border border-white/[0.1] rounded-xl px-3 py-2 text-sm text-zinc-200 focus:border-purple-500/50 focus:outline-none"
                  >
                    <option value="CyberSecureGPT Core (FastAPI)">CyberSecureGPT Core (FastAPI Backend)</option>
                    <option value="Gemini 2.5 Flash / Pro (Google AI)">Gemini 2.5 Flash / Pro (Google AI)</option>
                    <option value="Ollama Local LLM (Llama 3 / Mistral)">Ollama Local LLM (Llama 3 / Mistral)</option>
                    <option value="Claude 3.5 Sonnet (Anthropic)">Claude 3.5 Sonnet (Anthropic)</option>
                  </select>
                  <p className="text-[11px] text-zinc-500 mt-1.5">
                    Routes prompt intent to specialized security agents (BlindSpot, AutoPatcher, ThreatIntel).
                  </p>
                </div>

                <div className="p-3.5 rounded-xl bg-[#12121e] border border-white/[0.06] flex items-center justify-between">
                  <div>
                    <span className="text-xs font-medium text-zinc-300">Streaming Responses</span>
                    <p className="text-[11px] text-zinc-500">Enable real-time token SSE streaming</p>
                  </div>
                  <input
                    type="checkbox"
                    checked={streaming}
                    onChange={(e) => setStreaming(e.target.checked)}
                    className="w-4 h-4 accent-purple-600 rounded cursor-pointer"
                  />
                </div>

                <div className="p-3.5 rounded-xl bg-[#12121e] border border-white/[0.06] flex items-center justify-between">
                  <span className="text-xs font-medium text-zinc-400">Engine Health</span>
                  <span className="text-xs px-2.5 py-1 rounded-full bg-purple-500/10 text-purple-300 border border-purple-500/20 font-mono">
                    {healthStatus}
                  </span>
                </div>
              </div>
            )}

            {activeTab === 'preferences' && (
              <div className="space-y-5">
                <div>
                  <label className="block text-xs font-medium text-zinc-400 mb-2">Assistant Persona</label>
                  <div className="grid grid-cols-1 gap-2.5">
                    {[
                      {
                        id: 'tactical',
                        title: 'Tactical & Concise',
                        desc: 'Direct actionable remediation, commands, and structured security data.',
                      },
                      {
                        id: 'deep',
                        title: 'Deep Technical Analysis',
                        desc: 'Comprehensive packet-level, assembly, and protocol security breakdown.',
                      },
                      {
                        id: 'socratic',
                        title: 'CTF Socratic Mentor',
                        desc: 'Guides you with hints and questions without spoiling the direct solution.',
                      },
                    ].map((style) => (
                      <button
                        key={style.id}
                        onClick={() => setResponseStyle(style.id)}
                        className={`text-left p-3 rounded-xl border transition-all ${
                          responseStyle === style.id
                            ? 'bg-purple-600/15 border-purple-500/40 text-purple-200'
                            : 'bg-[#12121e] border-white/[0.06] text-zinc-300 hover:border-white/[0.12]'
                        }`}
                      >
                        <p className="text-xs font-semibold">{style.title}</p>
                        <p className="text-[11px] text-zinc-400 mt-0.5">{style.desc}</p>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'privacy' && (
              <div className="space-y-5">
                <div>
                  <h4 className="text-xs font-medium text-zinc-300 mb-1">Local Storage & Privacy</h4>
                  <p className="text-xs text-zinc-500 mb-4 leading-relaxed">
                    Conversations and module contexts are cached securely in your browser&apos;s localStorage. No proprietary code is sent to untrusted third parties.
                  </p>
                  <button
                    onClick={handleClearCache}
                    className="flex items-center gap-2 px-3 py-2 text-xs font-medium text-red-400 bg-red-950/20 border border-red-500/20 rounded-xl hover:bg-red-950/40 transition-colors"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Clear Local History & Reset Settings
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'about' && (
              <div className="space-y-4 text-xs text-zinc-400">
                <div className="p-4 rounded-xl bg-[#12121e] border border-white/[0.06] space-y-2">
                  <p className="font-semibold text-zinc-200 text-sm">CyberSecureGPT</p>
                  <p className="text-purple-300 font-medium">Tagline: Learn. Investigate. Defend.</p>
                  <p className="text-zinc-500 text-[11px]">Version: 2.4.0 (Production Build)</p>
                  <p className="text-zinc-500 text-[11px]">Engine: FastAPI + SSE Streaming + Intent Classifier</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between px-6 py-3.5 border-t border-white/[0.08] bg-[#12121c]">
          <span className="text-[11px] text-zinc-500">Changes apply immediately</span>
          <div className="flex items-center gap-2">
            <button
              onClick={onClose}
              className="px-3.5 py-1.5 text-xs text-zinc-400 hover:text-zinc-200 rounded-lg transition-colors"
            >
              Cancel
            </button>
            <GlowButton size="sm" onClick={handleSave} leftIcon={savedToast ? <Check className="w-3.5 h-3.5" /> : undefined}>
              {savedToast ? 'Saved!' : 'Save Preferences'}
            </GlowButton>
          </div>
        </div>
      </div>
    </div>
  );
};
