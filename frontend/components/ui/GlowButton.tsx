import React from 'react';
import { cn } from '@/lib/utils';
import { Loader2 } from 'lucide-react';

interface GlowButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg' | 'icon';
  loading?: boolean;
  glow?: boolean;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  children?: React.ReactNode;
}

export const GlowButton: React.FC<GlowButtonProps> = ({
  variant = 'primary',
  size = 'md',
  loading = false,
  glow = false,
  leftIcon,
  rightIcon,
  className,
  disabled,
  children,
  ...props
}) => {
  const variantStyles = {
    primary:
      'bg-gradient-to-r from-purple-600 via-purple-500 to-indigo-600 text-white hover:from-purple-500 hover:to-indigo-500 border border-purple-400/30 shadow-[0_0_20px_rgba(168,85,247,0.25)]',
    secondary:
      'bg-[#13131c] text-zinc-200 hover:text-white hover:bg-[#1a1a28] border border-white/[0.08] hover:border-purple-500/30 shadow-[0_2px_10px_rgba(0,0,0,0.3)]',
    ghost:
      'bg-transparent text-zinc-400 hover:text-zinc-100 hover:bg-white/[0.05] border border-transparent',
    danger:
      'bg-red-950/40 text-red-300 hover:bg-red-900/50 border border-red-500/30 hover:border-red-500/50',
  };

  const sizeStyles = {
    sm: 'px-3 py-1.5 text-xs rounded-xl gap-1.5',
    md: 'px-4 py-2 text-sm rounded-xl gap-2',
    lg: 'px-5 py-2.5 text-base rounded-2xl gap-2.5',
    icon: 'p-2.5 rounded-xl aspect-square',
  };

  return (
    <button
      disabled={disabled || loading}
      className={cn(
        'relative inline-flex items-center justify-center font-medium transition-all duration-200 cursor-pointer select-none active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none disabled:cursor-not-allowed',
        variantStyles[variant],
        sizeStyles[size],
        glow && 'shadow-[0_0_25px_rgba(168,85,247,0.4)]',
        className
      )}
      {...props}
    >
      {loading ? (
        <Loader2 className="w-4 h-4 animate-spin text-current" />
      ) : (
        <>
          {leftIcon && <span className="shrink-0">{leftIcon}</span>}
          {children}
          {rightIcon && <span className="shrink-0">{rightIcon}</span>}
        </>
      )}
    </button>
  );
};
