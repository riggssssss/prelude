# Phase 6: Grid and structure

Decides where things live at each screen size. Last because margins and gutters come from the space scale.

**Start from the direction.** Read the chosen direction's row in [STYLES.md](STYLES.md) (`PRODUCT.md` → Visual Personality) and propose its defaults for this phase first; deviate only with a reason.

## 1. Window classes

Based on Material 3 window size classes [standard]; iOS equivalent: compact/regular size classes.

| Class | Width | Cols | Margin (pure / ×4) | Gutter (pure / ×4) |
|---|---|---|---|---|
| compact (phone) | < 600 | 4 | 21 / 20 | 13 / 12 |
| medium (tablet portrait, foldable) | 600-839 | 8 | 34 / 32 | 21 / 20 |
| expanded (tablet landscape, small desktop) | 840-1199 | 12 | 34 / 32 | 21 / 20 |
| large | 1200-1599 | 12 | 55 / 52 | 34 / 32 |
| extra-large | ≥ 1600 | 12 | 55 / 52 | 34 / 32 |

- 12 cols: divisible by 2, 3, 4, 6.
- Breakpoints are NOT Fibonacci: they follow real devices. Forcing them would be decoration.

## 2. Max width

- Reading content: limited by measure, ~65ch.
- App content: max content width (e.g. 1200 or 1440), margins grow outside. Dashboard may go full width; a form never.

## 3. Golden split

To divide space into two zones of different rank (nav/content, list/detail, content/side panel):
- Fibonacci columns: 13 → 5 + 8; 21 → 8 + 13. On 12: 5 + 7 or 4 + 8.
- Fixed + rest: sidebar 233 or 377px (Fibonacci), content takes the rest.

Proportion tool, not beauty guarantee: golden-rectangle preference studies are mixed [measured, Green 1995]. Use it for consistency.

## 4. Screen patterns (by task, not habit)

| Pattern | For | Compact | Expanded |
|---|---|---|---|
| list-detail | mail, messages, settings | one screen at a time | two panes, 5 + 7 |
| feed | equivalent browsable content | one column | card grid |
| supporting pane | main content + tools | bottom sheet | side panel 4 of 12 |
| dashboard | metrics, status | stacked by priority | block grid |
| focused flow | forms, payment, onboarding | one column | one centered column, limited width |

## 5. Navigation

| Class | Primary nav |
|---|---|
| compact | bottom bar (3 to 5 destinations) |
| medium | side rail |
| expanded+ | rail or permanent side panel |

- Hick-Hyman: decision time grows with log of options [measured]. Few primary entries; group the rest.
- Mobile: frequent actions in thumb reach (lower half).

## 6. Reading order

- Text-heavy pages scanned in F-pattern [measured, NN/g eye tracking]. Key content top-start (top-left, top-right in RTL).
- Squint test: blurred, primary, secondary and groups still visible in that order.
- DOM and focus order = visual order.
- Safe areas: notch, gesture bar; web `env(safe-area-inset-*)`.

## 7. Overlays

Presentation per window class, sheet behavior and scrim: [OVERLAYS.md](OVERLAYS.md). Decide here with the user (default: bottom sheet on phones, dialog on desktop).

## Propose

Class table (cols, margin, gutter), max width, pattern per main screen, nav per class. Box sketch of main screen, compact and expanded.
