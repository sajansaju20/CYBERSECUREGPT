'use client';

import React, { useState, Suspense } from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { MobileSidebar } from '@/components/layout/MobileSidebar';
import { TopBar } from '@/components/layout/TopBar';
import { ChatContainer } from '@/components/chat/ChatContainer';
import { ModuleType } from '@/types/chat';
import { useRouter, useSearchParams } from 'next/navigation';
import { Loader2 } from 'lucide-react';

function ChatWorkspace() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const currentModule = (searchParams.get('module') as ModuleType) || 'chat';
  const conversationId = searchParams.get('id') || undefined;

  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [activeModule, setActiveModule] = useState<ModuleType>(currentModule);

  const handleSelectModule = (mod: ModuleType) => {
    setActiveModule(mod);
    router.push(`/chat?module=${mod}`);
  };

  const handleNewSession = () => {
    router.push(`/chat?module=${activeModule}&new=${Date.now()}`);
  };

  return (
    <div className="flex h-screen w-full bg-[#050505] text-zinc-100 font-sans overflow-hidden">
      {/* Desktop Sidebar */}
      <div className="hidden md:flex shrink-0">
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
          activeModule={activeModule}
          onSelectModule={handleSelectModule}
          onNewChat={handleNewSession}
        />
      </div>

      {/* Mobile Drawer */}
      <MobileSidebar
        isOpen={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
        activeModule={activeModule}
        onSelectModule={handleSelectModule}
        onNewChat={handleNewSession}
      />

      {/* Main Chat Workspace */}
      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden relative">
        <TopBar
          activeModule={activeModule}
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
          onToggleDesktopSidebar={() => setSidebarCollapsed(!sidebarCollapsed)}
          onNewSession={handleNewSession}
        />

        <div className="flex-1 flex flex-col min-h-0 relative">
          <ChatContainer
            key={`${activeModule}-${conversationId || 'new'}`}
            initialModule={activeModule}
            initialConversationId={conversationId}
          />
        </div>
      </div>
    </div>
  );
}

export default function ChatPage() {
  return (
    <Suspense
      fallback={
        <div className="flex h-screen w-full items-center justify-center bg-[#050505] text-zinc-400">
          <Loader2 className="w-8 h-8 animate-spin text-purple-400" />
        </div>
      }
    >
      <ChatWorkspace />
    </Suspense>
  );
}