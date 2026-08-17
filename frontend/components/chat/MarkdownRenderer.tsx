'use client';

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { CodeBlock } from './CodeBlock';
import { cn } from '@/lib/utils';

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content, className }) => {
  return (
    <div className={cn('prose prose-invert max-w-none text-zinc-200 text-sm md:text-base leading-relaxed', className)}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          code({ inline, className, children, ...props }: any) {
            const match = /language-(\w+)/.exec(className || '');
            const value = String(children).replace(/\n$/, '');

            if (!inline && (match || value.includes('\n'))) {
              return (
                <CodeBlock
                  language={match ? match[1] : 'text'}
                  value={value}
                />
              );
            }

            return (
              <code
                className="px-1.5 py-0.5 mx-0.5 rounded-md bg-purple-950/40 text-purple-300 border border-purple-500/20 font-mono text-xs font-medium"
                {...props}
              >
                {children}
              </code>
            );
          },
          h1({ children }) {
            return (
              <h1 className="text-xl md:text-2xl font-bold text-zinc-100 mt-5 mb-3 border-b border-white/[0.06] pb-2">
                {children}
              </h1>
            );
          },
          h2({ children }) {
            return (
              <h2 className="text-lg md:text-xl font-semibold text-zinc-100 mt-4 mb-2.5 flex items-center gap-2">
                <span className="w-1.5 h-4 bg-purple-500 rounded-full inline-block" />
                {children}
              </h2>
            );
          },
          h3({ children }) {
            return (
              <h3 className="text-base md:text-lg font-semibold text-zinc-200 mt-3 mb-2">
                {children}
              </h3>
            );
          },
          p({ children }) {
            return <p className="mb-3 leading-relaxed text-zinc-300">{children}</p>;
          },
          ul({ children }) {
            return <ul className="list-disc list-outside ml-5 mb-3 space-y-1 text-zinc-300">{children}</ul>;
          },
          ol({ children }) {
            return <ol className="list-decimal list-outside ml-5 mb-3 space-y-1 text-zinc-300">{children}</ol>;
          },
          li({ children }) {
            return <li className="leading-relaxed pl-1">{children}</li>;
          },
          blockquote({ children }) {
            return (
              <blockquote className="border-l-3 border-purple-500/70 bg-purple-950/15 px-4 py-2 my-3 rounded-r-xl italic text-zinc-300 text-sm">
                {children}
              </blockquote>
            );
          },
          table({ children }) {
            return (
              <div className="overflow-x-auto my-4 rounded-xl border border-white/[0.08] shadow-md">
                <table className="min-w-full divide-y divide-white/[0.08] text-left text-xs sm:text-sm">
                  {children}
                </table>
              </div>
            );
          },
          thead({ children }) {
            return <thead className="bg-[#11111a] text-zinc-300 font-semibold">{children}</thead>;
          },
          tbody({ children }) {
            return <tbody className="divide-y divide-white/[0.04] bg-[#0a0a10]">{children}</tbody>;
          },
          tr({ children }) {
            return <tr className="hover:bg-white/[0.02] transition-colors">{children}</tr>;
          },
          th({ children }) {
            return <th className="px-3.5 py-2.5 font-semibold text-purple-200">{children}</th>;
          },
          td({ children }) {
            return <td className="px-3.5 py-2 text-zinc-300">{children}</td>;
          },
          a({ href, children }) {
            return (
              <a
                href={href}
                target="_blank"
                rel="noopener noreferrer"
                className="text-purple-400 hover:text-purple-300 underline underline-offset-2 transition-colors"
              >
                {children}
              </a>
            );
          },
          hr() {
            return <hr className="my-4 border-white/[0.08]" />;
          },
          strong({ children }) {
            return <strong className="font-semibold text-zinc-100">{children}</strong>;
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
};
