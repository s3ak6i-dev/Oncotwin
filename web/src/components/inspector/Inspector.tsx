import type { ReactNode } from 'react';
import { isAcquired, type CaseData, type Timepoint } from '../../domain/types';
import { fmtNum, fmtPct, fmtPctInterval, fmtRange, pctChange } from '../../domain/format';
import { AcquiredBadge, SimulatedBadge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { SectionTitle } from '../ui/SectionTitle';
import { ConfidenceMeter, StatusLabel } from '../ui/Status';
import { VolumeChart } from './VolumeChart';

interface Props {
  data: CaseData;
  selected: Timepoint;
}

function Section({ title, aside, children }: { title: string; aside?: ReactNode; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-2 border-b border-border p-3 last:border-b-0">
      <div className="flex items-center justify-between gap-2">
        <SectionTitle>{title}</SectionTitle>
        {aside}
      </div>
      {children}
    </section>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-control bg-surface-2 px-2 py-1.5">
      <div className="text-sm text-fg-muted">{label}</div>
      <div className="font-mono">{value}</div>
    </div>
  );
}

function TumourAtCursor({ data, selected }: Props) {
  const baseline = data.timepoints.find(isAcquired);
  if (!baseline) return null;
  const base = baseline.measurements.volumeMl;

  if (selected.kind === 'acquired') {
    const m = selected.measurements;
    return (
      <Section title="Tumour · at cursor" aside={<AcquiredBadge />}>
        <div className="flex items-baseline gap-2">
          <span data-testid="volume-value" className="font-mono text-metric font-medium">{fmtNum(m.volumeMl, 1)}</span>
          <span className="font-mono text-fg-muted">mL</span>
        </div>
        <div className="grid grid-cols-2 gap-2">
          <Stat label="Longest diameter" value={`${fmtNum(m.longestDiameterMm, 0)} mm`} />
          <Stat label="Δ vs baseline" value={fmtPct(pctChange(base, m.volumeMl))} />
        </div>
        <div className="font-mono text-sm text-fg-subtle">
          Acquired · {selected.label} · {selected.date} · {selected.segmentation.modelVersion} · {selected.registrationVersion}
        </div>
      </Section>
    );
  }

  const p = selected.projection;
  return (
    <Section title="Tumour · at cursor" aside={<SimulatedBadge />}>
      <div className="flex flex-wrap items-baseline gap-2">
        <span data-testid="volume-value" className="font-mono text-metric font-medium text-sim-fg">{fmtNum(p.volumeMl.median, 1)}</span>
        <span className="font-mono text-fg-muted">mL</span>
        <span data-testid="volume-interval" className="font-mono text-fg-muted">({fmtRange(p.volumeMl, 1)})</span>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <Stat label="Longest diameter" value={`${fmtNum(p.longestDiameterMm.median, 0)} mm (${fmtRange(p.longestDiameterMm, 0)})`} />
        <Stat label="Δ vs baseline" value={fmtPctInterval(base, p.volumeMl)} />
      </div>
      <div className="font-mono text-sm text-fg-subtle">
        Simulated · {selected.label} after latest scan · {selected.date} · {selected.modelVersion}
      </div>
    </Section>
  );
}

export function Inspector({ data, selected }: Props) {
  const { projection } = data;
  const prob = projection.endpoint.probability;
  const latest = data.timepoints.filter(isAcquired).at(-1);

  return (
    <aside aria-label="Measurements and projection" className="flex min-h-0 flex-col overflow-y-auto border-l border-border bg-surface-1">
      <TumourAtCursor data={data} selected={selected} />

      <Section title="Tumour volume over time" aside={<span className="font-mono text-sm text-fg-subtle">mL</span>}>
        <VolumeChart timepoints={data.timepoints} selectedId={selected.id} coverage={projection.coverage} />
      </Section>

      <Section title={`Projected ${projection.endpoint.name}`} aside={<SimulatedBadge />}>
        {projection.oodFlag ? (
          <StatusLabel status="warn" tintText>
            Inputs are outside the validated range. Projection withheld.
          </StatusLabel>
        ) : (
          <>
            <div className="flex items-baseline gap-2">
              <span className="font-mono text-metric font-medium text-sim-fg">{fmtNum(prob.median, 2)}</span>
              <span className="font-mono text-fg-muted">({fmtRange(prob, 2)})</span>
            </div>
            <div aria-hidden="true" className="relative h-2 rounded-full bg-surface-2">
              <div
                className="hatch-sim absolute inset-y-0 box-border rounded-full border border-sim"
                style={{ left: `${prob.lower * 100}%`, width: `${(prob.upper - prob.lower) * 100}%` }}
              />
              <div className="absolute -top-[3px] h-3.5 w-0.5 bg-sim-fg" style={{ left: `${prob.median * 100}%` }} />
            </div>
            <p className="m-0 text-sm leading-[18px] text-fg-muted">
              Projection under the current regimen ({projection.regimen}). Shows a possible outcome, not a recommendation.
            </p>
          </>
        )}
        <div className="font-mono text-sm text-fg-subtle">
          {projection.modelVersion} · inputs {projection.basedOn.join(', ')} · {projection.uncertaintyMethod}
        </div>
      </Section>

      {latest && (
        <Section title={`Segmentation · ${latest.label}`}>
          <div className="flex items-center gap-2">
            <ConfidenceMeter level={latest.segmentation.confidence} />
            <span className="ml-auto font-mono text-fg-subtle">{latest.segmentation.modelVersion}</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {/* Edit and approve flows arrive with the API (FR-204). */}
            <Button variant="primary" disabled={latest.segmentation.approved} title="Not connected yet">
              {latest.segmentation.approved ? 'Approved' : 'Review & approve'}
            </Button>
            <Button variant="secondary" title="Not connected yet">
              Edit mask
            </Button>
          </div>
        </Section>
      )}
    </aside>
  );
}
