'use client';

import React, { useState, useRef, useEffect } from 'react';
import {
  Send,
  Paperclip,
  Mic,
  MicOff,
  X,
  Image as ImageIcon,
  FileText,
  Package,
  FileCode,
  File,
  StopCircle,
} from 'lucide-react';
import { AttachmentFile, ModuleType } from '@/types/chat';
import { MODULES } from '@/lib/constants';
import { formatFileSize, generateId } from '@/lib/utils';
import { Tooltip } from '@/components/ui/Tooltip';

interface ChatInputProps {
  onSendMessage: (text: string, attachments?: AttachmentFile[]) => void;
  isLoading?: boolean;
  activeModule?: ModuleType;
  onStopStreaming?: () => void;
  placeholder?: string;
  initialValue?: string;
}

export const ChatInput: React.FC<ChatInputProps> = ({
  onSendMessage,
  isLoading = false,
  activeModule = 'chat',
  onStopStreaming,
  placeholder,
  initialValue = '',
}) => {
  const [text, setText] = useState(initialValue);
  const [attachments, setAttachments] = useState<AttachmentFile[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);

  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const recognitionRef = useRef<any>(null);
  const isSubmittingRef = useRef<boolean>(false);

  const currentModule = MODULES[activeModule] || MODULES.chat;

  useEffect(() => {
    if (initialValue) {
      setText(initialValue);
      setTimeout(() => adjustHeight(), 50);
    }
  }, [initialValue]);

  // Reset submitting ref when loading changes to false
  useEffect(() => {
    if (!isLoading) {
      isSubmittingRef.current = false;
    }
  }, [isLoading]);

  // Adjust textarea height dynamically
  const adjustHeight = () => {
    const textarea = textareaRef.current;
    if (!textarea) return;
    textarea.style.height = 'auto';
    const newHeight = Math.min(textarea.scrollHeight, 180);
    textarea.style.height = `${Math.max(newHeight, 44)}px`;
  };

  useEffect(() => {
    adjustHeight();
  }, [text]);

  // Voice recognition setup
  useEffect(() => {
    const SpeechRecognition =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setSpeechSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onresult = (event: any) => {
      let finalTranscript = '';
      for (let i = event.resultIndex; i < event.results.length; ++i) {
        if (event.results[i].isFinal) {
          finalTranscript += event.results[i][0].transcript;
        }
      }
      if (finalTranscript) {
        setText((prev) => (prev ? `${prev} ${finalTranscript}` : finalTranscript));
      }
    };

    recognition.onerror = (event: any) => {
      console.warn('Speech recognition error:', event.error);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognitionRef.current = recognition;
  }, []);

  const toggleSpeech = () => {
    if (!speechSupported) {
      alert('Voice recognition is not supported in this browser. Please use Chrome, Edge, or Safari.');
      return;
    }

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current?.start();
        setIsListening(true);
      } catch (err) {
        console.error('Failed to start speech recognition', err);
      }
    }
  };

  const handleFileClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;

    const files = Array.from(e.target.files);
    const newAttachments: AttachmentFile[] = files.map((file) => {
      let previewUrl = '';
      if (file.type.startsWith('image/')) {
        previewUrl = URL.createObjectURL(file);
      }
      return {
        id: generateId(),
        name: file.name,
        size: file.size,
        type: file.type || 'application/octet-stream',
        previewUrl,
        file,
      };
    });

    setAttachments((prev) => [...prev, ...newAttachments]);
    // Reset file input
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const removeAttachment = (id: string) => {
    setAttachments((prev) => {
      const removed = prev.find((a) => a.id === id);
      if (removed?.previewUrl) URL.revokeObjectURL(removed.previewUrl);
      return prev.filter((a) => a.id !== id);
    });
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSubmit = () => {
    const trimmed = text.trim();
    if ((!trimmed && attachments.length === 0) || isLoading || isSubmittingRef.current) return;

    isSubmittingRef.current = true;

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    }

    onSendMessage(trimmed, attachments);
    setText('');
    setAttachments([]);
    if (textareaRef.current) {
      textareaRef.current.style.height = '44px';
    }
  };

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

  const defaultPlaceholder =
    placeholder ||
    (isListening ? 'Listening to your voice...' : currentModule.placeholder);

  return (
    <div className="relative w-full max-w-4xl mx-auto px-4 pb-4 pt-2">
      {/* Hidden File Input */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        multiple
        accept="image/*,.pdf,.apk,.log,.txt,.json,.py,.js,.ts,.go,.c,.cpp,.sql"
        className="hidden"
      />

      {/* Selected Attachments Preview Chips */}
      {attachments.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-2 px-2 animate-in fade-in slide-in-from-bottom-2">
          {attachments.map((att) => (
            <div
              key={att.id}
              className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#141424] border border-purple-500/30 text-xs text-zinc-200 shadow-lg"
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
              <span className="font-medium max-w-[140px] truncate">{att.name}</span>
              <span className="text-[10px] text-zinc-500 font-mono">
                {formatFileSize(att.size)}
              </span>
              <button
                type="button"
                onClick={() => removeAttachment(att.id)}
                className="p-0.5 text-zinc-400 hover:text-red-400 transition-colors ml-0.5"
                aria-label="Remove attachment"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Main Input Pill Container */}
      <div
        className={`relative flex items-end gap-2 p-2 rounded-2xl bg-[#0e0e16]/90 border transition-all duration-200 backdrop-blur-2xl shadow-[0_10px_35px_rgba(0,0,0,0.6)] ${
          isListening
            ? 'border-red-500/50 shadow-[0_0_25px_rgba(239,68,68,0.2)]'
            : 'border-white/[0.1] focus-within:border-purple-500/50 focus-within:shadow-[0_0_30px_rgba(168,85,247,0.2)]'
        }`}
      >
        {/* Attachment Trigger */}
        <Tooltip content="Attach files (Image, PDF, APK, Logs, Code)" position="top">
          <button
            type="button"
            onClick={handleFileClick}
            className="p-2.5 rounded-xl text-zinc-400 hover:text-purple-300 hover:bg-white/[0.05] transition-colors shrink-0 mb-0.5"
            aria-label="Attach files"
          >
            <Paperclip className="w-5 h-5" />
          </button>
        </Tooltip>

        {/* Text Input Area */}
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={defaultPlaceholder}
          rows={1}
          className="flex-1 bg-transparent border-none text-zinc-100 placeholder:text-zinc-500 text-sm md:text-base leading-relaxed py-2 px-1 focus:outline-none resize-none min-h-[44px] max-h-[180px]"
        />

        {/* Voice Input Trigger */}
        <Tooltip
          content={
            !speechSupported
              ? 'Voice input unavailable in this browser'
              : isListening
              ? 'Stop listening'
              : 'Voice input'
          }
          position="top"
        >
          <button
            type="button"
            onClick={toggleSpeech}
            className={`p-2.5 rounded-xl transition-all shrink-0 mb-0.5 ${
              isListening
                ? 'bg-red-500/20 text-red-400 animate-pulse border border-red-500/40'
                : 'text-zinc-400 hover:text-purple-300 hover:bg-white/[0.05]'
            }`}
            aria-label="Voice dictation"
          >
            {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
          </button>
        </Tooltip>

        {/* Send / Stop Streaming Trigger */}
        {isLoading ? (
          <Tooltip content="Stop generation" position="top">
            <button
              type="button"
              onClick={onStopStreaming}
              className="p-2.5 rounded-xl bg-purple-600/30 text-purple-200 hover:bg-purple-600/50 border border-purple-500/40 transition-all shrink-0 mb-0.5 cursor-pointer"
              aria-label="Stop generation"
            >
              <StopCircle className="w-5 h-5 text-purple-300 animate-spin" />
            </button>
          </Tooltip>
        ) : (
          <button
            type="button"
            onClick={handleSubmit}
            disabled={!text.trim() && attachments.length === 0}
            className="p-2.5 rounded-xl bg-gradient-to-r from-purple-600 via-purple-500 to-indigo-600 text-white hover:from-purple-500 hover:to-indigo-500 transition-all duration-200 shadow-[0_0_15px_rgba(168,85,247,0.3)] disabled:opacity-40 disabled:pointer-events-none disabled:shadow-none shrink-0 mb-0.5 cursor-pointer active:scale-95"
            aria-label="Send message"
          >
            <Send className="w-5 h-5" />
          </button>
        )}
      </div>

      {/* Footer disclaimer */}
      <div className="flex items-center justify-between px-3 pt-2 text-[11px] text-zinc-500 select-none">
        <span>Press <kbd className="font-mono text-zinc-400">Enter ↵</kbd> to send, <kbd className="font-mono text-zinc-400">Shift+Enter</kbd> for newline</span>
        <span className="hidden sm:inline">CyberSecureGPT AI Workspace</span>
      </div>
    </div>
  );
};
