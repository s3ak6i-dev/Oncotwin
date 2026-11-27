import type { ReactNode } from 'react';
import type { Timepoint } from '../../domain/types';
import { SimulatedBadge } from '../ui/Badge';

interface ViewportProps {
  label: string;
  timepoint: Timepoint;
  active?: boolean;
  bottomLeft?: string;
  bottomRight?: string;
  children: ReactNode;
}

/**
 * Frame shared by every viewport. When the timepoint is simulated it always
 * draws the violet top edge and the SIMULATED badge; callers cannot opt out (SR-1).
 */
export function Viewport({ label, timepoint, active = false, bottomLeft, bottomRight, children }: ViewportProps) {
  const simulated = timepoint.kind === 'simulated';
  return (
    <figure
      data-testid="viewport"
      data-provenance={timepoint.kind}
      className={`relative m-0 min-h-0 overflow-hidden rounded-panel border bg-viewport ${
        active ? 'border-accent' : 'border-border'
      }`}
    >
      <div className="absolute inset-0">{children}</div>
      <figcaption className="caps absolute top-2 left-2.5 text-fg">{label}</figcaption>
      <span className="caps font-mono absolute top-2 right-2.5 text-fg-muted">{timepoint.date}</span>
      {bottomLeft && <span className="caps font-mono absolute bottom-2 left-2.5 text-fg-muted">{bottomLeft}</span>}
      {bottomRight && <span className="caps font-mono absolute right-2.5 bottom-2 text-fg-muted">{bottomRight}</span>}
      {simulated && (
        <>
          <div aria-hidden="true" className="absolute inset-x-0 top-0 h-[3px] bg-sim" />
          <SimulatedBadge modelVersion={timepoint.modelVersion} className="absolute top-8 right-2.5" />
        </>
      )}
    </figure>
  );
}
