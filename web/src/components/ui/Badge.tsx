import { TriangleAlert } from 'lucide-react';

interface ClassProp {
  className?: string;
}

/** The persistent label carried by every piece of simulated content (SR-1). */
export function SimulatedBadge({ modelVersion, className = '' }: ClassProp & { modelVersion?: string }) {
  return (
    <span
      data-provenance-label="simulated"
      className={`caps font-mono hatch-sim inline-flex items-center rounded-full border border-sim bg-sim-surface px-2 text-sim-fg ${className}`}
    >
      Simulated{modelVersion ? ` · ${modelVersion}` : ''}
    </span>
  );
}

export function AcquiredBadge({ className = '' }: ClassProp) {
  return (
    <span className={`caps inline-flex items-center gap-1.5 text-fg ${className}`}>
      <span aria-hidden="true" className="size-2 rounded-full bg-acquired" />
      Acquired
    </span>
  );
}

export function ResearchUseBadge({ onClick }: { onClick?: () => void }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="caps inline-flex items-center gap-1.5 rounded-full border border-warn bg-transparent px-2 py-0.5 text-warn hover:bg-warn/10"
    >
      <TriangleAlert aria-hidden="true" size={12} strokeWidth={1.75} />
      Research use only
    </button>
  );
}
