# OncoTwin — Design Language

| | |
|---|---|
| **Version** | 0.1 (draft) |
| **Date** | 2026-11-27 |
| **Applies to** | Clinician web client (PRD FR-4xx, SR-1, SR-2, SR-7; TRD §10) |

**Direction:** dark-first · precision instrument · teal accent · compact density.

The interface should feel like calibrated scientific equipment: quiet, exact, trustworthy. The images and the data are the brightest things on screen; the chrome around them recedes.

---

## 1. Principles

1. **The image is the hero.** UI chrome stays low-contrast and neutral so that it never competes with the pixels being read.
2. **Real and simulated never look alike** (SR-1). Every visual channel reinforces the difference: line style, fill, label *and* colour. Colour alone is never the only cue.
3. **No number without context.** Each value carries units, its source (acquired, interpolated or simulated) and, for projections, an interval (SR-2).
4. **Show provenance quietly but always.** Model version, input timepoints and status are one glance away and never hidden (FR-304, FR-505).
5. **Calm by default, loud only for safety.** Saturated colour is reserved for overlays, alerts and the simulated state.
6. **Keyboard first.** Every action a radiologist repeats has a shortcut, and every control is reachable without a mouse.

## 2. Colour

All pairs below were checked against WCAG 2.x contrast. Ratios are listed against `surface-1` (the default panel background).

### 2.1 Neutrals (UI chrome)

| Token | Hex | Use | Contrast on surface-1 |
|---|---|---|---|
| `canvas` | `#0A0D12` | App background, behind panels | — |
| `viewport` | `#000000` | Image viewports (true black) | — |
| `surface-1` | `#11161D` | Panels, sidebars | — |
| `surface-2` | `#171D26` | Cards, inputs, hovered rows | — |
| `surface-3` | `#1E2530` | Popovers, menus, selected rows | — |
| `border` | `#2A3442` | Dividers, panel edges (decorative) | 1.4 |
| `border-strong` | `#3A4656` | Input outlines, focusable edges | 1.9 |
| `text-1` | `#E6EAF0` | Primary text, values | 15.0 |
| `text-2` | `#9AA6B5` | Labels, secondary text | 7.3 |
| `text-3` | `#7F8B9B` | Hints, timestamps, disabled-ish | 5.3 (4.45 on surface-3: don't use there) |

Elevation is shown by **stepping surfaces**, not by shadows. Shadows are used only on floating menus (`0 8px 24px rgb(0 0 0 / 0.5)`).

### 2.2 Accent (brand and primary actions)

| Token | Hex | Use |
|---|---|---|
| `accent` | `#2DD4BF` | Focus rings, active tab and tool, links, selection (9.8:1) |
| `accent-strong` | `#14B8A6` | Primary button fill |
| `on-accent` | `#04201C` | Text on accent fills (6.9:1 on `accent-strong`) |
| `accent-subtle` | `#2DD4BF` at 12% | Selected-row tint, active-tool background |

There is one primary action per view at most. Teal is never used to encode data.

### 2.3 Status

Status is always **icon + text**, never colour alone.

| Token | Hex | Meaning |
|---|---|---|
| `ok` | `#4ADE80` | QC passed, processing complete |
| `warn` | `#FBBF24` | Low-confidence result, out-of-distribution warning (SR-4) |
| `danger` | `#F87171` | QC failed, error, projection suppressed |
| `info` | `#60A5FA` | Neutral notices, processing in progress |

### 2.4 Data provenance: the core of the system

This is OncoTwin's most important visual rule.

| State | Colour | Line | Marker | Area / 3D | Label |
|---|---|---|---|---|---|
| **Acquired** (real scan) | `text-1` `#E6EAF0` | Solid, 1.5px | Filled circle | Solid fill / opaque mesh | none needed (default) |
| **Interpolated** (between real scans) | `#94A3B8` | Dotted, 1.5px | none | 50% opacity mesh | `INTERPOLATED` |
| **Simulated** (projection) | `sim` `#A78BFA` | Dashed 6/4, 1.5px | Hollow diamond | Hatched band (45°) / wireframe + translucent mesh | `SIMULATED · model vX.Y` |

Rules:
- A simulated value is **always** drawn with its uncertainty band. The median line is never drawn without one.
- While the timeline cursor is in the simulated zone, every viewport shows a persistent violet top-edge bar and a `SIMULATED` badge, and the 3D mesh switches to the wireframe style.
- The "now" marker (the latest real scan) is a vertical solid line labelled `Latest scan · <date>`.
- Out-of-distribution projections render in `warn` with a striped badge. Suppressed projections show an empty zone with the reason, never a faded curve.

### 2.5 Anatomy overlays (inside viewports)

| Structure | Hex | Default opacity (fill / outline) |
|---|---|---|
| Tumour | `#FF5A4E` | 35% / 100% |
| Fibroglandular tissue | `#E8B04A` | 20% / 80% |
| Axillary nodes | `#4FC3F7` | 35% / 100% |
| Clinician-edited region | same hue + 2px white outline | indicates an edited version |

Overlays are user-toggleable and their opacity is adjustable. Outline-only mode is available for reading the underlying signal.

## 3. Typography

| Role | Typeface | Notes |
|---|---|---|
| UI text | **IBM Plex Sans** | Open-licensed (OFL); engineered, neutral, legible at small sizes |
| Numbers, IDs, measurements | **IBM Plex Mono** | Tabular alignment; used for every quantitative value |

Scale (compact, base 13px):

| Token | Size / line height | Weight | Use |
|---|---|---|---|
| `text-xs` | 11 / 16 | 500 | Badges, axis ticks, overlay labels (uppercase, +0.04em tracking) |
| `text-sm` | 12 / 16 | 400 | Secondary labels, table cells |
| `text-base` | 13 / 20 | 400 | Default UI text |
| `text-md` | 15 / 22 | 500 | Panel titles |
| `text-lg` | 18 / 24 | 600 | Page and patient headers |
| `text-metric` | 22 / 28 Mono | 500 | Headline metric (e.g. tumour volume) |

### Number formatting
- Always show units: `12.4 mL`, `23 mm`, `Δ −38%`.
- Fixed precision per metric: volume to 1 decimal, diameter as an integer in mm, percentages as integers, probability to 2 decimals.
- Intervals: `0.62 (0.48–0.75)`, with the interval in `text-2`.
- Dates are ISO style (`2026-11-27`), plus a relative label on the timeline (`Cycle 3 · day 42`).

## 4. Space, shape and lines

- **Grid:** 4px base. Common steps are 4, 8, 12, 16, 24.
- **Radius:** 3px for controls and inputs, 6px for panels and cards, 999px for badges only. Small radii suit the instrument feel.
- **Borders:** 1px everywhere. Focus ring is 2px `accent` with a 1px offset, and it is always visible on keyboard focus.
- **Control heights:** 28px default, 24px dense toolbars, 32px primary buttons.
- **Icons:** Lucide, 16px, 1.5px stroke, colour `text-2` (turns `accent` when active).

## 5. Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│ Top bar 40px: logo · patient P-0142 · study status · RESEARCH USE ONLY│
├────────────┬───────────────────────────────────────────┬─────────────┤
│ Left rail  │  Viewport grid (black)                    │ Inspector   │
│ 240px      │  ┌──────────┬──────────┐                  │ 320px       │
│ Studies    │  │ Axial    │ 3D       │                  │ Metrics     │
│ Structures │  ├──────────┼──────────┤                  │ Provenance  │
│ Layers     │  │ Sagittal │ Coronal  │                  │ Projection  │
│            │  └──────────┴──────────┘                  │             │
├────────────┴───────────────────────────────────────────┴─────────────┤
│ Timeline 112px: ●━━━━●━━━━●┄┄┄┄┄┄┊┊┊┊┊ hatched SIMULATED zone ┊┊┊┊   │
│                 T0   T1   T2   ▲ latest scan          +84 days        │
└──────────────────────────────────────────────────────────────────────┘
```

- Side panels are collapsible (`[` and `]`), and the viewport grid takes the freed space.
- The timeline is always visible. It is the product's signature control.
- Viewport layouts: 1×1, 2×2 (default), 1+3, and a side-by-side compare mode (FR-403).
- Minimum supported viewport is 1440×900. Below 1280px wide, the inspector becomes an overlay drawer.

## 6. Key components

| Component | Notes |
|---|---|
| **Timeline scrubber** | Three segment styles (solid, dotted, hatched). Arrow keys step between real scans; Shift+arrow moves by day. The cursor readout shows the date, the state label and the volume. |
| **Metric chart** | Plex Mono axes; acquired points are filled, the simulated band is hatched; the "now" line is solid. |
| **Provenance chip** | `model seg-0.3.1 · inputs T0,T2 · 2026-11-27`; clicking opens full details (SR-8). |
| **Confidence indicator** | A 3-step meter (high/medium/low) with icon + text. Low confidence uses `warn` (FR-205). |
| **Intended-use banner** | A persistent top-bar badge (`RESEARCH USE ONLY` in R0/R1) that links to the intended-use and limitations screen (SR-7). |
| **Viewport overlay text** | `text-xs` uppercase, `text-2`, in the corners (series, slice, W/L), like standard radiology viewers. |

## 7. Motion

- Durations are 120ms (hover, press) and 160ms (panels, menus), with standard ease-out. Nothing bounces or springs.
- Timeline scrubbing is immediate; we never animate between real timepoints in a way that could look like data.
- Honour `prefers-reduced-motion`: disable all non-essential transitions.

## 8. Voice and language

- Plain, clinical and specific. "Projected tumour volume", not "predicted outcome"; "may", not "will".
- Never imperative about treatment (SR-3): we say "Projection under Regimen A", never "Recommended".
- Errors explain what happened and what to do: "QC failed: no post-contrast series found. Import the missing series or mark the study unusable."
- Abbreviations (pCR, FTV, RCB) get tooltips that expand them.

## 9. Implementation notes

- Tokens live as CSS custom properties (`--ot-surface-1`, ...) in `web/src/styles/tokens.css` and are mapped into the Tailwind theme (text tokens become `fg`, `fg-muted`, `fg-subtle`; see `web/README.md`). Components are built on Radix primitives (shadcn/ui pattern) and restyled to these tokens.
- Cornerstone3D and VTK.js overlay colours read from the same tokens, so a theme change reaches the viewports too.
- A light theme for tumour-board projection and PDF export is planned later; tokens are named by role, not by colour, so it can be added without renaming anything.
- A visual regression test confirms that simulated content always renders with its label and hatch (TRD §13).
