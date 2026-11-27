import type { ButtonHTMLAttributes } from 'react';

type Variant = 'primary' | 'secondary' | 'ghost';

const VARIANTS: Record<Variant, string> = {
  primary: 'h-8 px-3.5 bg-accent-strong text-on-accent font-semibold hover:bg-accent',
  secondary: 'h-7 px-3 border border-border-strong bg-transparent text-fg hover:bg-surface-2',
  ghost: 'h-7 px-2.5 bg-transparent text-fg-muted hover:bg-surface-2 hover:text-fg',
};

export function Button({
  variant = 'secondary',
  className = '',
  type = 'button',
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }) {
  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center gap-1.5 rounded-control transition-colors duration-[120ms] ease-out disabled:cursor-not-allowed disabled:opacity-50 ${VARIANTS[variant]} ${className}`}
      {...rest}
    />
  );
}
