import type { ReactNode } from 'react';
import { CircleCheck, CircleX, Info, TriangleAlert } from 'lucide-react';
import type { Confidence } from '../../domain/types';

export type StatusKind = 'ok' | 'warn' | 'danger' | 'info';

const ICONS = { ok: CircleCheck, warn: TriangleAlert, danger: CircleX, info: Info } as const;
const COLORS: Record<StatusKind, string> = {
  ok: 'text-ok',
  warn: 'text-warn',
  danger: 'text-danger',
  info: 'text-info',
};

/** Status is always icon + text, never colour alone. */
export function StatusLabel({
  status,
  children,
  className = '',
  tintText = false,
}: {
  status: StatusKind;
  children: ReactNode;
  className?: string;
  tintText?: boolean;
}) {
  const Icon = ICONS[status];
  return (
    <span className={`inline-flex items-center gap-1.5 ${tintText ? COLORS[status] : 'text-fg-muted'} ${className}`}>
      <Icon aria-hidden="true" size={14} strokeWidth={1.75} className={COLORS[status]} />
      {children}
    </span>
  );
}

const CONFIDENCE: Record<Confidence, { filled: number; color: string; text: string }> = {
  high: { filled: 3, color: 'bg-ok', text: 'High confidence' },
  medium: { filled: 2, color: 'bg-info', text: 'Medium confidence' },
  low: { filled: 1, color: 'bg-warn', text: 'Low confidence' },
};

export function ConfidenceMeter({ level }: { level: Confidence }) {
  const c = CONFIDENCE[level];
  return (
    <span className="inline-flex items-center gap-2">
      <span aria-hidden="true" className="inline-flex gap-0.5">
        {[0, 1, 2].map((i) => (
          <span key={i} className={`h-1.5 w-3.5 rounded-[1px] ${i < c.filled ? c.color : 'bg-border-strong'}`} />
        ))}
      </span>
      <span className={level === 'low' ? 'text-warn' : 'text-fg'}>{c.text}</span>
    </span>
  );
}
