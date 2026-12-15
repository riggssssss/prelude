# Phase 8: Deliver and activate

Two jobs: write the system, and make it **active** so every later build session respects it without anyone remembering.

## 1. Files

```
PRODUCT.md            phase 1
IDENTITY.md           system summary, entry point for people and agents
design/
  README.md           system usage guide (DOCUMENT.md)
  tokens/
    tokens.json       W3C Design Tokens format ($value, $type)
    tokens.dark.json  same semantic names, dark values
    tokens.css        web only
  decisions/          exceptions and non-obvious decisions from phases
  CHANGELOG.md        starts at 0.1.0
```

Rest of `design/` (foundations, components, patterns, voice) comes from `document`. Prose in the user's language; token names in English.

## 2. IDENTITY.md

Short: read before touching any UI. Values by token name; detail lives in `design/`.

```markdown
# Visual identity: <product>

Version 0.1.0 · <YYYY-MM-DD> · Product: PRODUCT.md
Tokens: <path(s), e.g. design/tokens/tokens.json or src/theme/tokens.ts>
Synced with: <short commit or "no git"> · <YYYY-MM-DD>

## Visual principles      3 to 5, from personality
## Typography             families, scale, role table (role, token, size per device, weight)
## Color                  hue and why; role table (role, token, light, dark); proportion; key rules
## Icons                  family, stroke, sizes per role, touch target
## Spacing and shape      scale variant, space tokens with roles, radii, borders, elevation
## Grid                   classes, max width, pattern per main screen, nav
## Motion                 durations, easings, choreography, reduced motion
## Settings               key | value | asked or default (CONFIG.md registry); change with `config`
## Exceptions             each off-rule value, reason, link to design/decisions/
## Open decisions
## Index                  links to design/README.md and every design/ page
```

## 3. Tokens in three tiers

[craft: Figma, Adobe Spectrum, W3C DTCG]

| Tier | Example | Used by |
|---|---|---|
| primitive | `blue-205-55-89`, `fib-13` | semantic tokens only |
| semantic | `color-text`, `space-item`, `radius-control`, `dur-short` | components and screens |
| component | `button-padding-x` | that component only, only if needed |

```json
{
  "primitive": {
    "color": {
      "blue-205-55-89": { "$type": "color", "$value": "#66AEE3", "$description": "HSB 205.5 55 89, averlo step 1" },
      "blue-205-89-55": { "$type": "color", "$value": "#0F578C", "$description": "HSB 205.5 89 55, averlo step 2" }
    },
    "fib": { "13": { "$type": "dimension", "$value": "13px" } }
  },
  "color": {
    "surface-accent": { "$type": "color", "$value": "{primitive.color.blue-205-55-89}" },
    "text":           { "$type": "color", "$value": "{primitive.color.blue-205-89-55}" },
    "action":         { "$type": "color", "$value": "{primitive.color.blue-205-89-55}" }
  },
  "space":  { "item": { "$type": "dimension", "$value": "{primitive.fib.13}" } },
  "font":   { "size": { "body": { "$type": "dimension", "$value": "16px" } } },
  "motion": {
    "dur-short": { "$type": "duration", "$value": "144ms" },
    "ease-enter": { "$type": "cubicBezier", "$value": [0.23, 1, 0.32, 1] }
  }
}
```

- Components never consume primitives: theme or rebrand remaps semantics only.
- `tokens.json` (+ `tokens.dark.json`) is the single source. Never hand-write platform files; generate them:

```bash
python3 scripts/build_tokens.py tokens.json --dark tokens.dark.json --out <dir> --formats <list>
```

| Platform | Format | Output |
|---|---|---|
| web | `css` | `tokens.css`: semantic vars, dark under `[data-theme="dark"]` and `prefers-color-scheme` |
| web (JS), React Native, Expo | `ts` | `tokens.ts`: `tokens` and `tokensDark` objects, numbers in dp/ms |
| iOS SwiftUI | `swift` | `Tokens.swift`: `Color`, `CGFloat`, `TimeInterval` |
| Android Compose | `kotlin` | `Tokens.kt`: `Color`, `dp`, `sp`, ms |
| Flutter | `dart` | `tokens.dart`: `Color`, `double`, `Duration`, `Cubic` |

- Existing project with its own token file (`extract`): keep its format; regenerate it from `tokens.json` only if the user agrees to make JSON the source.
- Type sizes per device for web: `scripts/type_scale.py --css`.

## 4. Activate in project

Add this block once: to `AGENTS.md` if it exists and `CLAUDE.md` imports it (`@AGENTS.md`), else to `CLAUDE.md` (create if missing) and, if `AGENTS.md` exists without being imported, to both. Block exists: replace only between markers. Show it to the user and confirm before writing. Keep it short: loaded every turn.

```markdown
<!-- prelude:start -->
## Visual identity
Before creating or changing any UI, read `IDENTITY.md`.
- Use only semantic tokens from <tokens path>. No hand-written color, size, space, radius, duration or easing. Missing token: propose it first.
- Icons: only <family>, sizes from `IDENTITY.md`.
- Small change to one value ("the green darker"): `python3 <skill>/scripts/quick_change.py <token> darker|lighter|<value>`, then a 2-3 line reply. No plan, no review.
- New component or screen: spec it first (`/prelude spec <name>`). Reuse `design/components/` before creating. Anything used twice becomes a global component (ui/ or patterns/); screens don't style; components have no outer margin.
- Operating a control moves nothing: no weight or size change between states, swapped labels keep their width, changing numbers use `tabular-nums`, conditional text reserves its space (skill `prelude`, STABILITY.md; check with its `scripts/check_shift.py <url>`).
- Touch has no hover: nothing only on hover (actions, info, menus reachable by tap and keyboard), hover styles inside `@media (hover: hover)`, every tappable element has a visible pressed state (skill `prelude`, TOUCH.md).
- Any language: every user-visible string from the message catalog (no literals, no concatenation, plurals via ICU or the platform), dates/numbers/money via the locale, start/end instead of left/right, no fixed widths on text (skill `prelude`, LOCALE.md).
- Overlays only through the global Sheet/Dialog/Menu/Toast (presentation per window class in `IDENTITY.md`).
- After building: `/prelude review`; it reports, asks what to fix, fixes at the source and verifies once. A hook flags hand-written values after each edit: replace them with the token it names.
- (Only once a plan exists, PLAN.md) UI work follows `design/plan.json`; log in `design/PROGRESS.md`. Session touching UI with open items: say the status line (`python3 <skill>/scripts/plan.py status`) and offer `/prelude next`; never start it unasked. Work outside the plan: add it with `plan.py add`.
- (Only once a library exists, LIBRARY.md) Import components from <library> first; anything new that repeats goes through `/prelude library add`.
- System changes: `design/CONTRIBUTING.md`, entry in `design/CHANGELOG.md`. After UI changes: `/prelude docs`.
<!-- prelude:end -->
```

## 5. Final check

Answer each with evidence (value, calculation, script output). Bare "yes" doesn't count.

1. Every semantic token in `IDENTITY.md` with role; every primitive has its rule in `$description`.
2. All text/bg and icon/bg pairs, light and dark, measured with `fibo_color.py --contrast`, AA.
3. Body ≥ 16px web (or justified exception); paragraphs line height ≥ 1.5; type table matches the surface (operate, read, persuade).
4. No control below platform touch target.
5. Every gap maps to a ladder token; inner < outer; nested radius = outer − padding; same role, same radius.
6. No meaning by color alone.
7. Reduced-motion variant exists.
8. Exceptions listed with decision in `design/decisions/`.
9. Block present in `CLAUDE.md` (and `AGENTS.md`), paths exist.
10. Existing code: `scripts/audit_tokens.py --tokens <tokens path> <src>` run, result summarized.

End: one line per phase, open decisions, next step `document`.
