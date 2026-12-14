# Phase 3: Color

Color in apps is hierarchy and meaning before decoration. Build roles, not a bag of swatches.

**Start from the direction.** Read the chosen direction's row in [STYLES.md](STYLES.md) (`PRODUCT.md` → Visual Personality) and propose its defaults for this phase first; deviate only with a reason.

## 1. Hue

One hand-picked number: primary hue H. From, in order: brand color in `PRODUCT.md`; product meaning and temperature; differentiation from direct competitors. Everything else comes from formulas.

## 2. Fibonacci color formula

Fibonacci < 100: 1 · 2 · 3 · 5 · 8 · 13 · 21 · 34 · 55 · 89. Used as HSB saturation (S) and brightness (B).

| Role | H | S | B | Source |
|---|---|---|---|---|
| primary | H | 55 | 89 | averlo.co step 1: two largest Fibonacci < 100, smaller to S |
| text | H | 89 | 55 | averlo.co step 2: same pair flipped |
| background | H | 3 | 97 (89+8) | **ours** |
| accent | H + 137.5° | 55 | 89 | **ours**: golden angle 360°/φ², max hue separation |
| accent-analog | H + 34° | 55 | 89 | **ours**: calm alternative |
| accent-text | H + 137.5° | 89 | 55 | **ours**: flipped accent |

averlo steps 3-4 are paywalled, not read. Background and accent are ours; replace if the original is obtained.

Why it holds: primary and text share hue and numbers, so text looks chosen, not generic black. Primary at S 55 because large areas look lighter and more saturated than small swatches [measured, Xiao et al. 2010/2012].

```bash
python3 scripts/fibo_color.py <hue>          # palette + contrast table
python3 scripts/fibo_color.py <hue> --json   # for tokens
python3 scripts/fibo_color.py --contrast '#0F578C' '#F0F4F7'
```

### Limits the script exposes

- **HSB is not perceptual.** Same S/B gives different lightness per hue: yellows and cyans light, blues and violets dark. Hue 205.5°: text on background 6.87:1. Hue 30°: 5.96:1, accent-text 3.82:1 (fails body text).
- **No white text on primary.** S 55 B 89: white on primary ~2.4:1. Buttons use role `action` (= text value, S 89 B 55, ~7.6:1 with white). Primary is for surfaces, illustration, selected states.
- Pair fails: lower B along Fibonacci (89, 55, 34) or raise S, remeasure, log exception.

## 3. Neutral ramp

[ours] OKLCH (perceptual, Ottosson 2020), tinted with primary's OKLCH hue, chroma 0.012.
- Light: L = 100 − F: 99 · 98 · 97 · 95 · 92 · 87 · 79 · 66 · 45 · 11. Fine steps near white where surfaces live.
- Dark: L = 13 + F: 14 · 15 · 16 · 18 · 21 · 26 · 34 · 47 · 68, text at L 97. Fine steps near dark surface where elevation lives.

| Role | Light | Dark |
|---|---|---|
| surface | n-99 | n-14 |
| surface-raised | n-97 | n-18 |
| surface-sunken, hover | n-95 | n-21 |
| border-subtle | n-92 | n-26 |
| border-strong | n-87 | n-34 |
| text-disabled | n-66 | n-47 |
| text-secondary | n-45 | n-68 |
| text-primary | n-11 or `text` | n-97 |

Secondary text must pass 4.5:1 on every surface it appears on.

## 4. Proportion

60/30/10 is interior-design heuristic [craft]. Fibonacci version summing to 100 [ours]: **55 / 34 / 8 / 3** = surfaces / text and structure / primary / accent. Dense tool: primary 3, no accent. Scarcity gives accent force.

## 5. Palette types

| Type | Build | When |
|---|---|---|
| monochrome | one hue, vary S/B | tools, max calm |
| analogous | ±34° | warmth, coherence |
| complementary | H + 180° | strong contrast, sparingly |
| split-complementary | H + 150°, H + 210° | contrast, less tension |
| triadic | H, +120°, +240° | playful, illustration |
| golden | H + 137.5° | our default accent |

Evidence: pairs with similar hue and high lightness contrast are preferred and judged harmonious [measured, Schloss & Palmer 2011]. Wheel harmonies (triadic, tetradic) are tradition (Itten) [craft]. For apps: monochrome or analogous base + one contrasting accent.

## 6. Semantic

success, warning, error, info. Keep convention unless strong brand reason. Formula [ours]: conventional hue (success 145°, warning 40°, error 5°, info 210°), S 8 B 97 for soft backgrounds, S 89 B 55 for text and icons. The script outputs and measures them, stepping B down (55, 34) when a hue fails 4.5:1 on its soft background.

Color never the only signal (WCAG 1.4.1). Add icon, text or shape. ~8% of men, ~0.5% of women (N. European ancestry) have CVD; red/green most common [measured].

## 7. Dark mode

Not an inversion. Dark ramp surfaces, never pure #000 page background. Elevation = lighter surface, not shadow. Primary/accent drop S one Fibonacci step (55 to 34): the script outputs `primary-dark`, `action-dark` (dark text on it), `accent-dark`, and measures dark pairs (text, secondary text, action) on dark surfaces.

## 8. Contrast minimums (WCAG 2.2 AA)

| Content | Ratio |
|---|---|
| body text | 4.5:1 |
| large text (≥ 24px, or ≥ 18.66px bold) | 3:1 |
| icons, control borders, focus (1.4.11) | 3:1 |

APCA (WCAG 3 draft) predicts real legibility better, esp. dark mode. Second opinion, not requirement.

## Propose

Hue and why, role table with light and dark hex, script contrast table, exceptions. Apply to one real product screen.
