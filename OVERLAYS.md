# Overlays and surfaces

Every layer that appears over content (dialog, sheet, menu, drawer, toast) is **one global system**, not a per-screen decision. One API, adaptive presentation per window class, shared tokens and motion. Defined in phase 6 with the grid; motion from phase 7.

## 1. Presentation per window class

| Overlay type | Compact (phone) | Medium (tablet) | Expanded (desktop) |
|---|---|---|---|
| Task or content (edit, filters, details, share) | **bottom sheet** | sheet or centered dialog | centered dialog |
| Decision (confirm, destructive) | bottom sheet with two actions | centered dialog | centered dialog |
| Menu / options | action sheet (bottom) | popover anchored to trigger | popover / dropdown |
| Secondary navigation, long details | full-height sheet | side panel | side panel (drawer) |
| Long multi-step flow | full screen | full screen or large dialog | large dialog |
| Feedback (saved, undo) | toast | toast | toast |

Default from the user: **compact = bottom sheet**, draggable, magnetic snap, dismiss by dragging down, dark scrim with smooth fade. Change per project in phase 6 if the user prefers otherwise; record it in `IDENTITY.md`.

Code exposes one component per intent (`<Sheet>`, `<Dialog>`, `<Menu>`, `<Toast>`) or one adaptive `<Overlay>`; screens never decide presentation themselves.

## 2. Bottom sheet

| Token | Value | Rule |
|---|---|---|
| `sheet-radius` | `radius-overlay` (21 soft), top corners only | edges touching the screen at 0 |
| `sheet-handle` | 34 × 5, `radius-pill`, 8 from top | [ours, Fibonacci; M3 32 × 4, iOS grabber ~36 × 5] |
| `sheet-inset` | `space-inset-l` (21) + bottom safe area | |
| `sheet-max-width` | 610 (centered on wide screens) | [ours; M3 640] |
| detents | `content` (default: fits content), `medium` (~50%), `large` (top inset 34) | iOS medium/large [standard] |
| `sheet-close-threshold` | 0.25 of sheet height | Vaul default [craft] |
| `sheet-close-velocity` | fling down > ~0.5 px/ms closes regardless of distance | [craft] |

Behavior:
- **Magnetic snap:** on release, settle to the nearest detent with `spring-default`, inheriting finger velocity (MOTION.md).
- **Rubber-band** above the highest detent: resistance, never a hard stop.
- **Dismiss:** drag down past threshold or fling, tap scrim, Esc, Android back, close button. Critical flows: `dismissible: false` plus an explicit Cancel.
- **Scroll inside:** content scrolls first; drag-to-dismiss only when the scroll is at top.
- **Keyboard:** sheet rises with the keyboard; inputs never hidden.
- **Dragging is never the only way** (WCAG 2.5.7 Dragging Movements, AA): always a close button or tappable scrim.

## 3. Scrim (overlay background)

| Token | Light | Dark |
|---|---|---|
| `scrim-color` | darkest neutral (n-11) | black-ish (n-14) |
| `scrim-opacity` | 0.34 | 0.55 |
| `scrim-blur` | 0 (dim only) or 8 / 13px (project choice) | same |

**Smooth in and out, with or without blur (mandatory checks):**
1. **Never animate the blur radius.** Blur is static on the scrim layer; animate **only opacity** (and the sheet's transform). Animated `backdrop-filter` radius janks [Chrome, "Animating a blur"; Motion performance tier list].
2. **Scrim and surface share timing:** scrim fades in with the sheet's enter (`dur-long`, `ease-enter` or the same spring progress) and fades out with its exit, starting at the same frame.
3. **Stay mounted until the exit finishes** (AnimatePresence, Reanimated `exiting`, `transitionend`, `onAnimationEnd`). Unmounting first is the #1 cause of a scrim that "pops" away.
4. **While dragging,** scrim opacity follows drag progress (`opacity = scrim-opacity × (1 − progress)`), so release never jumps.
5. **Interruptible:** reopening during an exit reverses from the current value (springs), no restart.
6. **Blur fallbacks:** `prefers-reduced-transparency`, Android without fast blur (expo-blur on Android is experimental), or measured jank → dim-only scrim, same opacity curve.
7. **Reduced motion:** sheet fades instead of sliding; scrim fade stays.

Verify on the weakest target device: record the open/close and drag at 60fps; any frame where the scrim jumps is a bug.

## 4. Dialog, popover, drawer

- **Dialog widths** (Fibonacci): S 377, M 610, L 987; never wider than viewport − 2 × `space-page-x`. Enter: scrim fade + scale 0.97→1 (or per preset). Radius `radius-overlay`.
- **Popover / menu:** anchored to trigger, grows from it (`transform-origin`), no scrim, closes on outside click and Esc. Radius `radius-container`.
- **Side panel:** slides from its edge, scrim optional (modal) or none (push layout). Width 377 or 610.
- **Toast:** no scrim, never steals focus, `role="status"`, swipe or timeout to dismiss (pausable, WCAG 2.2.1).

## 5. Accessibility (all overlays)

Focus moves into the overlay and is trapped (modal); Esc closes; focus returns to the trigger; background `inert` and scroll-locked (smooth scroll: `lenis.stop()` on open, `start()` on close, overlay content `data-lenis-prevent`; SCROLL.md); `role="dialog"` + `aria-modal="true"` + label; native sheets get accessibility for free, custom ones must add it.

## 6. Implementation by platform

| Platform | Sheet | Notes |
|---|---|---|
| Web (React) | Vaul (drawer: snap points, close threshold, drag) or Radix/React Aria Dialog + own sheet | one portal host |
| React Native / Expo | `@gorhom/bottom-sheet` `BottomSheetModal` + `BottomSheetBackdrop` (`appearsOnIndex`/`disappearsOnIndex` animate opacity with the sheet) | Reanimated on UI thread |
| iOS SwiftUI | `.sheet` + `.presentationDetents([.medium, .large])` + `.presentationDragIndicator(.visible)` | system scrim and grabber: don't restyle the grabber |
| Android Compose | M3 `ModalBottomSheet` (`scrimColor`, `dragHandle`) | |

Prefer the platform or a proven library over hand-rolled gestures; wrap it once in the project's own `<Sheet>` with the tokens above.
