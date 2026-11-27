# OncoTwin web client

React + TypeScript + Vite app for the clinician case view. See [docs/design-language.md](../docs/design-language.md) for the visual rules.

## Run

```sh
npm install
npm run dev        # http://localhost:5173
npm test           # unit + safety-invariant tests
npm run typecheck
npm run build
```

## Layout

```
src/
  domain/        types (acquired vs simulated), number formatting
  mock/          mock case data (replaced by the API later)
  styles/        design tokens as CSS variables (--ot-*)
  components/
    ui/          badges, status labels, buttons
    layout/      top bar, left rail, intended-use dialog
    viewports/   viewport frame + schematic placeholders
    inspector/   metrics, volume chart, projection card
    timeline/    timeline scrubber
```

## Design tokens

Tokens live in `src/styles/tokens.css` as `--ot-*` variables and are mapped to Tailwind utilities in `src/index.css`:

| Token (design doc) | Tailwind |
|---|---|
| `text-1` / `text-2` / `text-3` | `text-fg` / `text-fg-muted` / `text-fg-subtle` |
| `surface-1..3`, `canvas`, `viewport` | `bg-surface-1`, `bg-canvas`, `bg-viewport` |
| `accent`, `accent-strong`, `on-accent` | `text-accent`, `bg-accent-strong`, `text-on-accent` |
| provenance | `*-acquired`, `*-interp`, `*-sim`, utility `hatch-sim` |
| overlays | `fill-tumour`, `fill-fgt`, `fill-node` |

## Safety rules enforced in code

- `Timepoint` is a discriminated union (`acquired` | `simulated`); simulated values only exist as intervals (SR-2).
- `Viewport` always draws the violet edge and SIMULATED badge for simulated timepoints (SR-1).
- The pCR projection is withheld when `oodFlag` is set (SR-4).
- `App.test.tsx` covers each of these.

## Not yet real

- Viewports are **schematic placeholders**; Cornerstone3D (slices) and VTK.js (3D) come next.
- Layout switching, segmentation edit/approve and keyboard panel shortcuts are not wired.
