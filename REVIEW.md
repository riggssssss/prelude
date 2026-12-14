# Review screens and components

Check a screen or component against `IDENTITY.md`. Measure against the project's system, not general taste. No `IDENTITY.md`: stop, propose `init` or `extract`.

## Steps

0. **Find the target.** Argument can be a path, a name ("checkout", "date picker") or nothing.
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
4. **Walk the checklist.** Each item answered with evidence: file:line, measured value, or screenshot. "Fine" without evidence doesn't count.
5. **Weigh before reporting.** Some signals are *weak alone*: one off-grid icon gap, one hand-written duration, one extra gray. Report them only in a cluster, or when the same value repeats. A deviation can be deliberate (optical correction, brand moment, a platform rule). If the code or the decision log says so, keep it and don't report it. One finding that matters beats ten nits.
6. **Report** in format below. A review touches no files. A path alone is not a request to edit. Fix only when asked: then fix in one batch and rescan once.

## Common checklist

**Type:** every text uses a scale role; no off-scale size; only defined weights; body line height ≥ 1.5; running text 45-75 cpl.
**Color:** tokens only, used by role (no white text on primary if it fails); every new pair measured (`fibo_color.py --contrast a b`); no meaning by color alone; accent scarce.
**Icons:** one family; size from table per adjacent text; stroke matches weight; platform touch target; icon-only = universal meaning + accessible name.
**Spacing/shape:** every gap maps to a relationship token (`space-tight`…`space-landmark`, inset, page); no two relationships share a value on one screen; inner < outer by ≥ one level; heading space above ≥ 2× below; components identical across window classes, layout spacing per class; radius by role (same role, same radius); nested near a corner: radius = outer − padding with floor (flared or pinched corners = fail); all buttons one radius, capsule or rounded never mixed at the same size; one corner shape (circular or squircle); edges touching the screen at 0.
**Overlays:** presented per window class (OVERLAYS.md); scrim fades in and out with its surface, never pops; blur not animated; stays mounted through exit; drag has a non-drag alternative; focus trapped and returned.
**Code:** ARCHITECTURE.md §7: no literal visual values, no outer margins, duplicated blocks (≥ 2) flagged for extraction with file list (`scripts/find_duplicates.py`).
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
- Focus visible without relying on brand color, 3:1.
- Works with long text, translated (+30%), 200% zoom.
- Adapts to container, not only viewport.
- Choreography per MOTION.md for its type.
- Doesn't duplicate an existing component with a different look.

## Report format (user's language)

```markdown
## Review: <screen or component>
System coherence: <n>/<total>.

### Failures (break system or accessibility)
- `path:line`: <issue>. <IDENTITY.md rule>. Fix: <correct token/value>.
### Deviations (work, but off-system)
### Missing token
- <needed value system lacks>. Proposal: <new token and rule>.
### Not checked
- <item and reason>.
```

Most severe first. "Missing token" is a gap in `IDENTITY.md`, not the component's fault: propose via `token add`, ask.
