# Review screens and components

Check a screen, a block of a screen, or a component against `IDENTITY.md`. Measure against the project's system, not general taste. No `IDENTITY.md`: stop, propose `start`. Reviewing the whole app, screen after screen: `review all` (PLAN.md), which runs this file once per screen.

## Steps

0. **Find the target.** Argument can be a path, a name ("checkout", "date picker") or nothing. A block target: `checkout/summary`, a block name alone ("pricing", "hero"), or a path to the block's component.
   - Block: a region of a screen with one job (hero, filters, results, summary, footer), usually a top-level section or component the screen renders. A name alone: search the screens for a section or component with that name; several screens have one: ask which.
   - Name: search screens/components dirs (`app/`, `pages/`, `screens/`, `views/`, `routes/` for screens; `components/`, `ui/` for components) for a matching file or route.
   - Nothing: infer, in this order:
     1. the screen or component just built or discussed in this conversation;
     2. uncommitted changes: `git status --porcelain` and `git diff --name-only HEAD`, filtered to UI files of the right kind;
     3. the last commits: `git log -5 --name-only --format=%h·%cr·%s`, same filter;
     4. most recently modified UI files (mtime).
   - **One clear candidate:** say it in one line and go ("Reviewing `src/screens/Checkout.tsx`: uncommitted changes."). The user can stop you.
   - **Several:** ask once, with the question tool if available, max 4 options, each as path + why ("changed 2h ago, uncommitted", "last commit: add filters"). Last option: "another one (type its name or path)".
   - **None:** ask which screen or component, listing the 3 most recently changed as options.
   Done: one target confirmed or announced.
1. **Read system:** `IDENTITY.md` (its `Tokens:` line gives the tokens path), the tokens, `PRODUCT.md`, and the component page or screen spec in `design/` if present.
2. **Mechanical scan:** `python3 <skill>/scripts/audit_tokens.py --tokens <tokens path> <files>`. Lists hand-written colors, spaces, radii, type sizes and durations not in tokens (web, React Native, Tailwind, SwiftUI, Compose, Flutter). Clean scan = floor, not approval: blind to hierarchy and rhythm.
3. **Look at the render:** compact and expanded, light and dark. Use what the session has, in this order:
   - Web: Claude in Chrome or Playwright screenshot at 390 and 1440 wide; dark via `prefers-color-scheme` emulation.
   - iOS: `xcrun simctl io booted screenshot shot.png`; dark: `xcrun simctl ui booted appearance dark`.
   - Android: `adb exec-out screencap -p > shot.png`; dark: `adb shell cmd uimode night yes`.
   - Expo / React Native: the iOS or Android commands on the running simulator/emulator.
   - Nothing running: review code only and say so in "Not checked".
   Measure gaps and sizes on the screenshot against tokens; don't eyeball.
4. **Walk the checklist** in the passes below. Each item answered with evidence: file:line, measured value, or screenshot. "Fine" without evidence doesn't count.
5. **Weigh before reporting.** Some signals are *weak alone*: one off-grid icon gap, one hand-written duration, one extra gray. Report them only in a cluster, or when the same value repeats. A deviation can be deliberate (optical correction, brand moment, a platform rule). If the code or the decision log says so, keep it and don't report it. One finding that matters beats ten nits.
6. **Rate** each finding 0-4 (PLAN.md §7) and say where it lives: token, component, pattern or screen. A plan exists: record each with `plan.py finding`.
7. **Report** in format below. The review itself touches no files; a path alone is not a request to edit.
8. **Decide, fix, verify.** Findings exist: ask once with the question tool: fix severity 3-4 now (recommended when any exist) · fix all · report only. The user already asked for fixes ("revisa y arregla", `review <target> fix`): skip the question. Then:
   1. Suggest a commit first, so the batch can be reverted. Never commit unasked.
   2. Fix in one batch, at the source (PLAN.md §6): token, then component, then pattern, then screen.
   3. Verify once: rescan the touched files, re-screenshot only the touched blocks, rerun `check_shift.py` if a control was touched.
   4. Close with one line per finding: fixed and verified, or still open and why. One batch and one verify, never a loop; what remains stays in the report (or the plan as `queued`).
   End with the next step: inside a plan, the status footer; outside, the next block or screen worth reviewing.

## Passes

Experts review in passes: one to learn the whole, one for the details (NN/g). Here, three, in this order:

1. **Whole screen.** Full screenshot, both window classes. Blur test, 5-second test, one primary action, hierarchy across blocks, rhythm of space between blocks (STRUCTURE.md §8). Problems here outrank anything inside a block. Done: the screen's ranking matches the spec or `PRODUCT.md` job.
2. **Block by block**, in reading order: top to bottom, then start to end of the line. For each block, crop the screenshot and walk the common checklist for what it renders. Judge each block in context: its space to the neighbors, alignment to the grid, rank compared with the blocks around it. Show blocks as a numbered list first (`1/5 Header · 2/5 Summary…`) so the user sees where you are. Done: every block has a result, even "no findings".
3. **States and window classes.** Empty, loading, error, long and minimal content, offline; compact and expanded; light and dark; reduced motion. Done: each state seen or listed under "Not checked".

A block target runs pass 2 for that block, plus the parts of pass 1 that touch it (its rank and spacing in the screen). Components run pass 2 and the "Components only" list.

## Common checklist

**Type:** every text uses a scale role; no off-scale size; only defined weights; paragraphs line height ≥ 1.5, single-line UI text next step and no clipping at 1.5; running text 45-75 cpl; operate surfaces: item titles at `ui` size by weight, no landing-size titles inside the app.
**Color:** tokens only, used by role (no white text on primary if it fails); every new pair measured (`fibo_color.py --contrast a b`); no meaning by color alone; accent scarce.
**Icons:** one family; size from table per adjacent text; stroke matches weight; platform touch target; icon-only = universal meaning + accessible name.
**Spacing/shape:** every gap maps to a relationship token (`space-tight`…`space-landmark`, inset, page); no two relationships share a value on one screen; inner < outer by ≥ one level; heading space above ≥ 2× below; components identical across window classes, layout spacing per class; radius by role (same role, same radius); nested near a corner: radius = outer − padding with floor (flared or pinched corners = fail); all buttons one radius, capsule or rounded never mixed at the same size; one corner shape (circular or squircle); edges touching the screen at 0.
**Overlays:** presented per window class (OVERLAYS.md); scrim fades in and out with its surface, never pops; blur not animated; stays mounted through exit; drag has a non-drag alternative; focus trapped and returned.
**Code:** ARCHITECTURE.md §7: no literal visual values, no outer margins, duplicated blocks (≥ 2) flagged for extraction with file list (`scripts/find_duplicates.py`).
**Stability** (STABILITY.md): `scripts/check_shift.py <url>` at 390 and 1280 says "Nothing moved"; else each shift is a severity-3 finding with its cause (weight change, swapped label, proportional digits, conditional text, centered control, missing `scrollbar-gutter`).
**Motion:** duration/easing tokens only; no `transition: all`; only `transform`/`opacity`; exit shorter than enter; reduced-motion variant exists.

**References:** nothing resembles an `avoid` reference; liked aspects show where they were adopted.
**Character:** nothing on the generic-defaults list (STYLES.md) unless the brief asked for it; the chosen direction is recognizable; Persuade surfaces have one signature moment, not effects everywhere.

## Screens only

- Structure (STRUCTURE.md §8): blur test in rank order; 5-second test; counts (1 primary, ≤ 3 emphasis levels, ≤ 3 sizes per region, 1 accent, 1 boundary cue per group); delete test; friction (useless fields, confirms that could be undos, choices without default); tables: numbers right with tabular figures, units in header.
- One visible primary action.
- Pattern matches `IDENTITY.md` assignment; adapts per window class.
- Margins/gutters from grid class; max width respected.
- All states: empty, loading, error, offline, long content, minimal content.
- Focus and screen-reader order = visual order. Safe areas respected.

## Components only

- Every state exists and is distinct: rest, hover, focus, pressed, selected, disabled, error, loading.
- Touch (TOUCH.md): nothing only on hover; hover styles inside `@media (hover: hover)`; visible pressed state.
- Focus visible without relying on brand color, 3:1.
- Works with long text, the pseudo-locale and right-to-left, 200% zoom (LOCALE.md).
- Adapts to container, not only viewport.
- Choreography per MOTION.md for its type.
- Doesn't duplicate an existing component with a different look.

## Report format (user's language)

```markdown
## Review: <screen, block or component>
System coherence: <n>/<total>. Blocks: <n> reviewed.

### Failures (break system or accessibility)
- [3 · Summary] `path:line`: <issue>. <IDENTITY.md rule>. Fix at <token|component|screen>: <correct token/value>.
### Deviations (work, but off-system)
### Missing token
- <needed value system lacks>. Proposal: <new token and rule>.
### Not checked
- <item and reason>.
```

Most severe first. "Missing token" is a gap in `IDENTITY.md`, not the component's fault: propose via `token add`, ask.
