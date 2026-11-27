import type { ReactNode } from 'react';

export function SectionTitle({ children, id }: { children: ReactNode; id?: string }) {
  return (
    <h2 id={id} className="caps m-0 text-fg-muted">
      {children}
    </h2>
  );
}
