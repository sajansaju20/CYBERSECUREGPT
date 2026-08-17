'use client';

import React, { useState } from 'react';
import { Message } from '@/types/chat';
import { Logo } from '@/components/ui/Logo';
import { MarkdownRenderer } from './MarkdownRenderer';
import { BlindSpotWidget } from '@/components/cyber/BlindSpotWidget';
import { AutoPatchWidget } from '@/components/cyber/AutoPatchWidget';
import { ApkAnalysisWidget } from '@/components/cyber/ApkAnalysisWidget';
import { ThreatIntelWidget } from '@/components/cyber/ThreatIntelWidget';
import { CtfHintWidget } from '@/components/cyber/CtfHintWidget';
import { Copy, Check, RotateCcw, AlertTriangle } from 'lucide-react';
import { cn, formatDate } from '@/lib/utils';

interface AssistantMessageProps {
  message: Message;
  onRetry?: () => void;
}

export const AssistantMessage: React.FC<AssistantMessageProps> = ({ message, onRetry }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (!message.content) return;
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="flex items-start gap-3.5 w-full my-4 animate-in fade-in slide-in-from-bottom-2 duration-200">
      {/* CyberSecureGPT AI Avatar */}
      <div className="w-8 h-8 shrink-0 mt-0.5 select-none">
        <Logo size="sm" animated={message.isStreaming} />
      </div>

      {/* Message Content Container */}
      <div className="flex-1 min-w-0 flex flex-col gap-2">
        {/* Author & Timestamp */}
        <div className="flex items-center gap-2 select-none">
          <span className="text-xs font-semibold text-purple-300 tracking-wide">
            CyberSecure<span className="text-zinc-300">GPT</span>
          </span>
          {message.timestamp && (
            <span className="text-[10px] text-zinc-400 font-mono">
              • {formatDate(message.timestamp)}
            </span>
          )}
          {message.isStreaming && (
            <span className="inline-flex items-center gap-1 text-[11px] text-purple-400 font-mono animate-pulse">
              <span className="w-1.5 h-1.5 rounded-full bg-purple-400" />
              Streaming response...
            </span>
          )}
        </div>

        {/* Error State */}
        {message.error ? (
          <div className="p-4 rounded-2xl bg-red-950/20 border border-red-500/30 text-red-300 text-sm space-y-3">
            <div className="flex items-start gap-2.5">
              <AlertTriangle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-zinc-100">Analysis Incomplete</p>
                <p className="text-xs text-red-300/90 mt-1">
                  {message.errorMessage ||
                    "CyberSecureGPT couldn't complete that request. Please verify connection and try again."}
                </p>
              </div>
            </div>
            {onRetry && (
              <button
                onClick={onRetry}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-red-900/30 text-red-200 hover:bg-red-900/50 border border-red-500/20 transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                Retry Analysis
              </button>
            )}
          </div>
        ) : (
          <>
            {/* Structured Cyber Widgets */}
            {message.isBlindSpotWidget && message.blindSpotData && (
              <BlindSpotWidget data={message.blindSpotData} />
            )}

            {message.isAutoPatchWidget && message.autoPatchData && (
              <AutoPatchWidget data={message.autoPatchData} />
            )}

            {message.isApkWidget && message.apkData && (
              <ApkAnalysisWidget data={message.apkData} />
            )}

            {message.isThreatIntelWidget && message.threatIntelData && (
              <ThreatIntelWidget data={message.threatIntelData} />
            )}

            {message.isCtfWidget && message.ctfData && (
              <CtfHintWidget data={message.ctfData} />
            )}

            {/* Markdown Text Body */}
            {message.content && (
              <div className="relative group">
                <MarkdownRenderer content={message.content} />
                {message.isStreaming && (
                  <span className="inline-block w-1.5 h-4 ml-1 bg-purple-400 animate-pulse align-middle" />
                )}
              </div>
            )}

            {/* Assistant Action Toolbar */}
            {!message.isStreaming && message.content && (
              <div className="flex items-center gap-2 pt-1 select-none">
                <button
                  onClick={handleCopy}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded-lg text-[11px] text-zinc-400 hover:text-zinc-200 hover:bg-white/[0.04] transition-colors"
                  aria-label="Copy assistant response"
                >
                  {copied ? (
                    <>
                      <Check className="w-3.5 h-3.5 text-emerald-400" />
                      <span className="text-emerald-400 font-medium">Copied response</span>
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" />
                      <span>Copy</span>
                    </>
                  )}
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};
