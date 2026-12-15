# Code architecture for a system that scales

The design system only stays coherent if the code makes the right thing the easy thing. Rule: **anything that repeats is global**, styled once from tokens, composed everywhere.

## 1. Layers (dependencies point down only)

| Layer | Contains | Never |
|---|---|---|
| tokens | generated files (`build_tokens.py`), motion recipes | hand edits |
| primitives | behavior without style: focus, gestures, portals (Radix, React Aria, Vaul, gorhom, platform) | visual decisions |
| layout primitives | `Stack` (vertical gap), `Inline` (horizontal gap), `Inset` (padding), `Grid`: props take ladder tokens only | raw numbers |
| ui components | `Button`, `Input`, `Card`, `Sheet`, `Dialog`, `Toast`...: tokens + variants | business logic, outer margins |
| patterns | composed solutions: `FormField`, `EmptyState`, `ConfirmSheet` | new visual values |
| screens / routes | compose patterns and components, data, navigation | styling (no colors, sizes or spacing literals) |

## 2. When something becomes global

- Used **twice** (or clearly will be): extract to `ui/` or `patterns/`, spec it (`component` / `pattern` mode), document it.
- Same visual role with slightly different values in two places: that's one component with a variant, not two components.
- `review-*` flags repetition: `python3 <skill>/scripts/find_duplicates.py <src>` finds identical style objects, class sets and CSS rules (order-insensitive) in ≥ 2 files → propose extraction with the file list.
- One-off and truly unique (a hero illustration): stays local, still on tokens.

## 3. Component API rules

- **Variants are explicit enums mapped to tokens** (`variant: "primary" | "secondary" | "ghost"`, `size: "s" | "m" | "l"`); web: `cva` or a variant map; RN: a variant → style map built from `tokens`. No style props that accept raw values.
- **No boolean-prop explosion.** More than ~3 booleans → compound components (`<Sheet><Sheet.Header/><Sheet.Body/><Sheet.Footer/></Sheet>`) or explicit variant components [craft: Vercel `composition-patterns` skill].
- **Children over render props**; state lifted into a context for compound parts.
- **Components own no outer margin.** Spacing between things belongs to the parent (`Stack gap="item"`), so the proximity ladder lives in one place and components drop into any layout.
- **Accessible by default:** roles, labels, focus, touch target inside the component, not left to each screen.
- **Controlled and uncontrolled** where state is involved (`open` / `defaultOpen` / `onOpenChange`).
- **Motion from recipes:** `motion.sheetIn`, never inline durations.

## 4. Global singletons

One of each, mounted at the app root: theme provider (light/dark, tokens), overlay/portal host (sheets, dialogs, menus), toast manager, reduced-motion and reduced-transparency state.

## 5. Folder structure (adapt names to the stack's conventions)

```
src/
  design/
    tokens.ts            generated, do not edit
    motion.ts            recipes: sheetIn, elementEnter, press...
    layout.tsx           Stack, Inline, Inset, Grid
  components/
    ui/
      Button/            Button.tsx · variants.ts · index.ts · Button.test.tsx
      Sheet/
    patterns/
      FormField/
      EmptyState/
  i18n/                  message catalogs, one file per language (LOCALE.md)
  screens/ (or app/ routes)
design/                  docs, references, decisions (Prelude)
```

Each `ui/` and `patterns/` folder maps 1:1 to a page in `design/components/` or `design/patterns/`. When they should serve other projects too, `library` (LIBRARY.md) extracts them into a package or registry.

## 6. Performance

- Animations on the UI/compositor thread (Reanimated worklets, `useNativeDriver`, CSS transform/opacity).
- Overlays mount lazily and render through the portal host; closing keeps them mounted only until the exit ends.
- Lists virtualized; memoize list items and stable callbacks in hot paths.
- Images sized to their container; fonts limited to used weights.

## 7. Check (used by `review-*`)

No literal visual values outside `design/`; no component with outer margin; no ≥ 2 duplicated style blocks; overlays only through the global components; motion only through recipes; states change paint, never size (STABILITY.md: no weight change on select, labels stacked, `tabular-nums` on changing numbers, `scrollbar-gutter: stable`); every `ui/` component has a doc page.

For deeper React work: `vercel-composition-patterns` (API design) and `react-best-practices` (performance) skills, if installed.
