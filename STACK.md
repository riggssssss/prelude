# Phase 1b: Stack

The system lands in code: tokens need a format, the sheet needs a gesture library, springs need a motion engine. Plan the stack once the product is defined, before typography.

## When

- **No framework or scaffold** (empty repo, only docs): run this phase.
- **Existing code**: no questions. Detect the stack (`package.json`, lockfile, `app.json`, `Podfile`, `*.xcodeproj`, `build.gradle`, `pubspec.yaml`, config files), confirm it in one line and record it.

## Ask once

The stack is the user's decision, not yours. After `PRODUCT.md` is approved, ask in one round:
1. Plain static HTML/CSS, a framework they name, or your recommendation?
2. Deploy target or hard constraints (store apps, SEO, offline, existing backend, hosting)?
3. Team's language and experience (what they can maintain)?

Left to you: recommend from the table below, one line why per layer, one line of risk. Record it as `delegated: <choice> because <why>` so later work knows the choice was offered.

## What the system needs from the stack

| Layer | Why the system cares | Feeds |
|---|---|---|
| Framework | platform, rendering, SEO, native feel | everything |
| Styling | where tokens land: CSS vars, Tailwind theme, `tokens.ts`, SwiftUI, Compose, Flutter | `build_tokens.py --formats` |
| Behavior primitives | focus, keyboard, ARIA, portals, without imposing a look | ARCHITECTURE.md |
| Motion | springs, exit animations, gesture velocity, UI thread | phase 7 |
| Scroll (web) | native, or smooth with Lenis sharing the motion engine's frame loop | phase 7, SCROLL.md |
| Overlays | sheet with detents, drag, close threshold, scrim | phase 6, OVERLAYS.md |
| Icons | phase 4 family must ship for this platform | phase 4 |
| Fonts | loading, license for app/web, variable axes, fallback metrics | phase 2 |
| Strings (i18n) | catalogs, ICU plurals, locale formats, RTL; chosen with the framework even for one language | LOCALE.md |

## Starting points by surface

Verify maintenance and current major versions in docs or the registry before recommending; never quote versions from memory.

| Surface | Framework | Styling / tokens | Primitives | Motion | Sheet | Icons | Fonts |
|---|---|---|---|---|---|---|---|
| Web app (React) | Next.js, or Vite + React for SPA | CSS vars; Tailwind v4 `@theme` reading them, or CSS Modules | Radix, React Aria or Base UI | Motion | Vaul | Lucide, Phosphor | `next/font` or Fontsource |
| Content / marketing | Astro | CSS vars | native `<dialog>`, `popover` | CSS + View Transitions; Motion or GSAP for signature moments | Vaul in an island | SVG sprite or Lucide | self-hosted woff2 |
| Static, tiny | plain HTML/CSS | CSS vars | native `<dialog>`, `popover` | CSS transitions | `<dialog>` + own drag | inline SVG | self-hosted woff2 |
| Vue / Svelte | Nuxt / SvelteKit | CSS vars | Reka UI / Bits UI | Motion for Vue / Svelte transitions | vaul-vue / vaul-svelte | Lucide | Fontsource |
| iOS + Android, one codebase (JS) | Expo + Expo Router | `tokens.ts` + `StyleSheet` (or Unistyles) | platform + Gesture Handler | Reanimated | `@gorhom/bottom-sheet` | `expo-symbols` (iOS), Lucide | `expo-font` |
| iOS native | SwiftUI | `build_tokens --formats swift` | SwiftUI | native springs | `.sheet` + `presentationDetents` | SF Symbols | bundled, Dynamic Type |
| Android native | Jetpack Compose + Material 3 | `--formats kotlin` into `MaterialTheme` | Compose | Compose `spring()` | `ModalBottomSheet` | Material Symbols | bundled, `sp` |
| One codebase (Dart) | Flutter | `--formats dart`, `ThemeExtension` | Flutter | implicit animations, `SpringSimulation` | `DraggableScrollableSheet` | Material Symbols, Lucide | bundled |

## Rules

- Behavior from the platform or a proven library; look from our tokens. Never hand-roll focus traps or drag physics.
- One library per job: one motion engine, one icon family, one primitive set.
- No styled kit that brings its own look (Bootstrap, default MUI theme) unless the brief asks. shadcn/ui is copied code: allowed, but every value is re-pointed to our tokens or it reads generic (STYLES.md).
- Motion preset needs springs or gestures (Fluid, Playful, Material): the stack must have a spring engine on the UI thread.
- Fewer dependencies wins a tie.
- Prelude plans the stack; it scaffolds only if the user asks.

## Write

`## Stack` in `PRODUCT.md` (same heading `impeccable` uses):

```markdown
## Stack
Framework: Expo + Expo Router (user choice)
Tokens: tokens.ts via build_tokens --formats ts
Primitives: platform + react-native-gesture-handler
Motion: Reanimated
Overlays: @gorhom/bottom-sheet
Icons: Lucide (lucide-react-native)
Fonts: expo-font, <family> (license: <x>)
Deploy: App Store, Play Store
```

Done: every layer named or marked "open", the user approved it, and you know the `build_tokens` formats and which libraries phases 2, 4, 6, 7 and 8 target.
