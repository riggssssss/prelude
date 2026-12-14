# Motion presets

Six coherent motion languages. Pick one, change one decision at a time, log deviations. Durations are tokens from MOTION.md; tempo shifts the mapping.

## Suggest from PRODUCT.md

| Signal | Suggest |
|---|---|
| quiet expression, serious tone (health, finance, reading, B2B) | Calm |
| iOS-first or premium consumer, contemporary | Fluid |
| Android-first, systematic, productivity | Material |
| dense tool, keyboard-heavy, data, developer | Snappy |
| playful tone ≥ 4 (social, kids, fitness, games) | Playful |
| expressive + classic/editorial (media, luxury, portfolio, marketing) | Cinematic |

The direction chosen in phase 1 ([STYLES.md](STYLES.md)) names a preset: suggest it first. Then the next closest. The user decides.

## Calm

Feel: quiet, trustworthy, the UI steps back.
- Physics: curves. Gestures still spring.
- Verbs: fade, rise. Banned: zoom, pop, bounce.
- Easing: enter `cubic-bezier(0.23, 1, 0.32, 1)`, exit `cubic-bezier(0.55, 0, 1, 0.45)`, move `cubic-bezier(0.77, 0, 0.175, 1)`.
- Tempo: base.

| Recipe | Motion |
|---|---|
| page-forward / back | crossfade + rise 13px, `dur-long` / reverse `dur-medium` |
| page-lateral | crossfade `dur-medium` |
| modal-in / out | scrim fade + rise 21px `dur-long` / fade `dur-medium` |
| sheet | slide up, spring when dragged |
| element-enter / exit | fade + rise 8px `dur-medium` / fade `dur-short` |
| list-enter | element-enter + `stagger` |
| press | scale 0.98 + background one step darker, down `dur-micro`, back `dur-medium` |
| toast | fade + rise 8px `dur-long` |

## Fluid

Feel: physical, alive, iOS-native. Everything can be grabbed and reversed.
- Physics: springs. Opacity-only fades may use curves.
- Verbs: slide/push, scale, morph. Fade only as a companion.
- Springs: default 0.35s bounce 0; gentle 0.5s bounce 0; bouncy 0.4s bounce 0.15 (only for gesture release).
- Tempo: base.

| Recipe | Motion |
|---|---|
| page-forward / back | push from right with 30% parallax underneath / reverse, interactive edge swipe |
| page-lateral | crossfade `dur-short` |
| modal-in / out | sheet from bottom, spring-default; card behind scales to 0.95 |
| element-enter / exit | scale 0.96→1 + fade, spring-default / fade `dur-short` |
| open item to detail | morph (shared element) |
| list-enter | element-enter + `stagger` |
| press | scale 0.97, spring-default |
| toast | slide from top, spring-default |

## Material

Feel: precise, systematic, Android-native (Material 3 motion [standard]).
- Physics: curves.
- Verbs: shared axis (X, Y, Z), fade-through, container transform.
- Easing: emphasized `cubic-bezier(0.2, 0, 0, 1)`, emphasized decelerate `cubic-bezier(0.05, 0.7, 0.1, 1)` (enter), emphasized accelerate `cubic-bezier(0.3, 0, 0.8, 0.15)` (exit).
- Tempo: base.

| Recipe | Motion |
|---|---|
| page-forward / back | shared axis X: slide 30px + fade, `dur-long` |
| parent to child | shared axis Z: scale 0.92→1 + fade |
| page-lateral | fade-through: out `dur-short`, in `dur-medium` |
| open card to detail | container transform `dur-long` |
| modal-in / out | fade + scale 0.8→1 `dur-medium` / fade `dur-short` |
| element-enter / exit | fade + rise 8px `dur-medium` / fade `dur-short` |
| press | ripple or state layer `dur-short` |
| toast (snackbar) | rise from bottom `dur-medium` |

## Snappy

Feel: fast, out of the way. Motion only where it prevents confusion.
- Physics: curves. No bounce.
- Verbs: fade, tiny translate (3 to 5px). Banned: zoom, slide pages, pop, stagger > 3 items.
- Easing: enter `cubic-bezier(0.23, 1, 0.32, 1)`, exit `cubic-bezier(0.55, 0, 1, 0.45)`.
- Tempo: one step faster (medium uses `dur-short`, long uses `dur-medium`).

| Recipe | Motion |
|---|---|
| page-forward / back / lateral | instant, or crossfade `dur-short` |
| modal-in / out | fade + scale 0.98→1 `dur-short` / fade `dur-micro` |
| element-enter / exit | fade `dur-short` / instant |
| list-enter | none, or fade together |
| press | scale 0.97 + background one step darker, down `dur-micro`, back `dur-short` |
| toast | fade + rise 3px `dur-short` |

## Playful

Feel: energetic, toy-like, rewarding.
- Physics: springs with bounce.
- Verbs: pop, zoom in/out, slide, stagger.
- Springs: default 0.4s bounce 0.2; bouncy 0.5s bounce 0.3; calm 0.35s bounce 0 for repeated small UI.
- Tempo: base; celebrations `dur-expressive`.
- Never bounce on what repeats constantly (toggles, typing, scrolling): use the calm spring there.

| Recipe | Motion |
|---|---|
| page-forward / back | slide + scale 0.95→1, spring-default |
| page-lateral | slide sideways, spring-default |
| modal-in / out | pop 0.9→1, spring-bouncy / scale 0.95 + fade `dur-short` |
| element-enter / exit | pop 0.9→1 + fade, spring-default / fade `dur-short` |
| list-enter | pop + `stagger` 34 to 55 |
| press | scale 0.94, spring-bouncy on release |
| success | zoom-in burst, `dur-expressive` |
| toast | drop from top, spring-bouncy |

## Cinematic

Feel: slow, editorial, immersive. For Persuade and Experience surfaces, not tools.
- Physics: curves.
- Verbs: crossfade, slow zoom (1.05→1), blur-in, parallax, text stagger.
- Easing: in-out `cubic-bezier(0.77, 0, 0.175, 1)`, enter `cubic-bezier(0.23, 1, 0.32, 1)`.
- Tempo: one step slower.

| Recipe | Motion |
|---|---|
| page-forward / back | crossfade `dur-expressive` / `dur-long` |
| hero image | zoom 1.05→1 + fade `dur-expressive` |
| headline | fade + rise 13px, words or lines staggered |
| element-enter / exit | fade + blur 8px→0 + rise 8px `dur-long` / fade `dur-medium` |
| scroll sections | parallax 10 to 20% on images only |
| press | opacity 1→0.7 `dur-micro`, back `dur-short` |

Reduced motion applies to every preset (MOTION.md §8).
