import { isAcquired, type CaseData, type Timepoint } from '../../domain/types';
import { fmtNum } from '../../domain/format';
import type { OverlayState } from '../viewports/overlays';
import { SectionTitle } from '../ui/SectionTitle';
import { StatusLabel } from '../ui/Status';

interface Props {
  data: CaseData;
  selected: Timepoint;
  onSelect: (id: string) => void;
  overlays: OverlayState;
  onOverlaysChange: (next: OverlayState) => void;
}

export function LeftRail({ data, selected, onSelect, overlays, onOverlaysChange }: Props) {
  const { clinical, patient } = data;
  const studies = data.timepoints.filter(isAcquired);
  const volume =
    selected.kind === 'acquired' ? selected.measurements.volumeMl : selected.projection.volumeMl.median;

  const structures = [
    { key: 'tumour', label: 'Tumour', swatch: 'bg-tumour', meta: `${fmtNum(volume, 1)} mL` },
    { key: 'fgt', label: 'Fibroglandular tissue', swatch: 'bg-fgt', meta: '' },
    { key: 'nodes', label: 'Axillary nodes', swatch: 'bg-node', meta: '2' },
  ] as const;

  return (
    <aside aria-label="Case navigation" className="flex min-h-0 flex-col gap-4 overflow-y-auto border-r border-border bg-surface-1 p-3">
      <section className="flex flex-col gap-1.5" aria-labelledby="ctx-title">
        <SectionTitle id="ctx-title">Clinical context</SectionTitle>
        <dl className="m-0 grid grid-cols-[auto_1fr] gap-x-3 gap-y-0.5 text-sm leading-[18px]">
          <dt className="text-fg-subtle">Histology</dt>
          <dd className="m-0">{clinical.histology}</dd>
          <dt className="text-fg-subtle">Receptors</dt>
          <dd className="m-0 font-mono">{clinical.receptors}</dd>
          <dt className="text-fg-subtle">Regimen</dt>
          <dd className="m-0">{clinical.regimen}</dd>
          <dt className="text-fg-subtle">Cycle</dt>
          <dd className="m-0 font-mono">
            {clinical.cycle.current} of {clinical.cycle.total}
          </dd>
        </dl>
      </section>

      <section className="flex flex-col gap-1.5" aria-labelledby="studies-title">
        <SectionTitle id="studies-title">Studies</SectionTitle>
        <ul className="m-0 flex list-none flex-col gap-1.5 p-0">
          {studies.map((s, i) => {
            const isSelected = s.id === selected.id;
            const isLatest = i === studies.length - 1;
            return (
              <li key={s.id}>
                <button
                  type="button"
                  aria-pressed={isSelected}
                  onClick={() => onSelect(s.id)}
                  className={`flex w-full flex-col gap-0.5 rounded-control border px-2 py-1.5 text-left ${
                    isSelected ? 'border-accent bg-accent/10' : 'border-border bg-surface-2 hover:bg-surface-3'
                  }`}
                >
                  <span className="flex justify-between gap-2">
                    <span>
                      <span className="font-mono font-medium">{s.label}</span>{' '}
                      <span className="text-fg-muted">
                        {s.description}
                        {isLatest ? ' · latest' : ''}
                      </span>
                    </span>
                    {isSelected && <span className="caps text-accent">Viewing</span>}
                  </span>
                  <span className="flex justify-between gap-2 text-sm">
                    <span className="font-mono text-fg-subtle">{s.date}</span>
                    {s.qc === 'passed' ? (
                      <StatusLabel status="ok">QC passed</StatusLabel>
                    ) : (
                      <StatusLabel status="danger" tintText>
                        QC failed
                      </StatusLabel>
                    )}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </section>

      <fieldset className="m-0 flex flex-col gap-0.5 border-0 p-0">
        <legend className="caps mb-1.5 p-0 text-fg-muted">Structures</legend>
        {structures.map(({ key, label, swatch, meta }) => (
          <label key={key} className="flex min-h-7 cursor-pointer items-center gap-2">
            <input
              type="checkbox"
              checked={overlays[key]}
              onChange={(e) => onOverlaysChange({ ...overlays, [key]: e.target.checked })}
              className="m-0 accent-accent"
            />
            <span aria-hidden="true" className={`size-2.5 rounded-[2px] ${swatch}`} />
            <span className="flex-1">{label}</span>
            {meta && <span className="font-mono text-fg-subtle">{meta}</span>}
          </label>
        ))}
        <label className="mt-2 flex flex-col gap-1 text-sm text-fg-muted">
          <span className="flex justify-between">
            Overlay opacity <span className="font-mono">{Math.round(overlays.fillOpacity * 100)}%</span>
          </span>
          <input
            type="range"
            min={10}
            max={70}
            step={5}
            value={Math.round(overlays.fillOpacity * 100)}
            onChange={(e) => onOverlaysChange({ ...overlays, fillOpacity: Number(e.target.value) / 100 })}
            className="accent-accent"
          />
        </label>
      </fieldset>

      <div className="flex-1" />
      {patient.isMock && (
        <p className="m-0 text-sm text-fg-subtle">Mock data for interface development. Not derived from a real patient.</p>
      )}
    </aside>
  );
}
