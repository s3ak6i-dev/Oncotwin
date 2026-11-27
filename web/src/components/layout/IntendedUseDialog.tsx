import { useEffect, useRef } from 'react';
import { Button } from '../ui/Button';

/** Intended use and known limitations, reachable from the top-bar badge (SR-7). */
export function IntendedUseDialog({ open, onClose, limitations }: { open: boolean; onClose: () => void; limitations: string[] }) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (open && !el.open) el.showModal?.();
    if (!open && el.open) el.close?.();
  }, [open]);

  return (
    <dialog
      ref={ref}
      onClose={onClose}
      aria-labelledby="intended-use-title"
      className="m-auto max-w-[480px] rounded-panel border border-border-strong bg-surface-3 p-0 text-fg shadow-[0_8px_24px_rgb(0_0_0/0.5)] backdrop:bg-black/60"
    >
      <div className="flex flex-col gap-3 p-4">
        <h2 id="intended-use-title" className="m-0 text-md font-medium">
          Intended use
        </h2>
        <p className="m-0 text-fg-muted">
          OncoTwin is decision support for qualified clinicians. It does not diagnose or recommend treatment. Simulated
          content is always labelled and shown with its uncertainty.
        </p>
        <ul className="m-0 flex flex-col gap-1 pl-4 text-fg-muted">
          {limitations.map((l) => (
            <li key={l}>{l}</li>
          ))}
        </ul>
        <div className="flex justify-end">
          <Button variant="secondary" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </dialog>
  );
}
