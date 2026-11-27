import { useId } from 'react';
import { isAcquired, isSimulated, type Timepoint } from '../../domain/types';
import { fmtNum } from '../../domain/format';
import { svgSafeId } from '../viewports/overlays';

const W = 296;
const X0 = 24;
const X1 = 280;
const Y_BOTTOM = 120;
const Y_TOP = 10;

interface Props {
  timepoints: Timepoint[];
  selectedId: string;
  coverage: number;
}

/**
 * Acquired: filled points joined by a dotted (interpolated) line.
 * Simulated: dashed median inside a hatched uncertainty band. The band is always drawn (SR-2).
 */
export function VolumeChart({ timepoints, selectedId, coverage }: Props) {
  const hatchId = `vh-${svgSafeId(useId())}`;
  const acquired = timepoints.filter(isAcquired);
  const simulated = timepoints.filter(isSimulated);
  const last = acquired.at(-1);
  if (!last) return null;

  const maxDay = Math.max(...timepoints.map((t) => t.dayOffset));
  const maxValue = Math.max(
    ...acquired.map((t) => t.measurements.volumeMl),
    ...simulated.map((t) => t.projection.volumeMl.upper),
  );
  const top = Math.max(10, Math.ceil(maxValue / 10) * 10);
  const x = (day: number) => X0 + (day / maxDay) * (X1 - X0);
  const y = (v: number) => Y_BOTTOM - (v / top) * (Y_BOTTOM - Y_TOP);
  const pt = (day: number, v: number) => `${x(day).toFixed(1)},${y(v).toFixed(1)}`;

  const lastPt = pt(last.dayOffset, last.measurements.volumeMl);
  const bandUpper = simulated.map((t) => pt(t.dayOffset, t.projection.volumeMl.upper));
  const bandLower = simulated.map((t) => pt(t.dayOffset, t.projection.volumeMl.lower)).reverse();
  const band = [lastPt, ...bandUpper, ...bandLower].join(' ');
  const median = [lastPt, ...simulated.map((t) => pt(t.dayOffset, t.projection.volumeMl.median))].join(' ');
  const acquiredLine = acquired.map((t) => pt(t.dayOffset, t.measurements.volumeMl)).join(' ');
  const selected = timepoints.find((t) => t.id === selectedId) ?? last;
  const nowX = x(last.dayOffset);
  const ticks = [0, top / 2, top];

  const description =
    `Tumour volume over time. Acquired: ${acquired.map((t) => `${t.label} ${fmtNum(t.measurements.volumeMl, 1)} mL`).join(', ')}. ` +
    `Simulated median with ${Math.round(coverage * 100)}% interval: ${simulated
      .map((t) => `${t.label} ${fmtNum(t.projection.volumeMl.median, 1)} mL (${fmtNum(t.projection.volumeMl.lower, 1)} to ${fmtNum(t.projection.volumeMl.upper, 1)})`)
      .join(', ')}.`;

  return (
    <svg viewBox={`0 0 ${W} 150`} width="100%" role="img" aria-label={description}>
      <defs>
        <pattern id={hatchId} width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="1.5" height="6" className="fill-sim" fillOpacity={0.55} />
        </pattern>
      </defs>

      <g className="fill-fg-subtle font-mono" fontSize="9">
        {ticks.map((t) => (
          <text key={t} x="0" y={y(t) + 3}>
            {t}
          </text>
        ))}
      </g>
      {ticks.map((t) => (
        <line key={t} x1="20" x2="290" y1={y(t)} y2={y(t)} className="stroke-border" />
      ))}

      <rect x={nowX} y="4" width={X1 + 10 - nowX} height={Y_BOTTOM - 4} className="fill-sim" fillOpacity={0.04} />
      <polygon points={band} fill={`url(#${hatchId})`} className="stroke-sim" strokeOpacity={0.5} />
      <polyline points={acquiredLine} fill="none" className="stroke-interp" strokeWidth={1.5} strokeDasharray="1.5 3" strokeLinecap="round" />
      <polyline points={median} fill="none" className="stroke-sim" strokeWidth={1.5} strokeDasharray="6 4" />
      <line x1={nowX} x2={nowX} y1="4" y2={Y_BOTTOM} className="stroke-fg-muted" />

      {acquired.map((t) => (
        <circle key={t.id} cx={x(t.dayOffset)} cy={y(t.measurements.volumeMl)} r="3.5" className="fill-acquired" />
      ))}
      {simulated.map((t) => {
        const cx = x(t.dayOffset);
        const cy = y(t.projection.volumeMl.median);
        return (
          <path key={t.id} d={`M${cx} ${cy - 4}L${cx + 4} ${cy}L${cx} ${cy + 4}L${cx - 4} ${cy}Z`} className="fill-surface-1 stroke-sim" strokeWidth={1.5} />
        );
      })}

      <line data-testid="chart-cursor" x1={x(selected.dayOffset)} x2={x(selected.dayOffset)} y1="4" y2={Y_BOTTOM} className="stroke-accent" strokeWidth={1.5} />

      <g className="font-mono" fontSize="9" textAnchor="middle">
        {timepoints.map((t) => (
          <text key={t.id} x={x(t.dayOffset)} y="136" className={t.kind === 'simulated' ? 'fill-sim-label' : 'fill-fg-muted'}>
            {t.label.replace(' d', '')}
          </text>
        ))}
      </g>
      <text x={(nowX + X1) / 2} y="148" fontSize="8" textAnchor="middle" letterSpacing="0.5" className="fill-sim-label font-mono">
        SIMULATED · {Math.round(coverage * 100)}% INTERVAL
      </text>
    </svg>
  );
}
