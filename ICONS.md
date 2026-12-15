# Phase 4: Icons

Icons are type without letters: share weight, rhythm and size with adjacent text.

**Start from the direction.** Read the chosen direction's row in [STYLES.md](STYLES.md) (`PRODUCT.md` → Visual Personality) and propose its defaults for this phase first; deviate only with a reason.

## 1. Style (once, whole product)

| Attribute | Options | From personality |
|---|---|---|
| type | outline, filled, duotone | outline for calm UI; filled for expressive or active state |
| caps | round, square | organic: round; geometric: square |
| corners | stroke radius or sharp | match component radius, scaled |
| perspective | front, flat | almost always front |
| detail | minimal, medium | dense: minimal |

- One family. Mixing Lucide and Material Symbols shows. Missing icon: draw it on the family grid.
- Convention (Material, iOS): outline at rest, filled when selected. Second channel besides color.

## 2. Grid

- Draw on 24 × 24, live area 20 × 20 (2 padding) [standard: Material, Lucide].
- Keyline shapes for equal visual weight: circle 20, square 18, rectangles 20 × 16 / 16 × 20. Square looks bigger than same-width circle.
- Integer or half-pixel coordinates by stroke, for crisp 1×.

## 3. Stroke

- Stroke/size 1/12 (2 on 24) ≈ regular text. 1.5 on 24 ≈ light.
- Match adjacent text weight [standard: SF Symbols, 9 weights matching SF Pro]. Body 400: stroke 1.5 to 2. Labels 600: 2 to 2.5.
- Keep stroke optically constant across sizes. Scaled 2-on-24 at 16 = 1.33, looks weak. Use family axes (Material `wght`, `GRAD`, `opsz`) or fixed px stroke (`vector-effect: non-scaling-stroke`, Lucide `absoluteStrokeWidth`).

## 4. Sizes tied to type

Icon = companion text line height, or one step less. Aligns on the same line without pushing it.

| Text | Icon | Use |
|---|---|---|
| 13/21 | 16 | captions, chips, dense tables |
| 16/26 | 20 | body, inputs, lists |
| 16/26 in button/bar | 24 | navigation, primary actions |
| 21/26, titles | 24 to 32 | headers |
| illustrative | 34 · 55 · 89 | empty states, onboarding |

Functional sizes (16, 20, 24, 32) are NOT Fibonacci: grid multiples so icons land on whole pixels. Illustrative sizes are Fibonacci (pixel fit irrelevant). Deliberate exception: log it.

## 5. Touch target

Icon can be small; its hit area can't.

| Standard | Min |
|---|---|
| Apple HIG | 44 × 44pt |
| Material 3 | 48 × 48dp |
| WCAG 2.2 2.5.8 (AA) | 24 × 24px or equivalent spacing |
| WCAG 2.2 2.5.5 (AAA) | 44 × 44px |

Basis: Fitts's law (1954) [measured]; ~9.2mm min for thumb taps (Parhi, Karlson & Bederson 2006) [measured] ≈ 44 to 48pt.

## 6. Labels

- Icon alone only for universal meanings (search, close, menu, home). Unlabeled icons get misread [measured, NN/g].
- Interactive icon without visible text: accessible name (`aria-label`, `accessibilityLabel`).
- Informative icons (status, error): 3:1 contrast (WCAG 1.4.11).
- Right-to-left: directional icons (back, forward, chevrons, arrows, undo) are marked "mirrors"; media controls, clocks, checkmarks and logos never mirror (LOCALE.md rule 7).

## Propose

Family or own spec, sizes per role, stroke per size, states (rest, hover, active, selected, disabled), touch target. Show icons next to real text at each size.
