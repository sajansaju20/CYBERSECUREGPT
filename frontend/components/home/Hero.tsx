'use client';

import React from 'react';
import { Logo } from '@/components/ui/Logo';
import { APP_NAME, APP_TAGLINE } from '@/lib/constants';

interface HeroProps {
  greeting?: string;
}

export const Hero: React.FC<HeroProps> = ({
  greeting = 'How can I help you secure today?',
}) => {
  return (
    <div className="flex flex-col items-center text-center select-none relative z-10 max-w-3xl mx-auto px-4 mb-8">
      {/* Ambient background glow */}
      <div className="absolute -top-16 left-1/2 -translate-x-1/2 w-96 h-44 bg-gradient-to-r from-purple-600/15 via-violet-600/10 to-cyan-500/10 blur-3xl pointer-events-none rounded-full" />

      {/* CyberSecureGPT Logo */}
      <div className="mb-4">
        <Logo size="xl" animated />
      </div>

      {/* Brand Title */}
      <h1 className="text-4xl sm:text-5xl md:text-6xl font-extrabold tracking-tight mb-2">
        <span className="bg-gradient-to-r from-white via-purple-100 to-zinc-300 bg-clip-text text-transparent">
          {APP_NAME}
        </span>
      </h1>

      {/* Tagline */}
      <p className="text-xs sm:text-sm font-semibold tracking-widest uppercase bg-gradient-to-r from-purple-400 via-fuchsia-400 to-cyan-400 bg-clip-text text-transparent mb-4">
        {APP_TAGLINE}
      </p>

      {/* Conversational Greeting */}
      <p className="text-xl sm:text-2xl text-zinc-300 font-medium tracking-tight">
        {greeting}
      </p>
    </div>
  );
};
