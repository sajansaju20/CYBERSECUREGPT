'use client';

import React, { useState } from 'react';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { Copy, Check, Terminal } from 'lucide-react';
import { cn } from '@/lib/utils';

interface CodeBlockProps {
  language?: string;
  value: string;
  className?: string;
}

export const CodeBlock: React.FC<CodeBlockProps> = ({ language = 'text', value, className }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    if (!value) return;
    navigator.clipboard.writeText(value);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const cleanLang = language.replace(/^language-/, '').toLowerCase() || 'code';

  return (
    <div
      className={cn(
        'relative my-3 rounded-xl overflow-hidden bg-[#090910] border border-white/[0.08] shadow-[0_4px_20px_rgba(0,0,0,0.5)] group',
        className
      )}
    >
      {/* Code Header Bar */}
      <div className="flex items-center justify-between px-4 py-2 bg-[#10101a] border-b border-white/[0.06] text-xs">
        <div className="flex items-center gap-2 text-zinc-400 font-mono">
          <Terminal className="w-3.5 h-3.5 text-purple-400" />
          <span className="uppercase text-[11px] font-semibold tracking-wider">{cleanLang}</span>
        </div>
        <button
          onClick={handleCopy}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-[11px] font-medium text-zinc-400 hover:text-purple-300 hover:bg-white/[0.06] transition-colors"
          aria-label="Copy code to clipboard"
        >
          {copied ? (
            <>
              <Check className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-emerald-400">Copied!</span>
            </>
          ) : (
            <>
              <Copy className="w-3.5 h-3.5" />
              <span>Copy</span>
            </>
          )}
        </button>
      </div>

      {/* Syntax Highlighted Area */}
      <div className="overflow-x-auto text-xs sm:text-sm font-mono">
        <SyntaxHighlighter
          language={cleanLang === 'code' ? 'text' : cleanLang}
          style={vscDarkPlus}
          customStyle={{
            margin: 0,
            padding: '1rem',
            background: 'transparent',
            fontSize: '0.85rem',
            lineHeight: '1.5',
          }}
          wrapLongLines={false}
        >
          {value}
        </SyntaxHighlighter>
      </div>
    </div>
  );
};
