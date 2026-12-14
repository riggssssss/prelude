# Scroll

Scroll is the motion people perform most. It belongs to the motion language (phase 7) and is a setting that can change later (`config scroll.mode`).

## 1. Mode

| Mode | When | How |
|---|---|---|
| `native` (default for apps and product UI) | dashboards, tools, mobile apps, forms, long reading | the platform's scroll; `scroll-behavior: smooth` only for anchor jumps, off under reduced motion |
| `smooth` (opt-in, web only) | portfolio, marketing, editorial, scroll storytelling, Cinematic or Fluid preset | Lenis (`lenis`, v1), on top of native scroll |

Native apps (iOS, Android, React Native, Flutter) always keep platform scroll: never emulate it. Smooth scroll that fights the user's wheel or trackpad feels like lag. Use it only when the product's feel asks for it, and tune it to feel light.

## 2. Settings (tokens in `tokens.json`, group `scroll`)

| Token | Default | Range and feel |
|---|---|---|
| `scroll-mode` | `native` | `native` · `smooth` |
| `scroll-lerp` | 0.1 | 0.07 soft and floaty · 0.1 balanced · 0.15 tight. Over 0.2 is barely smooth. Use lerp, not duration: it follows the input |
| `scroll-wheel-multiplier` | 1 | 0.8-1.2; never change touch speed |
| `scroll-sync-touch` | false | keep native touch momentum on phones (iOS before 16 is unstable with it) |
| `scroll-anchor-offset` | height of the sticky header | so anchor targets aren't hidden |

## 3. Setup (web, smooth mode)

```ts
// design/motion/scroll.ts: one instance, one RAF loop
import Lenis from 'lenis'
import 'lenis/dist/lenis.css'
import { scroll } from '../tokens'

export const lenis = new Lenis({
  lerp: scroll.lerp,
  wheelMultiplier: scroll.wheelMultiplier,
  syncTouch: scroll.syncTouch,
  anchors: { offset: -scroll.anchorOffset },
  allowNestedScroll: true,       // or data-lenis-prevent on each inner scroller
  autoRaf: true,                 // false when GSAP or Motion drive the frame
  // respectReducedMotion: true is the default: never turn it off
})
```

React / Next: `<ReactLenis root options={{ ... }} />` from `lenis/react`, once in the root layout; read it with `useLenis`.

One frame loop. With GSAP ScrollTrigger:
```ts
lenis.on('scroll', ScrollTrigger.update)
gsap.ticker.add((time) => lenis.raf(time * 1000))
gsap.ticker.lagSmoothing(0)
```
With Motion (React): `autoRaf: false`, then `frame.update((data) => lenis.raf(data.timestamp), true)` and `cancelFrame` on cleanup.

## 4. Rules

- **Reduced motion:** Lenis then tracks 1:1 and jumps instantly. Keep `respectReducedMotion` on.
- **Overlays:** call `lenis.stop()` when a modal or sheet opens and `lenis.start()` when it closes; mark the overlay's scroll area `data-lenis-prevent` (OVERLAYS.md).
- **Nested scrollers** (menus, code blocks, chat, tables): `allowNestedScroll: true`, or `data-lenis-prevent` on each when performance suffers.
- **Route change:** `lenis.scrollTo(0, { immediate: true })` (or `reset()`) before the new page paints; restore position on back.
- **Programmatic scroll** goes through `lenis.scrollTo(target, { offset })`, never `window.scrollTo`.
- **No CSS `scroll-snap`** with Lenis; use `lenis/snap` if snapping is needed.
- **Scroll-linked effects** (parallax, reveals, pinning) read Lenis' scroll, and follow the motion preset: parallax 10-20% on images only, reveals with `element-enter`. Nothing scroll-jacked: one wheel step never moves a whole section.
- **Known limits:** Safari caps at 60fps (30 in low power); wheel over iframes scrolls natively.

## 5. Test before shipping

Wheel, trackpad, keyboard (Space, Page Down, arrows, Home/End), touch on iOS and Android, anchor links under the sticky header, find in page, nested scrollers, open/close every overlay, back/forward restore, reduced motion on, Safari.
