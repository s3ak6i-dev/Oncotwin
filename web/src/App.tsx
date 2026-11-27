import { useState } from 'react';
import { isAcquired, type CaseData } from './domain/types';
import { mockCase } from './mock/case';
import { TopBar } from './components/layout/TopBar';
import { LeftRail } from './components/layout/LeftRail';
import { IntendedUseDialog } from './components/layout/IntendedUseDialog';
import { ViewportGrid } from './components/viewports/ViewportGrid';
import { defaultOverlays, type OverlayState } from './components/viewports/overlays';
import { Inspector } from './components/inspector/Inspector';
import { Timeline } from './components/timeline/Timeline';

export function App({ data = mockCase }: { data?: CaseData }) {
  const acquired = data.timepoints.filter(isAcquired);
  const latest = acquired.at(-1);
  const [selectedId, setSelectedId] = useState(latest?.id ?? data.timepoints[0]?.id ?? '');
  const [overlays, setOverlays] = useState<OverlayState>(defaultOverlays);
  const [intendedUseOpen, setIntendedUseOpen] = useState(false);

  const selected = data.timepoints.find((t) => t.id === selectedId) ?? data.timepoints[0];
  if (!selected || !latest) {
    return <p className="p-4 text-fg-muted">No imaging studies for this patient yet.</p>;
  }

  return (
    <div className="grid h-full min-h-[760px] min-w-[1280px] grid-cols-[240px_minmax(0,1fr)_320px] grid-rows-[40px_minmax(0,1fr)_auto]">
      <TopBar data={data} onOpenIntendedUse={() => setIntendedUseOpen(true)} />
      <LeftRail data={data} selected={selected} onSelect={setSelectedId} overlays={overlays} onOverlaysChange={setOverlays} />
      <ViewportGrid timepoint={selected} referenceVolumeMl={latest.measurements.volumeMl} overlays={overlays} />
      <Inspector data={data} selected={selected} />
      <Timeline timepoints={data.timepoints} selectedId={selected.id} onSelect={setSelectedId} />
      <IntendedUseDialog open={intendedUseOpen} onClose={() => setIntendedUseOpen(false)} limitations={data.projection.limitations} />
    </div>
  );
}
