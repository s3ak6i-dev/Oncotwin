import { useId } from 'react';
import { drawnVolume, type Timepoint } from '../../domain/types';
import { svgSafeId, tumourRadius, type OverlayState } from './overlays';

/*
 * PLACEHOLDER for the VTK.js surface view. Acquired tumour = shaded solid;
 * simulated tumour = violet wireframe over the latest acquired outline.
 */

interface Props {
  timepoint: Timepoint;
  referenceVolumeMl: number;
  overlays: OverlayState;
}

export function Schematic3D({ timepoint, referenceVolumeMl, overlays }: Props) {
  const uid = svgSafeId(useId());
  const tumourGrad = `t-${uid}`;
  const nodeGrad = `n-${uid}`;
  const hatchId = `h-${uid}`;
  const r = Math.round(tumourRadius(drawnVolume(timepoint)) * 1.3);
  const refR = Math.round(tumourRadius(referenceVolumeMl) * 1.3);
  const simulated = timepoint.kind === 'simulated';

  return (
    <svg viewBox="0 0 400 280" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" role="img" aria-label="3D surface rendering of tumour and anatomy, schematic">
      <defs>
        <radialGradient id={tumourGrad} cx="38%" cy="35%" r="70%">
          <stop offset="0" stopColor="#ff8a80" />
          <stop offset="0.6" stopColor="#e5483d" />
          <stop offset="1" stopColor="#7a1e18" />
        </radialGradient>
        <radialGradient id={nodeGrad} cx="38%" cy="35%" r="70%">
          <stop offset="0" stopColor="#a7e3fb" />
          <stop offset="1" stopColor="#1e6e91" />
        </radialGradient>
        <pattern id={hatchId} width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="2" height="7" className="fill-sim" fillOpacity={0.4} />
        </pattern>
      </defs>

      <ellipse cx="200" cy="146" rx="150" ry="104" className="fill-fgt stroke-border-strong" fillOpacity={0.04} />
      <ellipse cx="200" cy="146" rx="150" ry="38" fill="none" className="stroke-border" />
      <ellipse cx="200" cy="146" rx="60" ry="104" fill="none" className="stroke-border" />

      {overlays.fgt && (
        <path
          d="M120 110 C140 70 260 80 270 130 C280 180 220 210 170 190 C130 175 108 140 120 110 Z"
          className="fill-fgt stroke-fgt"
          fillOpacity={0.14}
          strokeOpacity={0.55}
        />
      )}
      {overlays.nodes && (
        <>
          <circle cx="60" cy="58" r="8" fill={`url(#${nodeGrad})`} />
          <circle cx="44" cy="84" r="6" fill={`url(#${nodeGrad})`} />
        </>
      )}

      {overlays.tumour && !simulated && <circle cx="205" cy="140" r={r} fill={`url(#${tumourGrad})`} />}
      {overlays.tumour && simulated && (
        <g data-testid="simulated-tumour">
          <circle cx="205" cy="140" r={refR} fill="none" className="stroke-fg" strokeOpacity={0.45} />
          <circle cx="205" cy="140" r={r} fill={`url(#${hatchId})`} className="stroke-sim" strokeWidth={1.5} strokeDasharray="5 3" />
          <ellipse cx="205" cy="140" rx={r} ry={Math.round(r * 0.4)} fill="none" className="stroke-sim" strokeDasharray="3 3" />
          <ellipse cx="205" cy="140" rx={Math.round(r * 0.4)} ry={r} fill="none" className="stroke-sim" strokeDasharray="3 3" />
        </g>
      )}
    </svg>
  );
}
