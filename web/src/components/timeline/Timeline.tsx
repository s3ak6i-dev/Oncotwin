import { useRef, type KeyboardEvent } from 'react';
import { isAcquired, type Timepoint } from '../../domain/types';
import { SectionTitle } from '../ui/SectionTitle';

interface Props {
  timepoints: Timepoint[];
  selectedId: string;
  onSelect: (id: string) => void;
}

/** Horizontal inset (in %) so end labels are not clipped. */
const INSET = 6;
const SPAN = 88;

/**
 * The product's signature control: real scans (filled dots), interpolation
 * between them (dotted), and a hatched simulated zone after the latest scan.
 * A radio group with roving focus: Arrow keys, Home and End move the selection.
 */
export function Timeline({ timepoints, selectedId, onSelect }: Props) {
  const refs = useRef<(HTMLButtonElement | null)[]>([]);
  const maxDay = Math.max(...timepoints.map((t) => t.dayOffset), 1);
  const pos = (day: number) => INSET + (day / maxDay) * SPAN;
  const acquired = timepoints.filter(isAcquired);
  const first = acquired[0];
  const last = acquired.at(-1);
  const selectedIndex = Math.max(0, timepoints.findIndex((t) => t.id === selectedId));

  const move = (index: number) => {
    const clamped = Math.min(timepoints.length - 1, Math.max(0, index));
    const target = timepoints[clamped];
    if (!target) return;
    onSelect(target.id);
    refs.current[clamped]?.focus();
  };

  const onKeyDown = (e: KeyboardEvent<HTMLDivElement>) => {
    const keys: Record<string, number> = {
      ArrowRight: selectedIndex + 1,
      ArrowDown: selectedIndex + 1,
      ArrowLeft: selectedIndex - 1,
      ArrowUp: selectedIndex - 1,
      Home: 0,
      End: timepoints.length - 1,
    };
    const next = keys[e.key];
    if (next === undefined) return;
    e.preventDefault();
    move(next);
  };

  return (
    <footer className="col-span-3 flex flex-col gap-2 border-t border-border bg-surface-1 px-4 pt-2.5 pb-3">
      <div className="flex flex-wrap items-center gap-4">
        <SectionTitle id="timeline-title">Timeline</SectionTitle>
        <span className="inline-flex items-center gap-1.5 text-sm text-fg-muted">
          <span aria-hidden="true" className="size-2 rounded-full bg-acquired" />
          Acquired
        </span>
        <span className="inline-flex items-center gap-1.5 text-sm text-fg-muted">
          <span aria-hidden="true" className="w-[18px] border-t-2 border-dotted border-interp" />
          Interpolated
        </span>
        <span className="inline-flex items-center gap-1.5 text-sm text-fg-muted">
          <span aria-hidden="true" className="hatch-sim h-2.5 w-[18px] rounded-[2px] border border-sim" />
          Simulated
        </span>
        <span className="flex-1" />
        <span className="font-mono text-sm text-fg-subtle">← → to step · Home / End</span>
      </div>

      <div className="overflow-x-auto">
        <div
          role="radiogroup"
          aria-labelledby="timeline-title"
          onKeyDown={onKeyDown}
          className="relative h-[76px] min-w-[720px]"
        >
          {first && last && (
            <div
              aria-hidden="true"
              className="absolute top-[9px] border-t-2 border-dotted border-interp"
              style={{ left: `${pos(first.dayOffset)}%`, width: `${pos(last.dayOffset) - pos(first.dayOffset)}%` }}
            />
          )}
          {last && (
            <>
              <div
                aria-hidden="true"
                data-testid="simulated-zone"
                className="hatch-sim absolute top-0.5 box-border h-3.5 rounded-r-control border border-l-0 border-sim bg-sim/5"
                style={{ left: `${pos(last.dayOffset)}%`, right: `${100 - INSET - SPAN - 2}%` }}
              />
              <div aria-hidden="true" className="absolute -top-0.5 h-6 border-l-2 border-acquired" style={{ left: `${pos(last.dayOffset)}%` }} />
            </>
          )}

          {timepoints.map((t, i) => {
            const selected = t.id === selectedId;
            const simulated = t.kind === 'simulated';
            return (
              <button
                key={t.id}
                ref={(el) => {
                  refs.current[i] = el;
                }}
                type="button"
                role="radio"
                aria-checked={selected}
                aria-label={`${simulated ? 'Simulated' : 'Acquired scan'} ${t.label}, ${t.date}`}
                tabIndex={selected ? 0 : -1}
                onClick={() => onSelect(t.id)}
                className="absolute top-0 flex -translate-x-1/2 flex-col items-center gap-1.5 rounded-control border-0 bg-transparent px-1 pb-0.5"
                style={{ left: `${pos(t.dayOffset)}%` }}
              >
                <span className="relative flex size-5 items-center justify-center">
                  {selected && <span aria-hidden="true" className="absolute -inset-0.5 rounded-full border-2 border-accent" />}
                  {simulated ? (
                    <span aria-hidden="true" className="size-[9px] rotate-45 border-[1.5px] border-sim bg-surface-1" />
                  ) : (
                    <span aria-hidden="true" className="size-3 rounded-full bg-acquired" />
                  )}
                </span>
                <span className={`font-mono text-sm leading-[14px] font-medium ${simulated ? 'text-sim-label' : 'text-fg'}`}>{t.label}</span>
                <span className="text-xs leading-[14px] whitespace-nowrap text-fg-subtle">
                  {t.kind === 'acquired' ? t.description : 'Projected'} · <span className="font-mono">{t.date}</span>
                </span>
              </button>
            );
          })}
        </div>
      </div>
    </footer>
  );
}
