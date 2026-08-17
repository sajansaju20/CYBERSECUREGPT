'use client';

import React from 'react';
import { Message } from '@/types/chat';
import { FileText, Image as ImageIcon, FileCode, Package, File } from 'lucide-react';
import { formatFileSize, formatDate } from '@/lib/utils';

interface UserMessageProps {
  message: Message;
}

export const UserMessage: React.FC<UserMessageProps> = ({ message }) => {
  const getFileIcon = (type: string, name: string) => {
    if (type.startsWith('image/') || name.match(/\.(png|jpe?g|webp|gif|svg)$/i)) {
      return <ImageIcon className="w-3.5 h-3.5 text-purple-400" />;
    }
    if (type.includes('pdf') || name.endsWith('.pdf')) {
      return <FileText className="w-3.5 h-3.5 text-red-400" />;
    }
    if (name.endsWith('.apk')) {
      return <Package className="w-3.5 h-3.5 text-cyan-400" />;
    }
    if (name.match(/\.(py|js|ts|tsx|c|cpp|go|rs|json|sh|sql|php|java)$/i)) {
      return <FileCode className="w-3.5 h-3.5 text-emerald-400" />;
    }
    return <File className="w-3.5 h-3.5 text-blue-400" />;
  };

  return (
    <div className="flex justify-end w-full my-3 animate-in fade-in slide-in-from-bottom-2 duration-200">
      <div className="max-w-[85%] sm:max-w-[75%] md:max-w-[68%] flex flex-col items-end gap-1.5">
        {/* Attachments (if any) */}
        {message.attachments && message.attachments.length > 0 && (
          <div className="flex flex-wrap justify-end gap-2 mb-1">
            {message.attachments.map((att) => (
              <div
                key={att.id}
                className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#141220] border border-purple-500/30 text-xs text-zinc-200 shadow-md"
              >
                {att.previewUrl ? (
                  <img
                    src={att.previewUrl}
                    alt={att.name}
                    className="w-5 h-5 rounded object-cover border border-white/20"
                  />
                ) : (
                  getFileIcon(att.type, att.name)
                )}
                <span className="font-medium max-w-[130px] truncate">{att.name}</span>
                {att.size > 0 && (
                  <span className="text-[10px] text-zinc-500 font-mono">
                    {formatFileSize(att.size)}
                  </span>
                )}
              </div>
            ))}
          </div>
        )}

        {/* Message Bubble */}
        <div className="relative px-4.5 py-3 rounded-2xl rounded-tr-sm bg-gradient-to-r from-purple-700/80 via-purple-600/85 to-indigo-700/80 text-white shadow-[0_4px_20px_rgba(147,51,234,0.22)] border border-purple-400/25">
          <p className="text-sm md:text-base leading-relaxed whitespace-pre-wrap break-words selection:bg-purple-900 selection:text-white">
            {message.content}
          </p>
        </div>

        {/* Timestamp */}
        {message.timestamp && (
          <span className="text-[10px] text-zinc-500 font-mono px-1">
            {formatDate(message.timestamp)}
          </span>
        )}
      </div>
    </div>
  );
};
