import type { Timepoint } from '../../domain/types';
import type { OverlayState } from './overlays';
import { Viewport } from './Viewport';
import { SchematicSlice } from './SchematicSlice';
import { Schematic3D } from './Schematic3D';

interface Props {
  timepoint: Timepoint;
  referenceVolumeMl: number;
  overlays: OverlayState;
}

export function ViewportGrid({ timepoint, referenceVolumeMl, overlays }: Props) {
  const common = { timepoint, referenceVolumeMl, overlays };
  return (
    <main aria-label="Image viewports" className="grid min-h-0 grid-cols-2 grid-rows-2 gap-2 p-2">
      <Viewport label="Axial · DCE post-1" timepoint={timepoint} active bottomLeft="Slice 84/160" bottomRight="W 400 · L 200">
        <SchematicSlice view="axial" {...common} />
      </Viewport>
      <Viewport label="3D · surface" timepoint={timepoint} bottomLeft="Drag to rotate · scroll to zoom">
        <Schematic3D {...common} />
      </Viewport>
      <Viewport label="Sagittal · DCE post-1" timepoint={timepoint} bottomLeft="Slice 102/256" bottomRight="W 400 · L 200">
        <SchematicSlice view="sagittal" {...common} />
      </Viewport>
      <Viewport label="Coronal · DCE post-1" timepoint={timepoint} bottomLeft="Slice 61/128" bottomRight="W 400 · L 200">
        <SchematicSlice view="coronal" {...common} />
      </Viewport>
    </main>
  );
}
