export interface OverlayState {
  tumour: boolean;
  fgt: boolean;
  nodes: boolean;
  /** Fill opacity for segmentation overlays, 0–1. */
  fillOpacity: number;
}

export const defaultOverlays: OverlayState = { tumour: true, fgt: true, nodes: true, fillOpacity: 0.35 };

/** Schematic radius for a tumour volume. Placeholder until real masks are rendered. */
export const tumourRadius = (volumeMl: number) => Math.round(10 + volumeMl * 1.6);

/** React's useId output contains characters that break `url(#id)` references. */
export const svgSafeId = (id: string) => id.replace(/[^a-zA-Z0-9_-]/g, '');
