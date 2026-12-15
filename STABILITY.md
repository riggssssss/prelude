# Stable layout: nothing moves under the finger

When the user operates a control, the control stays exactly where it was, and so do the titles, subtitles and everything above what the control changes. Only the content the control is about may change. A toggle that jumps, a title that re-wraps or a number that nudges its neighbor reads as broken, even if it works.

**Why.** People aim from memory: after the first use they reach for where a control was, not where it is (spatial memory, Fitts' law) [measured, Cockburn et al. 2007; Fitts 1954]. A shift right after a tap is the moment the eye checks the result, so it is the most visible shift there is. Core Web Vitals don't catch it: shifts within 500 ms of input are excluded from CLS (`hadRecentInput`) [standard, web.dev]. Meeting CLS is not proof; check it here.

## Rules

| # | Rule | How |
|---|---|---|
| 1 | **The pressed control never moves or resizes.** | Segments equal width, sized by the longest label (Apple HIG); selected state changes color, background or an indicator, never width. |
| 2 | **No weight change that changes width.** | Selected/hover/active keep the same `font-weight`. If the design needs bold for the selected state, reserve its width: stack a hidden bold copy in the same grid cell (`content: attr(data-label)`, `font-weight` bold, `visibility: hidden`, `height: 0`). Variable fonts: `font-variation-settings` with a width-stable axis only if the font has one (`GRAD`). |
| 3 | **Labels that swap keep their width.** | Sentar ↔ Deshacer, Seguir ↔ Siguiendo, loading: stack every label in one grid cell (`grid-area: 1/1`), show one. Or `min-width` from the longest label, in the longest translation (LOCALE.md). Spinner overlays the label; never replaces it with something narrower. |
| 4 | **Changing numbers keep their width.** | `font-variant-numeric: tabular-nums` on every number that changes (counters, totals, times, prices) [standard, OpenType `tnum`]. Text after a number: put the number in a fixed track (`min-width` in `ch` for the maximum digits) or in its own grid column, so "8" → "12" moves nothing. |
| 5 | **Conditional text reserves its space** near controls and headings. | A note, error or badge that appears or disappears with the state keeps its slot: `visibility: hidden` instead of unmounting, or a `min-height` slot, or placed where it pushes nothing (end of the list, inline, overlay). Form errors: reserve one line under fields that validate while typing; on submit, a push is expected. |
| 6 | **Controls align to the top of their row.** | `align-self: start`, never centered beside content whose height changes. Better: controls get their own row or a fixed-height header. |
| 7 | **Titles and subtitles don't depend on state they don't name.** | A screen title doesn't re-wrap when a filter changes. Title text that does change ("Comida" / "Cena") gets the longest one's width. |
| 8 | **Press and selection animate paint, not layout.** | `transform`, `opacity`, `color`, `background`, `box-shadow`, `outline` only (MOTION.md). Never `padding`, `margin`, `border-width`, `font-size`, `font-weight`, `height` on press, hover or select. Selected border: always-present transparent border, or `outline`/inset `box-shadow`. |
| 9 | **The page doesn't jump when its length changes.** | Web: `scrollbar-gutter: stable` on the scroll root, so a shorter list doesn't remove the scrollbar and slide a centered layout sideways. |
| 10 | **Loading keeps the final size.** | Skeletons and placeholders have the final dimensions; images and media declare `aspect-ratio` or `width`/`height`. |

The exception is the content the control is about: switching a tab replaces the panel, a filter changes the list. Even then the panel's top edge stays put, and scroll position is kept or reset on purpose.

## In specs

- `spec` (COMPONENT.md): every state lists what changes; size and position are never in that list for controls. Labels that swap name their longest version.
- `spec` (SCREEN.md): for each control on the screen, name what it changes and confirm nothing above that region depends on it.

## Check

```bash
python3 <skill>/scripts/check_shift.py http://localhost:5173 --width 390
python3 <skill>/scripts/check_shift.py http://localhost:5173 --width 1280
python3 <skill>/scripts/check_shift.py URL --click "Cena" --click "Sentar"   # buttons that are not toggles
```

It operates every tab, segmented control, radio, switch, checkbox and pressed-button, and reports every control, heading and list top above the content that moved or resized by more than 1px. Done: "Nothing moved" at both widths. A moved item is a finding of severity 3 (PLAN.md §7): the system looks broken on its most used controls. Elements that are meant to move can be marked `data-shift-ok`.
