# Phase 7: Motion

Motion gives an app much of its feel. Coherence beats novelty: **one motion language** for the whole app. A springy sheet, a linear fade and a bouncy toast in the same app read as cheap even when users can't say why. Motion explains what happened (where something came from, where it went, what responded); if it explains nothing, remove it.

## 1. A motion language = 4 decisions

| Decision | Options |
|---|---|
| **Physics** | timing curves (easing) or springs. One family for the whole app. |
| **Vocabulary** | verbs allowed: fade, rise (fade + small translate), slide/push, scale/zoom, pop (scale with overshoot), morph (shared element, container transform), blur. 2 or 3 main verbs; the rest banned unless logged. |
| **Navigation** | one transition per navigation type: forward/back (hierarchy), lateral (tabs), modal (sheet, dialog). |
| **Tempo** | duration steps and overall speed. |

Built-in exceptions, never counted as breaking the language:
- Gestures (drag, swipe, sheets pulled by finger) always use springs, even in a curve system: they must inherit finger velocity and be interruptible [standard, Apple WWDC 2018].
- Opacity-only fades and progress indicators may use plain curves in a spring system.

## 2. Pick a preset

Six predefined languages in [MOTION-PRESETS.md](MOTION-PRESETS.md): **Calm, Fluid, Material, Snappy, Playful, Cinematic.**

1. Suggest the two closest presets from `PRODUCT.md` (table in MOTION-PRESETS.md), each with one line of why.
2. User picks one, or describes their own.
3. Customize by changing **one decision at a time** ("Calm, but sheets with springs"). Check each change against the language: if it breaks coherence (e.g. bouncy pop toast in Calm), say so; keep it only if the user wants it explicitly, and log it as an exception.
4. Fully custom: fill the same preset template field by field with the user.

Existing project (`extract`): detect the current language (springs vs timing count, most used verbs, current page transition), pick the closest preset, and harmonize toward it. Never switch physics family in an existing project unless asked.

## 3. Durations

**Does Fibonacci matter here? Little.** Durations differing by less than ~10-20% are hard to tell apart [measured, Grondin 2010]: 144 and 150ms feel identical. What matters:
- few steps (5 or 6), each ≥ ~1.25× the previous so they read as different speeds;
- the frequency rule below;
- consistency of use.

Fibonacci gives ~1.6× steps: clean and clearly distinct. That's its only merit. `init`: use the scale below. `extract`: anchor on existing values (EXTRACT.md).

| Token | ms | Use |
|---|---|---|
| `dur-instant` | 0 | repeated keyboard actions, things done hundreds of times a day |
| `dur-micro` | 89 | press feedback, toggle |
| `dur-short` | 144 | hover/focus fades, tooltips, checkbox |
| `dur-medium` | 233 | menus, dropdowns, popovers, tabs indicator, element enter |
| `dur-long` | 377 | modals, sheets, page transitions |
| `dur-expressive` | 610 | onboarding, celebrations, hero moments |
| `stagger` | 34 | delay between list items entering together |

Basis [measured]: ~100ms feels instant (Miller 1968; Card, Moran & Newell 1983); response < ~400ms keeps flow (Doherty 1982).

Rules:
- **Frequency rules.** More frequent = shorter. Used 100× a day: `dur-instant` to `dur-short`.
- **Exit faster than enter:** one step less.
- **Distance and size lengthen:** half-screen travel gets one step more than 8px.
- **Stagger max 5 to 8 items**; the rest enter together.
- Presets may shift tempo one step (Snappy faster, Cinematic slower). Same tokens, different mapping.

## 4. Easing and springs

**Curve systems:** exactly three curves, defined by the preset: `ease-enter` (decelerate), `ease-exit` (accelerate), `ease-move` (standard, between two visible places). Never ease-in for responses: it starts slow when the user is watching [craft, Kowalski].

**Spring systems:** two or three configs: `spring-default` (no bounce), `spring-gentle` (slower, no bounce), `spring-bouncy` (only if the preset allows bounce). Defined as duration + bounce:

| Platform | API |
|---|---|
| web (Motion) | `{ type: "spring", duration, bounce }` |
| React Native (Reanimated) | `withSpring(v, { duration, dampingRatio })`: dampingRatio 1 = no bounce, lower = more |
| SwiftUI | `.spring(duration:bounce:)` |
| Compose | `spring(dampingRatio, stiffness)` |

## 5. Choreography

Recipes come from the preset (MOTION-PRESETS.md fills them). Rules for every preset:
- **Navigation reads as space:** forward moves in, back reverses it exactly; lateral moves sideways or crossfades; modal comes from below or scales from its trigger.
- **Origin matters:** menus and popovers grow from their trigger (`transform-origin`), not center.
- **Distances from the space scale:** 3, 5, 8, 13px. Suggest direction; don't travel.
- **Scale never from 0.** 0.95 to 0.97 (Playful pop may start at 0.9).
- **One element leads.** In a transition, one thing moves with intent; the rest fade.
- **Press must be seen on a quick tap.** A tap lasts ~100ms, so a color-only change at `dur-micro` that reverts on release is invisible. Every preset presses with a visible change: scale 0.97-0.98 and/or a background step darker. Hold the pressed state at least `dur-micro` even if the finger lifts sooner, then release slower than the press. Keyboard Space/Enter presses too. Reduced motion: no scale, color step only [craft: Emil Kowalski, Apple highlight states].

## 6. Tokens and recipes

- Tokens: `dur-*`, `ease-*` or `spring-*`.
- Recipes (named in `IDENTITY.md`, exported in code as presets, never re-typed): `page-forward`, `page-back`, `page-lateral`, `modal-in`, `modal-out`, `sheet-in`, `sheet-out`, `scrim-in`, `scrim-out` (same timing as their surface, OVERLAYS.md §3), `element-enter`, `element-exit`, `list-enter`, `press`, `toast`.
- Code uses recipes (`motion.elementEnter`), not raw durations or curves. That keeps the language coherent as the app grows.

## 7. Performance

Animate only `transform` and `opacity` (`filter` with care). Never `width`, `height`, `top`, `margin`, and never change `font-weight`, `padding` or `border-width` between states: the control would move (STABILITY.md). Never `transition: all`. 60fps on the audience's weakest device. React Native: run on the UI thread (Reanimated worklets, `useNativeDriver: true`).

## 8. Reduced motion (mandatory)

- `prefers-reduced-motion` / iOS Reduce Motion / Android Remove animations: every recipe falls back to a short opacity fade (`dur-short`). No slide, scale, parallax, bounce. Keep color/opacity changes that aid understanding.
- Nothing flashes > 3 times per second (WCAG 2.3.1). Auto-moving > 5s can be paused (WCAG 2.2.2). Interaction animation can be disabled (WCAG 2.3.3, AAA).

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: var(--dur-short) !important;
    transition-duration: var(--dur-short) !important;
    transition-property: opacity, color, background-color, border-color !important;
  }
}
```

## Propose

Scroll mode and settings ([SCROLL.md](SCROLL.md)). Two suggested presets with why; chosen preset with customizations listed; duration and easing/spring tokens; recipe table; reduced-motion fallback. If a specimen page exists, show each recipe animated.

**Comparison preview** (two presets side by side):
- One control bar fires the same action in both at once; never two sets of buttons the user must sync by hand.
- One demo per recipe, in a real context. A recipe already inside another demo gets no button of its own (`list-enter` plays inside page change). A page change shows different content, or nothing seems to change.
- Press is a real button inside each stage, plus a "press" control that simulates a tap on both.
- A slow-motion ×4 toggle, and a line under each stage with the timings just played.
- Test in the browser before showing: every button produces a visible change in both stages. Vague effect from the user: `animation-vocabulary` gives the term. Spring/gesture detail: `apple-design`, `emil-design-eng`.
