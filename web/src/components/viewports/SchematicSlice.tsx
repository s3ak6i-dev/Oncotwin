import { useId } from 'react';
import { drawnVolume, type Timepoint } from '../../domain/types';
import { svgSafeId, tumourRadius, type OverlayState } from './overlays';

/*
 * PLACEHOLDER: schematic drawings stand in for MRI slices until the
 * Cornerstone3D viewport is wired to Orthanc. Geometry is illustrative only.
 */

export type SliceView = 'axial' | 'sagittal' | 'coronal';

interface SliceGeometry {
  title: string;
  chrome: string[];
  tissue: string[];
  gradient: { cx: string; cy: string; r: string };
  fgt: string[];
  nodes: [number, number, number][];
  tumour: [number, number];
}

const GEOMETRY: Record<SliceView, SliceGeometry> = {
  axial: {
    title: 'Axial MRI slice, schematic',
    chrome: ['M0 0H400V44H0Z', 'M0 44 Q200 72 400 44 V60 Q200 88 0 60 Z'],
    tissue: ['M36 62 C36 232 186 232 186 62 Z', 'M214 62 C214 232 364 232 364 62 Z'],
    gradient: { cx: '50%', cy: '35%', r: '70%' },
    fgt: [
      'M70 84 C58 150 108 182 150 142 C170 112 152 82 122 88 C102 92 90 72 70 84 Z',
      'M250 84 C238 150 288 182 330 142 C350 112 332 82 302 88 C282 92 270 72 250 84 Z',
    ],
    nodes: [
      [22, 70, 5],
      [14, 90, 4],
    ],
    tumour: [116, 136],
  },
  sagittal: {
    title: 'Sagittal MRI slice, schematic',
    chrome: ['M0 0H58V280H0Z', 'M58 0H72V280H58Z'],
    tissue: ['M72 38 C340 38 340 242 72 242 Z'],
    gradient: { cx: '30%', cy: '50%', r: '75%' },
    fgt: ['M92 82 C200 66 246 128 206 172 C168 204 104 192 94 150 Z'],
    nodes: [[86, 24, 5]],
    tumour: [196, 136],
  },
  coronal: {
    title: 'Coronal MRI slice, schematic',
    chrome: [],
    tissue: ['M200 30 C322 30 332 250 200 250 C68 250 78 30 200 30 Z'],
    gradient: { cx: '50%', cy: '45%', r: '60%' },
    fgt: ['M150 92 C220 60 282 122 252 170 C222 218 142 202 140 152 Z'],
    nodes: [
      [62, 60, 5],
      [50, 80, 4],
    ],
    tumour: [212, 132],
  },
};

interface Props {
  view: SliceView;
  timepoint: Timepoint;
  /** Latest acquired volume, drawn as a faint reference ring under a simulated tumour. */
  referenceVolumeMl: number;
  overlays: OverlayState;
}

export function SchematicSlice({ view, timepoint, referenceVolumeMl, overlays }: Props) {
  const g = GEOMETRY[view];
  const uid = svgSafeId(useId());
  const gradId = `g-${uid}`;
  const hatchId = `h-${uid}`;
  const [cx, cy] = g.tumour;
  const r = tumourRadius(drawnVolume(timepoint));
  const simulated = timepoint.kind === 'simulated';

  return (
    <svg viewBox="0 0 400 280" width="100%" height="100%" preserveAspectRatio="xMidYMid meet" role="img" aria-label={g.title}>
      <defs>
        <radialGradient id={gradId} cx={g.gradient.cx} cy={g.gradient.cy} r={g.gradient.r}>
          <stop offset="0" stopColor="#4a515b" />
          <stop offset="1" stopColor="#1a1d22" />
        </radialGradient>
        <pattern id={hatchId} width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <rect width="2" height="7" className="fill-sim" fillOpacity={0.5} />
        </pattern>
      </defs>

      {g.chrome.map((d, i) => (
        <path key={d} d={d} fill={i === 0 ? '#1e2227' : '#2a2f36'} />
      ))}
      {g.tissue.map((d) => (
        <path key={d} d={d} fill={`url(#${gradId})`} />
      ))}

      {overlays.fgt &&
        g.fgt.map((d) => (
          <path key={d} d={d} className="fill-fgt stroke-fgt" fillOpacity={0.18} strokeOpacity={0.8} strokeWidth={1.5} />
        ))}

      {overlays.nodes &&
        g.nodes.map(([x, y, nr]) => (
          <circle key={`${x}-${y}`} cx={x} cy={y} r={nr} className="fill-node stroke-node" fillOpacity={0.35} strokeWidth={1.5} />
        ))}

      {overlays.tumour && !simulated && (
        <circle cx={cx} cy={cy} r={r} className="fill-tumour stroke-tumour" fillOpacity={overlays.fillOpacity} strokeWidth={2} />
      )}
      {overlays.tumour && simulated && (
        <g data-testid="simulated-tumour">
          <circle cx={cx} cy={cy} r={tumourRadius(referenceVolumeMl)} fill="none" className="stroke-fg" strokeOpacity={0.55} strokeWidth={1} />
          <circle cx={cx} cy={cy} r={r} fill={`url(#${hatchId})`} className="stroke-sim" strokeWidth={2} strokeDasharray="6 4" />
        </g>
      )}
    </svg>
  );
}
