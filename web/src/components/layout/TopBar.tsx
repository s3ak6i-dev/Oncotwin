import { Columns2, Grid2x2, Square } from 'lucide-react';
import type { CaseData } from '../../domain/types';
import { ResearchUseBadge } from '../ui/Badge';
import { StatusLabel } from '../ui/Status';

function Logo() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
      <circle cx="10" cy="10" r="8.25" fill="none" className="stroke-accent" strokeWidth="1.5" />
      <path d="M10 1.75 A8.25 8.25 0 0 1 10 18.25" fill="none" className="stroke-accent" strokeWidth="1.5" strokeDasharray="2.5 2" />
      <circle cx="10" cy="10" r="2.5" className="fill-accent" />
    </svg>
  );
}

const LAYOUTS = [
  { id: '1x1', label: 'Layout 1 by 1', Icon: Square },
  { id: '2x2', label: 'Layout 2 by 2', Icon: Grid2x2 },
  { id: 'compare', label: 'Compare two timepoints', Icon: Columns2 },
] as const;

export function TopBar({ data, onOpenIntendedUse }: { data: CaseData; onOpenIntendedUse: () => void }) {
  const { patient, timepoints } = data;
  const processed = timepoints.filter((t) => t.kind === 'acquired' && t.qc === 'passed').length;

  return (
    <header className="col-span-3 flex items-center gap-3 border-b border-border bg-surface-1 px-3">
      <div className="flex items-center gap-2">
        <Logo />
        <span className="text-md font-semibold tracking-[-0.01em]">OncoTwin</span>
      </div>
      <div aria-hidden="true" className="h-5 w-px bg-border" />
      <div className="flex items-baseline gap-2">
        <span className="font-mono font-medium">{patient.pseudoId}</span>
        <span className="text-fg-muted">
          {patient.isMock ? 'Mock patient · ' : ''}
          {patient.sex} · b. {patient.birthYear} · {patient.summary}
        </span>
      </div>
      <StatusLabel status="ok">{processed} studies processed</StatusLabel>

      <div className="flex-1" />

      {/* Layout switching is not wired yet; 2×2 is the only layout in R0. */}
      <div role="group" aria-label="Viewport layout" className="flex gap-0.5 rounded-control border border-border bg-canvas p-0.5">
        {LAYOUTS.map(({ id, label, Icon }) => {
          const active = id === '2x2';
          return (
            <button
              key={id}
              type="button"
              aria-label={label}
              aria-pressed={active}
              disabled={!active}
              title={active ? label : `${label} (coming soon)`}
              className={`flex h-6 w-7 items-center justify-center rounded-[2px] disabled:cursor-not-allowed ${
                active ? 'bg-accent/15 text-accent' : 'text-fg-subtle'
              }`}
            >
              <Icon aria-hidden="true" size={14} strokeWidth={1.75} />
            </button>
          );
        })}
      </div>
      <ResearchUseBadge onClick={onOpenIntendedUse} />
    </header>
  );
}
