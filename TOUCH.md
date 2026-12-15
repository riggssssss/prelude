# Touch has no hover

On a phone or tablet the finger lands on the screen: there is no pointer resting over anything, so hover does not exist. Hover is a bonus for mouse and trackpad users, never the only way to see or do something. The touch feedback is the pressed state.

**Why.** Touch screens have no hover state; the browser fakes one on tap, so a hover style sticks after the tap until the user taps elsewhere, and content revealed on hover can take two taps to reach [standard, MDN `hover` media feature; Apple Safari Web Content Guide, "Handling events"]. Content that appears on hover or focus must be dismissible, hoverable and persistent [standard, WCAG 2.2, 1.4.13]. Material shows hover state layers only for pointer input and uses the pressed state for touch [standard, Material 3, States].

## Rules

| # | Rule | How |
|---|---|---|
| 1 | **Nothing only on hover.** | Actions, labels, values, previews and menus are reachable by tap and by keyboard. Row actions: always visible on touch; on pointer devices they may appear on hover and on `:focus-within`. Or one visible "More" button per row that opens a menu. |
| 2 | **Hover styles only where hover exists.** | Wrap them in `@media (hover: hover)`. Tailwind v4 does this for `hover:` by default; Tailwind v3 needs `future: { hoverOnlyWhenSupported: true }`. This stops the sticky hover after a tap and the double tap on hover reveals. |
| 3 | **Pressed is the touch feedback.** | Every tappable element has a visible `:active` state that appears at once (no delay) and changes paint only (STABILITY.md). Remove the default tap flash (`-webkit-tap-highlight-color: transparent`) only when your own pressed state exists. Check on a real phone: iOS Safari applies `:active` only when a touch listener exists on the element or an ancestor. |
| 4 | **Tooltips carry no essential information.** | They also open on keyboard focus. On touch, the information is visible text or sits behind a tap (a help button that opens a popover), never behind a long press alone. |
| 5 | **What opens on hover also opens on tap and click.** | Nav dropdowns, hover cards, image zoom, preview panels. The first tap opens it; it never needs a second tap to act. |
| 6 | **Every hover reveal also works with the keyboard.** | Same selector with `:focus-visible` or `:focus-within`. |
| 7 | **Detect input, not width.** | A wide screen can be touch and a narrow window can have a mouse. Decide hover behavior with `(hover: hover)` and `(pointer: fine \| coarse)`, never with a breakpoint. |

```css
.row-actions { opacity: 1; }                  /* touch: always visible */
@media (hover: hover) {
  .row-actions { opacity: 0; }
  .row:hover .row-actions,
  .row:focus-within .row-actions { opacity: 1; }
  .button:hover { background: var(--color-action-hover); }
}
.button:active { background: var(--color-action-pressed); }
```

## In specs

- `spec` (COMPONENT.md): the hover state is marked "pointer only". For each thing shown on hover, name its touch path and its keyboard path. The pressed state is always listed for tappable parts.
- `spec` (SCREEN.md): no task on the screen depends on hover.

## Check

In review, at 390 px with touch emulation (or on a phone): do every task without hover. Something only reachable by hover is a finding of severity 3 (PLAN.md §7). A hover style outside `@media (hover: hover)` is severity 1. No visible pressed state on a tappable element is severity 2.
