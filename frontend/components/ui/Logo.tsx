import React from 'react';
import Image from 'next/image';
import { cn } from '@/lib/utils';

interface LogoProps {
  size?: 'sm' | 'md' | 'lg' | 'xl';
  showText?: boolean;
  className?: string;
  animated?: boolean;
  useImage?: boolean;
}

export const Logo: React.FC<LogoProps> = ({
  size = 'md',
  showText = false,
  className,
  animated = false,
  useImage = true,
}) => {
  const sizeMap = {
    sm: { box: 'w-7 h-7', iconPx: 24, text: 'text-sm' },
    md: { box: 'w-9 h-9', iconPx: 32, text: 'text-base' },
    lg: { box: 'w-12 h-12', iconPx: 44, text: 'text-xl' },
    xl: { box: 'w-16 h-16', iconPx: 60, text: 'text-2xl' },
  };

  const current = sizeMap[size];

  return (
    <div className={cn('inline-flex items-center gap-3 select-none', className)}>
      <div className={cn('relative flex items-center justify-center shrink-0', current.box)}>
        {/* Outer Glow Halo */}
        <div
          className={cn(
            'absolute inset-0 rounded-xl bg-gradient-to-tr from-purple-600/40 via-violet-600/30 to-cyan-500/40 blur-md',
            animated && 'animate-pulse'
          )}
        />

        {useImage ? (
          <div className={cn('relative z-10 w-full h-full flex items-center justify-center transition-transform duration-300', animated && 'hover:scale-105')}>
            <Image
              src="/icon.png"
              alt="CyberSecureGPT Logo"
              width={current.iconPx}
              height={current.iconPx}
              className="object-contain rounded-lg drop-shadow-[0_0_8px_rgba(168,85,247,0.5)]"
              priority
            />
          </div>
        ) : (
          /* Fallback Diamond Shield SVG */
          <svg
            viewBox="0 0 40 40"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            className={cn('w-full h-full relative z-10 transition-transform duration-300', animated && 'hover:scale-105')}
          >
            <defs>
              <linearGradient id="cyberShieldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#A855F7" />
                <stop offset="50%" stopColor="#7C3AED" />
                <stop offset="100%" stopColor="#00D9FF" />
              </linearGradient>
              <linearGradient id="cyberShieldFill" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#1E1035" stopOpacity="0.8" />
                <stop offset="100%" stopColor="#0B0B14" stopOpacity="0.9" />
              </linearGradient>
            </defs>

            {/* Rotated Shield Diamond */}
            <rect
              x="20"
              y="4"
              width="22.6"
              height="22.6"
              rx="5"
              transform="rotate(45 20 4)"
              fill="url(#cyberShieldFill)"
              stroke="url(#cyberShieldGrad)"
              strokeWidth="1.75"
            />

            {/* Central AI Nexus Core */}
            <circle cx="20" cy="20" r="3.5" fill="#00D9FF" className={animated ? 'animate-ping origin-center opacity-75' : ''} />
            <circle cx="20" cy="20" r="3" fill="#A855F7" />
            <circle cx="20" cy="20" r="1.5" fill="#FFFFFF" />

            {/* Micro Grid Circuit Nodes */}
            <line x1="20" y1="9" x2="20" y2="14" stroke="#A855F7" strokeWidth="1.2" strokeLinecap="round" opacity="0.8" />
            <line x1="20" y1="26" x2="20" y2="31" stroke="#00D9FF" strokeWidth="1.2" strokeLinecap="round" opacity="0.8" />
            <line x1="9" y1="20" x2="14" y2="20" stroke="#7C3AED" strokeWidth="1.2" strokeLinecap="round" opacity="0.8" />
            <line x1="26" y1="20" x2="31" y2="20" stroke="#A855F7" strokeWidth="1.2" strokeLinecap="round" opacity="0.8" />
          </svg>
        )}
      </div>

      {showText && (
        <div className="flex flex-col">
          <div className="flex items-center gap-1.5">
            <span
              className={cn(
                'font-bold tracking-tight bg-gradient-to-r from-zinc-100 via-purple-200 to-zinc-300 bg-clip-text text-transparent',
                current.text
              )}
            >
              CyberSecure<span className="text-purple-400">GPT</span>
            </span>
          </div>
        </div>
      )}
    </div>
  );
};
