# ProofLoop — Brand Assets

A white-first identity built on one idea: **one loop, one check.** The ring is the
verification loop; the blue check is proof that reality agrees. The system is
deliberately quiet — near-black ink, a single electric blue, generous space, and
hairline structure — so the product's evidence does the talking.

> This is a standalone brand system for decks, the Devpost page, the launch video,
> and social. It does not change the running app, whose UI is intentionally dark.

## Contents

```
brand/
├── tokens.json                     design tokens (colors, type, radii)
├── brand-board.svg                 the one-page identity reference
├── logo/
│   ├── proofloop-mark.svg          primary mark (transparent)
│   ├── proofloop-mark-mono.svg     single-colour ink mark
│   ├── proofloop-mark-reverse.svg  white / light-blue mark for dark surfaces
│   ├── proofloop-logo-horizontal.svg
│   ├── proofloop-logo-stacked.svg
│   ├── proofloop-wordmark.svg
│   ├── proofloop-app-icon.svg      white rounded tile
│   └── proofloop-favicon.svg       64px simplified mark
├── diagrams/
│   ├── 01-architecture.svg         layered system architecture
│   ├── 02-verification-pipeline.svg seven-step loop
│   ├── 03-failure-taxonomy.svg     six failure types + five verdicts
│   ├── 04-impact.svg               Policy Drift: 386 → 16, 95.8%
│   └── 05-claim-lifecycle.svg      raw trace → claim → artifact → verdict
├── social/
│   └── og-image.svg                1200 × 630 share card
└── exports/png/                    all PNG renders (2×)
```

The three wordmark files are **outlined to paths** — they render identically on
any machine, with no font dependency. The diagrams and board use a
`Segoe UI → Inter → Helvetica → Arial` stack and are intended to be exported, not
re-typeset.

## Palette

| Token | Hex | Use |
|---|---|---|
| Ink | `#0B1220` | Wordmark, headings, primary text |
| Blue | `#3A6FF7` | The check, links, active states |
| Verified | `#12A150` | PASS, resolved, improvement |
| Critical | `#E5484D` | FAIL, severity, missing artifacts |
| Amber | `#D99A00` | PARTIAL, caution |
| Mist | `#F5F7FA` | Card fills, rails, quiet panels |
| Paper | `#FFFFFF` | Primary canvas |
| Line | `#E5E9EF` | Hairline borders |

Blue is the only accent used at brand level. Status colours appear only where
they carry meaning; never decorate with them.

## Type

- Display — Segoe UI Variable Display / Segoe UI, 700, tight tracking (−1% to −2%).
- Interface — Segoe UI, 400–600, 12–20px.
- Mono — Consolas / Cascadia Code for claim IDs, verdict codes, and code.

## Logo rules

- Clear space: one mark-height on every side.
- Minimum size: 24px for the mark, 120px for the horizontal lockup, 160px for app icons.
- Use the reverse mark only on dark or photographic surfaces; the default system is white.
- Do not recolour, rotate, outline, add shadows, or place the blue check on a blue field.
- Keep the mark's gap: the check breaking the ring is the idea, not a defect.

## Exports

PNGs are rendered at 2× with headless Chrome:

```bash
python scripts/export_brand.py            # everything
python scripts/export_brand.py --only logo
python scripts/export_brand.py --only diagrams
```

Output is written to `brand/exports/png/`. Logos export with a transparent
background; diagrams and the OG card export on white.

The logo source text can be re-outlined after edits with:

```bash
python scripts/outline_brand_text.py
```

## Asset map for submissions

| Placement | Asset |
|---|---|
| Devpost thumbnail | `exports/png/proofloop-app-icon-512.png` |
| Devpost gallery | `exports/png/proofloop-logo-horizontal-1400.png`, diagrams 01–05 |
| Slide title | `exports/png/proofloop-logo-horizontal-2800.png` |
| Social / OG | `exports/png/proofloop-og-1200.png` |
| Video end card | `exports/png/proofloop-logo-stacked-1600.png` |
| Favicon | `exports/png/proofloop-favicon-64.png` |

## Files that are intentionally not here

No gradients, 3D renders, or stock photography, and no dark-mode identity beyond
the single reverse mark. The system is built to stay legible in a projector
room, a browser tab, and a grayscale printout.
