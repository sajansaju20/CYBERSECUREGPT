'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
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
} from 'lucide-react';
import { AttachmentFile, ModuleType } from '@/types/chat';
import { formatFileSize, generateId } from '@/lib/utils';
import { Tooltip } from '@/components/ui/Tooltip';

interface PromptBoxProps {
  defaultModule?: ModuleType;
}

export const PromptBox: React.FC<PromptBoxProps> = ({ defaultModule = 'chat' }) => {
  const router = useRouter();
  const [input, setInput] = useState('');
  const [attachments, setAttachments] = useState<AttachmentFile[]>([]);
  const [isListening, setIsListening] = useState(false);
  const [speechSupported, setSpeechSupported] = useState(true);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const recognitionRef = useRef<any>(null);

  // Setup Web Speech API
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
        setInput((prev) => (prev ? `${prev} ${finalTranscript}` : finalTranscript));
      }
    };

    recognition.onerror = () => setIsListening(false);
    recognition.onend = () => setIsListening(false);

    recognitionRef.current = recognition;
  }, []);

  const toggleSpeech = () => {
    if (!speechSupported) {
      alert('Voice recognition is not supported in this browser.');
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
        console.error(err);
      }
    }
  };

  const handleFileClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;

    const files = Array.from(e.target.files);
    const newAttachments: AttachmentFile[] = files.map((file) => ({
      id: generateId(),
      name: file.name,
      size: file.size,
      type: file.type || 'application/octet-stream',
      previewUrl: file.type.startsWith('image/') ? URL.createObjectURL(file) : '',
      file,
    }));

    setAttachments((prev) => [...prev, ...newAttachments]);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const removeAttachment = (id: string) => {
    setAttachments((prev) => prev.filter((a) => a.id !== id));
  };

  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault();
    const trimmed = input.trim();
    if (!trimmed && attachments.length === 0) return;

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    }

    localStorage.setItem('initialMessage', trimmed);
    router.push(`/chat?module=${defaultModule}`);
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

  return (
    <div className="w-full max-w-3xl mx-auto px-4 relative z-20">
      {/* Hidden File Input */}
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        multiple
        accept="image/*,.pdf,.apk,.log,.txt,.json,.py,.js,.ts,.go,.c,.cpp,.sql"
        className="hidden"
      />

      {/* Attachment Chips */}
      {attachments.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-2 px-2">
          {attachments.map((att) => (
            <div
              key={att.id}
              className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#141424] border border-purple-500/30 text-xs text-zinc-200 shadow-md"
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
              >
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Large Centered Prompt Box */}
      <form
        onSubmit={handleSubmit}
        className={`flex items-center gap-2 p-2.5 rounded-3xl bg-[#0d0d16]/90 border transition-all duration-300 backdrop-blur-2xl shadow-[0_15px_40px_rgba(0,0,0,0.7)] ${
          isListening
            ? 'border-red-500/50 shadow-[0_0_30px_rgba(239,68,68,0.25)]'
            : 'border-white/[0.1] focus-within:border-purple-500/50 focus-within:shadow-[0_0_35px_rgba(168,85,247,0.25)]'
        }`}
      >
        {/* Attachment Button */}
        <Tooltip content="Attach security file or image" position="top">
          <button
            type="button"
            onClick={handleFileClick}
            className="p-3 text-zinc-400 hover:text-purple-300 hover:bg-white/[0.04] rounded-2xl transition-colors shrink-0"
            aria-label="Attach files"
          >
            <Paperclip className="w-5 h-5" />
          </button>
        </Tooltip>

        {/* Input */}
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={
            isListening
              ? 'Listening to your voice...'
              : 'Investigate threats, solve CTFs, analyze security data...'
          }
          className="flex-1 bg-transparent border-none focus:outline-none text-zinc-100 placeholder:text-zinc-500 text-sm sm:text-base px-2 py-1"
        />

        {/* Mic Button */}
        <Tooltip
          content={
            !speechSupported
              ? 'Voice input unavailable in browser'
              : isListening
              ? 'Stop voice recording'
              : 'Voice input'
          }
          position="top"
        >
          <button
            type="button"
            onClick={toggleSpeech}
            className={`p-3 rounded-2xl transition-all shrink-0 ${
              isListening
                ? 'bg-red-500/20 text-red-400 animate-pulse border border-red-500/40'
                : 'text-zinc-400 hover:text-purple-300 hover:bg-white/[0.04]'
            }`}
            aria-label="Voice input"
          >
            {isListening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
          </button>
        </Tooltip>

        {/* Send Button */}
        <button
          type="submit"
          disabled={!input.trim() && attachments.length === 0}
          className="p-3 rounded-2xl bg-gradient-to-r from-purple-600 via-purple-500 to-indigo-600 text-white hover:from-purple-500 hover:to-indigo-500 transition-all duration-200 shadow-[0_0_20px_rgba(168,85,247,0.35)] disabled:opacity-40 disabled:pointer-events-none disabled:shadow-none shrink-0 active:scale-95 cursor-pointer"
          aria-label="Submit prompt"
        >
          <Send className="w-5 h-5" />
        </button>
      </form>
    </div>
  );
};
