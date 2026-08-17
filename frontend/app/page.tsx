'use client';

import React, { useState, Suspense } from 'react';
import { Sidebar } from '@/components/layout/Sidebar';
import { MobileSidebar } from '@/components/layout/MobileSidebar';
import { TopBar } from '@/components/layout/TopBar';
import { Hero } from '@/components/home/Hero';
import { PromptBox } from '@/components/home/PromptBox';
import { QuickActions } from '@/components/home/QuickActions';
import { FeatureCards } from '@/components/home/FeatureCards';
import { ModuleType } from '@/types/chat';
import { useRouter } from 'next/navigation';
import { Loader2 } from 'lucide-react';

function HomeContent() {
  const router = useRouter();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [activeModule, setActiveModule] = useState<ModuleType>('chat');

  const handleSelectModule = (mod: ModuleType) => {
    setActiveModule(mod);
    router.push(`/chat?module=${mod}`);
  };

  const handleNewChat = () => {
    router.push('/chat?new=true');
  };

  return (
    <div className="flex h-screen w-full bg-[#050505] text-zinc-100 font-sans overflow-hidden">
      {/* Desktop & Tablet Sidebar */}
      <div className="hidden md:flex shrink-0">
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
          activeModule={activeModule}
          onSelectModule={handleSelectModule}
          onNewChat={handleNewChat}
        />
      </div>

      {/* Mobile Drawer Sidebar */}
      <MobileSidebar
        isOpen={mobileMenuOpen}
        onClose={() => setMobileMenuOpen(false)}
        activeModule={activeModule}
        onSelectModule={handleSelectModule}
        onNewChat={handleNewChat}
      />

      {/* Main Workspace */}
      <div className="flex-1 flex flex-col min-w-0 h-full overflow-hidden relative">
        {/* Top Header */}
        <TopBar
          activeModule={activeModule}
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
          onToggleDesktopSidebar={() => setSidebarCollapsed(!sidebarCollapsed)}
          onNewSession={handleNewChat}
        />

        {/* Scrollable Center Content */}
        <main className="flex-1 overflow-y-auto overflow-x-hidden flex flex-col justify-between px-4 py-8 relative">
          {/* Subtle Ambient Radial Glow */}
          <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[650px] h-[450px] ambient-glow pointer-events-none" />

          <div className="my-auto py-6">
            {/* Hero Branding */}
            <Hero greeting="How can I help you secure today?" />

            {/* Centered Large Prompt Box */}
            <PromptBox defaultModule={activeModule} />

            {/* Quick Action Chips */}
            <QuickActions />

            {/* Feature Modules Showcase */}
            <FeatureCards />
          </div>

          {/* Minimal Footer */}
          <footer className="text-center text-xs text-zinc-400 py-4 select-none flex flex-col sm:flex-row items-center justify-center gap-3">
            <span>CyberSecureGPT • AI Cybersecurity Assistant</span>
            <span className="hidden sm:inline">•</span>
            <span className="text-purple-400/80">Learn. Investigate. Defend.</span>
          </footer>
        </main>
      </div>
    </div>
  );
}

export default function HomePage() {
  return (
    <Suspense
      fallback={
        <div className="flex h-screen w-full items-center justify-center bg-[#050505] text-zinc-400">
          <Loader2 className="w-8 h-8 animate-spin text-purple-400" />
        </div>
      }
    >
      <HomeContent />
    </Suspense>
  );
}
