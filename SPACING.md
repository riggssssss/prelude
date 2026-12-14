# Phase 5: Spacing and shape

Spacing is the strongest grouping tool and the place where Fibonacci does real work. Every space answers one question: **what is this separating from what?** Tokens are named by that relationship, never by size. A designer or agent should never pick "8 or 12?"; they pick "title to subtitle" and the system answers.

**Start from the direction.** Its density and radius family ([STYLES.md](STYLES.md)) set the defaults below.

## 1. Base scale (primitives)

| Primitive | Pure Fibonacci | × 4 variant |
|---|---|---|
| `fib-2` | 2 | 4 |
| `fib-3` | 3 | 8 |
| `fib-5` | 5 | 12 |
| `fib-8` | 8 | 20 |
| `fib-13` | 13 | 32 |
| `fib-21` | 21 | 52 |
| `fib-34` | 34 | 84 |
| `fib-55` | 55 | 136 |
| `fib-89` | 89 | |
| `fib-144` | 144 | |

- Pure: web and own systems; finer small steps where most component spacing lives.
- × 4: native apps or teams on the 4/8 grid; every value lands on the platform grid and the 24 icon grid.
- `extract`: anchor on the project's most-used values (EXTRACT.md), keep the ladder below.
- Primitives are never used directly in components or screens. Only the semantic tokens below.

## 2. The proximity ladder (core rule)

Gestalt proximity: things closer together read as one group [measured, Wertheimer 1923]. Perceived difference between two spaces depends on their ratio, not their difference [measured, Weber-Fechner]. So each level of relationship outward takes **the next Fibonacci step (×~1.6)**: every level reads clearly more separated than the one inside it. Linear scales fail here: 16 vs 20 is a 1.25× jump users barely see; 13 vs 21 is unmistakable.

| Level | Relationship | Pure | Examples |
|---|---|---|---|
| 0 `space-optical` | optical nudge inside one element | 2-3 | icon to its badge, underline offset |
| 1 `space-tight` | parts of one element | 5 | icon + label, eyebrow + title, label + input, value + unit |
| 2 `space-related` | tightly related elements | 8 | title + subtitle, heading + its text, input + helper text, buttons side by side |
| 3 `space-item` | siblings in a group | 13 | paragraphs, list items without dividers, form fields in a group, chips |
| 4 `space-group` | groups inside a section | 21 | card to card, field group to field group, content to action bar |
| 5 `space-section` | sections of a screen | 34 | section to section, space above an H2 |
| 6 `space-region` | page regions | 55 | header to body on large screens, major landmarks |
| 7 `space-landmark` | hero and editorial breaks | 89 | hero to content, marketing blocks |

Rules:
- **Inner < outer, always one level apart minimum.** Content of a group is closer together than the group is to its neighbors. Two levels apart when the hierarchy jumps (section vs item).
- **Never the same space for two different relationships** on one screen. If title→subtitle and subtitle→body are both 8, the subtitle floats between them.
- **Space before boxes.** Separate with the next ladder step before adding a border, divider or card.
- **When unsure, go one level up**, not one pixel up. In-between values (10, 18) are the source of visual noise.

## 3. Spacing by context

### Text

| Context | Token | Pure | Why |
|---|---|---|---|
| line to line | (line height, TYPOGRAPHY.md) | 16/26 | not a space token: comes from the type scale |
| paragraph to paragraph | `space-item` | 13 | ~0.8× body size: visible break, still one text |
| eyebrow/overline to title | `space-tight` | 5 | the eyebrow labels the title |
| title to subtitle or meta | `space-related` | 8 | one unit of meaning |
| heading to its first paragraph | `space-related` | 8 | the heading belongs to what follows |
| space above H3 | `space-group` | 21 | |
| space above H2 | `space-section` | 34 | |
| list item to list item (text list) | `space-tight` or `space-related` | 5-8 | |
| bullet/icon to text | `space-related` | 8 | |

**Heading rule:** space above a heading ≥ 2× the space below it, so the heading attaches to its content, not to what came before [craft: Butterick, *Practical Typography*]. On the ladder: above = two steps over below (×~2.6). Above 34, below 8 or 13.

**Optical measuring:** line boxes add half-leading above and below text, so a 8px gap between two text blocks looks like ~18px. Measure spacing from cap height to baseline: CSS `text-box: trim-both cap alphabetic` where supported [standard, CSS Inline Layout 3]; otherwise subtract half-leading, or use Figma's "vertical trim: cap height to baseline". React Native and native: same compensation by hand.

### Components (inset = padding inside)

Inset types [craft: Curtis, *Space in Design Systems*, 2016]:
- **inset:** equal on all sides (cards, panels, dialogs).
- **squish:** vertical one step below horizontal (buttons, list items, table cells, tabs).
- **stretch:** vertical one step above horizontal (text areas, roomy inputs).

| Component | Inset | Inner spacing | Min height |
|---|---|---|---|
| chip, tag | squish 3 / 8 | icon-label 5 | 26 (non-touch) / touch target if tappable |
| button S / M / L | horizontal 13 / 21 / 34 | icon-label 8; between buttons 8 | 34 / 44 iOS, 48 Android / 55 |
| input | horizontal 13 | label→input 5, input→helper 5 | 44 / 48 |
| list item | squish 8 / 21 (dense) or 13 / 21 | leading icon→text 13; title→meta 5 | 44 / 48 |
| table cell | squish 8 / 13 (dense) or 13 / 21 | | |
| card | inset 21 mobile, 21-34 desktop | title→meta 5, meta→body 13, body→actions 21 | |
| dialog, sheet | inset 21 mobile, 34 desktop | title→body 13, body→actions 21 | |
| toolbar, nav bar | horizontal = page margin | items 8-13 | platform: 44 iOS, 64 M3 top app bar |
| empty state | inset 34 | illustration→title 21, title→text 8, text→action 21 | |

- **Height from targets, not from padding.** Buttons, inputs and list items take a min height (touch target, ICONS.md) and center their content; horizontal padding comes from the ladder.
- **Nested insets shrink outward-in:** a child container's inset is one step below its parent's (page margin 21 → card 21 → inner box 13).
- **Components don't grow with the screen.** A button is the same on phone and desktop. Only layout spacing scales.

### Layout (screen and page)

Layout spacing grows **one Fibonacci step per window class (×~1.6)**; component spacing stays fixed. This is what makes the same components feel right on every device.

| Token | Mobile < 600 | Tablet 600-1199 | Desktop ≥ 1200 |
|---|---|---|---|
| `space-page-x` (side margin) | 21 | 34 | 55 |
| `space-page-top` (below app bar) | 21 | 34 | 55 |
| `space-page-bottom` (above tab bar / end) | 34 | 55 | 89 |
| `space-section` | 34 | 55 | 89 |
| `space-gutter` (grid gap, card to card) | 13 | 21 | 34 |
| `space-pane` (between panes, list/detail) | | 21 | 34 |

- Native apps: system margins are a convention users feel. iOS default layout margins 16pt compact, 20pt regular (UIKit) [standard]; Material 3: 16dp compact, 24dp medium and up [standard]. For native, use those for `space-page-x` and log the exception; keep the ladder for everything else.
- Safe areas (notch, home indicator, gesture bar) are added on top of `space-page-*`, never instead of.
- Values must match GRID.md margins and gutters (same tokens).

## 4. Density

One switch, two effects, never below touch targets:
- **Compact** (tools, data): component insets and stack levels one step down; layout one step down.
- **Comfortable** (default).
- **Spacious** (consumer, editorial): layout one step up; components unchanged.

## 5. Semantic tokens

```
space-optical · space-tight · space-related · space-item · space-group · space-section · space-region · space-landmark
space-inset-s (8) · space-inset-m (13) · space-inset-l (21) · space-inset-xl (34)
space-squish-s (3 8) · space-squish-m (8 13) · space-squish-l (13 21)
space-page-x · space-page-top · space-page-bottom · space-section · space-gutter · space-pane   (responsive: one value per window class)
```

Code and docs use these names. A screen that needs a value not in this list is a missing token (`token add`), not a hand-written number.

## 6. Radius

Same principle as spacing: a radius is named by **role**, never by size. Corners tell what kind of thing an element is (control, container, overlay) and keep nested shapes concentric.

### Shape family (from personality)

| Role | Token | Sharp (geometric, technical) | Soft (default) | Round (organic, playful) |
|---|---|---|---|---|
| none | `radius-none` | 0 | 0 | 0 |
| small: chip, tag, badge, tooltip, checkbox | `radius-small` | 2 | 3 | 5 or full |
| inner: thumbnail, code block, input group inside a card | `radius-inner` | 2 | 5 | 8 |
| control: button, input, select, segmented control | `radius-control` | 3 | 8 | 13 or full |
| container: card, panel, menu, popover | `radius-container` | 5 | 13 | 21 |
| overlay: dialog, sheet (top corners), large media | `radius-overlay` | 8 | 21 | 34 |
| pill: toggle, avatar, pill tag, FAB | `radius-pill` | full | full | full |

All values Fibonacci. A product uses one family; 3 or 4 distinct values in practice.

### Rules

- **Radius grows with size.** Small elements get small radii, large surfaces larger ones. A 20px badge with radius 13 becomes a blob; a 600px dialog with radius 3 looks unfinished. Never above half the height (that's a pill: use `radius-pill` on purpose).
- **Concentric nesting:** see 6.1. Short form: inner = outer − padding, with a floor.
- **Edges that touch the screen get 0** on those sides: full-bleed images, bottom sheets (bottom corners), edge-to-edge list rows. Sheets: top corners only.
- **Same role, same radius, everywhere.** Every button shares one radius; every card another. Two buttons with different radii read as two different products.
- **Doesn't change with screen size**, like component spacing. Exception: overlays may go one step up on desktop.
- **Inputs match buttons** (`radius-control`) so a field and its submit button align as one row.
- **Buttons: one radius for all buttons, not the containers' radius.** Same role, same radius; a button is not a card. Exception: a button that sits close to a container's corner (full-width action at the bottom of a card or sheet) goes concentric with it (6.1).
- **Focus rings follow the shape:** ring radius = element radius + ring offset.

### 6.1 Three kinds of shape (Apple, WWDC25)

| Kind | Radius | Use | Token |
|---|---|---|---|
| Fixed | constant | anything standing alone: card, input, chip | role tokens above |
| Capsule | height / 2 | touch-first buttons, pills, toggles, standout actions | `radius-pill` |
| Concentric | parent radius − padding | anything nested near a parent's corner | computed, with floor |

**Why outer − padding** [geometric fact]. Outer radius R, inner radius r, padding d. On the straight sides the gap is d. Along the corner diagonal the gap is √2·d + (r − R)(√2 − 1). The gap is the same everywhere only when r = R − d. Consequences:
- Same radius inside and out (r = R): the corner gap is ≈ 1.41·d, so the corner looks **flared** (fatter).
- Inner radius bigger than R − d: the gap thins at the corner, so it looks **pinched**.

**When it applies.** Only when the inner shape sits close to the outer corner: padding up to about the outer radius. Further in, the eye stops comparing the two corners, so the element keeps its own role radius.

**Floor.** When R − d drops under ~3px the result reads as a sharp corner next to a soft one. Use `max(R − d, radius-small)`; Apple does the same with `concentric(minimum:)`. When padding ≥ R the inner shape is no longer nested near the corner: use its role radius.

**Which one is fixed.** Components (button, input) keep their role radius. Concentric applies to the inner element that hugs the parent: media in a card, a list group inside a sheet, a full-width button at a card's edge. Building a new container around a fixed inner element instead: outer = inner + padding.

Examples (soft family):

| Outer | Padding | Inner |
|---|---|---|
| card 13 | 8 | image 5 |
| card 13 | 5 | image 8 |
| sheet 21 | 8 | button 13 |
| card 13 | 13 | role radius (padding ≥ outer) |

**Capsule or rounded button.** Capsules suit touch layouts and standout actions. Dense desktop UIs keep rounded rectangles for small and medium controls, and capsules only for large or primary ones (Apple, WWDC25). Pick one per product in phase 5 and log it. Never mix capsule and rounded buttons of the same size.

**Corner shape.** Circular (`border-radius`) or continuous "squircle" (Apple's continuous corners; CSS `corner-shape: squircle`, shipped in Chrome 2025; Figma corner smoothing). One shape for the whole product. A squircle looks smaller than a circle of the same radius, so raise the radius when switching. The concentric formula is exact only for circular arcs; with squircles it is a close approximation. On the web use `corner-shape` as progressive enhancement: without it, `border-radius` alone still renders a circle.

**Code.**
```css
.card   { --r: var(--radius-container); --pad: var(--space-related); border-radius: var(--r); padding: var(--pad); }
.card > .media { border-radius: max(var(--radius-small), calc(var(--r) - var(--pad))); }
```
SwiftUI: `.containerShape(.rect(cornerRadius:))` on the parent, `ConcentricRectangle()` on the child. Compose and Flutter: compute `outer − padding` from tokens; never hard-code it.

## 7. Borders and elevation

- Border 1 default, 2 for focus and selection. Focus 3:1 against background (WCAG 1.4.11).
- Light: 2-3 shadow levels with Fibonacci offset/blur: `0 1 3`, `0 3 8`, `0 8 21`; low opacity, hue-tinted. Dark: lighter surfaces, not shadows.

## Propose

1. Chosen variant (pure / ×4) and density.
2. The ladder with pixel values.
3. Context tables (text, components, layout per device) with the token for each row.
4. One real screen of the product, annotated: every gap labeled with its token, on mobile and desktop.
5. Shape family and radius per role, drawn on real elements (button, input, card with nested element, dialog).

Done when every gap on the annotated screen has a token from the ladder, no two relationships share a value, and the doc page shows it (`space-context` card in `build_doc.py`).
