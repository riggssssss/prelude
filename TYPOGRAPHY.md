# Phase 2: Typography

Type is most of an app's surface. Define hierarchy before color: works in gray, works in color.

**Start from the direction.** Read the chosen direction's row in [STYLES.md](STYLES.md) (`PRODUCT.md` → Visual Personality) and propose its defaults for this phase first; deviate only with a reason.

## 1. Families

- One family usually enough. Second only for a job the first can't do (display voice, mono for data/code).
- From personality:

| Personality | Start from |
|---|---|
| geometric, technical | geometric or neutral grotesque sans |
| warm, legible small | humanist sans |
| classic, editorial | text or transitional serif |
| playful | display face for titles only, calm sans for body |
| data-heavy | family with tabular figures |

- Needs: generous x-height, tabular figures, required weights, variable font if possible, glyphs for every planned script or a named fallback stack (Noto); tall scripts get a line-height step up (LOCALE.md rule 8).
- Native: consider system font (SF Pro, Roboto). Wins Dynamic Type and performance, loses identity. User decides.

## 2. Scale: double-stranded 13/16 × φ

Pure φ scale (16, 26, 42, 68) jumps too far for apps. Double strand [craft, Tim Brown 2011]: two bases × same ratio, merged.

- 16 × φⁿ: 10 · 16 · 26 · 42 · 68
- 13 × φⁿ: 8 · 13 · 21 · 34 · 55 · 89 (Fibonacci)
- **Merged: 10 · 13 · 16 · 21 · 26 · 34 · 42 · 55 · 68 · 89**

Neighbor ratio alternates ~1.23 / ~1.31. One step ≈ ×1.27 (√φ).

## 3. Sizes per device

Generate, never compute by hand:

```bash
python3 scripts/type_scale.py                    # operate (default)
python3 scripts/type_scale.py --surface read     # or persuade
python3 scripts/type_scale.py --css              # fluid CSS vars with clamp()
```

**Pick the surface first**: operate (apps, tools), read (long reading), persuade (landing, portfolio; STYLES.md "Persuade/Experience"). It changes the role table more than any other knob. A product with several (app + marketing site) gets one table per surface, same scale.

**Operate** (apps, tools, dashboards; the default), medium density, size/line-height px:

| Role | Use | Mobile < 600 | Tablet 600-1199 | Desktop ≥ 1200 |
|---|---|---|---|---|
| caption | metadata, helper text | 13/16 | 13/16 | 13/16 |
| label | buttons, tabs, field labels | 16/21 | 16/21 | 16/21 |
| ui | single-line text: list rows, table cells, inputs, menus | 16/21 | 16/21 | 16/21 |
| body | paragraphs only | 16/26 | 16/26 | 16/26 |
| title-3 | item and card titles: `ui` size at 600 | 16/21 | 16/21 | 16/21 |
| title-2 | section titles | 21/26 | 21/26 | 21/26 |
| title-1 | screen title | 26/34 | 34/42 | 34/42 |
| display | key figures, empty-state hero | 34/42 | 42/55 | 42/55 |

Why: platform type systems for apps keep sizes close and separate by weight. Apple's item title (`headline`) is the body size in semibold, its largest screen title is 34; Material's `titleMedium` is 16 [standard, Apple HIG; Material 3]. A 21px name in every list row, or a 42px screen title, reads as a web page, not a tool. Hierarchy inside a row comes from weight, color and position; size steps are for the screen's structure.

**Read** (articles, docs) keeps bigger titles and running line height everywhere: caption 13/21, label 13/21 (16/26 from tablet), body 16/26, title-3 21/26, title-2 26/34, title-1 34/42 (42/55 desktop), display 42-68. **Persuade** (landing, portfolio): titles one step stronger, display up to 68/89.

- **Body and small titles never change with screen.** CSS reference pixel is defined by visual angle; phone held closer, device compensates [standard].
- **Big titles grow with width.** title-1 and display step up per class: width, not legibility (a 68px title wraps to 3 lines at 360px).
- Web: `clamp()` between 360 and 1440px, with a `rem` term so browser zoom still scales (WCAG 1.4.4). Pure `vw` breaks zoom.

### Platform standards

| Platform | Body | Min | Fit |
|---|---|---|---|
| web | 16px | 13 captions; 10 non-critical labels only | as is, in `rem` |
| iOS/iPadOS | 17pt Dynamic Type `body` | 11pt | `--base 17`: 11 · 13 · 17 · 21 · 28 · 34 · 45 · 55; honor Dynamic Type |
| Android | 16sp M3 `bodyLarge` | 11sp | as is, in `sp` |
| macOS | 13pt | 10pt | dense tool: `--body-step -1 --body-min 13` |
| Windows Fluent | 14px | 12px | like macOS, or 16 for consumer apps |

Dense desktop body < 16 = exception, log a decision.

### Resize without breaking proportion

User asks bigger / smaller / more contrast: move roles along the scale, never scale numbers by hand.

| Request | Command |
|---|---|
| everything bigger (older users, reading) | `--step 1` |
| stronger titles (marketing, expressive) | `--title-step 1` |
| more comfortable text, same titles | `--body-step 1` |
| more compact (tools, data) | `--density high` |
| more air and hierarchy | `--density low` |

After any change: fix role collisions the script warns about (weight or one more step); recheck measure; 5 to 6 roles max, not all 10 steps.

## 4. Line height: next step

[ours, derived from scale]
- Titles, display and single-line UI text (`ui`, `label`, operate `caption`): next step (16/21, 21/26, 26/34). Ratio ~1.23 to 1.31, like Apple's body 17/22 [standard].
- Running text (paragraphs; read-surface captions): two steps up (13/21, 16/26). Ratio ~1.6. WCAG 1.4.8 (AAA) asks ≥ 1.5 within paragraphs; 1.4.12 (AA) only asks that nothing breaks when the user sets 1.5, so tight UI lines must not clip or overlap at 1.5 [standard].
- A `ui` or caption line that wraps to 2+ lines in normal use is running text: give it two steps.
- 4-base grid project: round to nearest 4 (16/24), log it.
- Light on dark: slightly more line height and tracking, one weight up if face needs it (irradiation).

## 5. Weights

Max 3: 400 body, 500/600 emphasis and labels, 700 titles if needed. Neighbor roles differ ≥ 200 weight units, or by size. Don't use size and weight for the same jump if one suffices.

## 6. Tracking

Display ≥ 34: -1% to -2%. Body: 0. Small labels and small caps: +2% to +8%. Variable font with `opsz`: enable it.

## 7. Measure

Running text 45 to 75 characters, ~66 ideal [craft, Bringhurst]. ~55 cpl easiest on screen; ~100 cpl read faster, same comprehension [measured, Dyson & Kipping 1998]. `max-width: 65ch`.

## Propose

Table: role, family, size per device, line height, weight, tracking, rule per value. Show hierarchy with real product copy, no lorem ipsum.
