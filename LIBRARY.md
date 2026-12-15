# Component library

Turn the project's global components into a library other projects can use, like the well-known kits (shadcn/ui, Radix Themes, Mantine), but carrying this product's system. The library is extracted from real use, not invented up front: what the project already proved goes in.

Mode: `library` (plan and set up), `library add <component>` (extract one), `library build`, `library release`.

## 1. Ready?

All of these before starting; otherwise say what's missing and stop:
- `IDENTITY.md` and tokens exist; `build_tokens.py` generates the platform files.
- `audit_tokens.py` on the components to extract finds no hand-written values (or they are fixed first).
- Components already live in `ui/` and `patterns/` (ARCHITECTURE.md). `find_duplicates.py` shows no copies left to merge.
- The project builds and its tests pass.

## 2. Pick the distribution model (ask once)

| Model | What consumers get | Pick when | Web tooling |
|---|---|---|---|
| **Registry** (open code) | source files copied into their project; they own and can edit them | one team, a few projects, components still evolving | shadcn registry: `registry.json`, `shadcn build`, `npx shadcn add <url>` |
| **Package** | a versioned dependency; updates arrive by upgrading | many apps or teams, strict consistency | npm package, semver, Changesets |
| **Both** | package for tokens and primitives, registry for blocks | a system that is stable at the base and flexible on top | both |

Native: Swift Package (SwiftUI), Android library module (Compose), Flutter package, React Native package. Same layers, the platform's packaging.

Also ask: library name and npm scope, platforms, where docs are hosted. Record the answers under `## Library` in `IDENTITY.md`.

## 3. What goes in

Inventory `ui/` and `patterns/`, then classify each item. Show the list with in/out and the reason, and wait for approval.

| Layer | Examples | In the library? |
|---|---|---|
| tokens | color, type, space, radius, motion, scroll | always, as their own entry (`tokens` package or `registry:theme`) |
| primitives | Stack, Inline, Inset, Grid, Text, Icon, VisuallyHidden | always |
| components | Button, IconButton, Input, Textarea, Select, Checkbox, Radio, Switch, Tabs, Badge, Avatar, Card, Tooltip, Sheet, Dialog, Menu, Toast | when used in ≥ 2 places and free of product logic |
| patterns / blocks | FormField, EmptyState, ListRow, PageHeader, Pagination | when used in ≥ 2 places; generalize copy and data |
| product templates | checkout, onboarding, a specific dashboard | no: they stay in the app |

Rules for "in": no data fetching, no routing, no product strings (copy comes in through props or slots), no app state. Something used once stays in the app until a second use proves it.

## 4. Structure (web, package or both)

```
packages/
  tokens/                    generated from design/tokens/tokens.json
    src/tokens.css · tokens.ts · tokens.dark.css
  ui/
    src/
      primitives/            stack.tsx · inline.tsx · inset.tsx · text.tsx · icon.tsx
      components/
        button/
          button.tsx         component
          button.css         or variants.ts (cva / tailwind-variants): values from tokens only
          button.stories.tsx one story per variant and state
          button.test.tsx    behavior + accessibility
          index.ts
      overlays/              sheet · dialog · menu · toast · overlay-host
      motion/                recipes.ts · scroll.ts (SCROLL.md)
      lib/                   cn · slot · use-controllable-state
      index.ts               named exports only
    package.json
apps/
  docs/                      Storybook (or the project's docs site)
```

`packages/ui/package.json` essentials: `"type": "module"`, `exports` per entry with `types` first, `sideEffects: ["**/*.css"]`, `react` and `react-dom` (plus the primitive library) as `peerDependencies`, `files: ["dist"]`. Build with the stack's library mode (tsup, or Vite library mode): ESM, type declarations, tree-shakeable.

Registry layout instead (open code): items under `registry/<style>/<name>/`, one root `registry.json` (`$schema: https://ui.shadcn.com/schema/registry.json`). Item types: `registry:theme` for tokens (`cssVars.theme`, `cssVars.light`, `cssVars.dark` generated from `tokens.json`), `registry:lib` for `cn`, motion and scroll, `registry:ui` for components, `registry:block` for multi-file patterns. Each item lists `dependencies` (npm) and `registryDependencies` (other items, e.g. `@<name>/button`). `npx shadcn build` writes `public/r/*.json`. Consumers: `npx shadcn add https://<host>/r/button.json`, or a namespace in their `components.json`: `"registries": { "@<name>": "https://<host>/r/{name}.json" }`.

## 5. Component API conventions

The same everywhere, so the library feels like one thing:
- Prop names: `variant`, `size`, `tone`, `disabled`, `loading`, `asChild`. The same name means the same thing in every component.
- Variants and sizes are enums mapped to tokens. No color, size or space props that take raw values.
- Composition over booleans: `<Card><Card.Header/>…</Card>` rather than `showHeader`. Slot/`asChild` for polymorphism.
- Controlled and uncontrolled: `value`/`defaultValue`/`onValueChange`, `open`/`defaultOpen`/`onOpenChange`.
- Refs reach the DOM node. `className` merges last. Unknown props pass through to the root.
- State as data attributes (`data-state="open"`, `data-disabled`), so styles and tests read the same thing.
- Behavior from a proven primitive library (Radix, React Aria, Base UI; the platform on native). Look from tokens only.
- No outer margin. Motion only from recipes. Reduced motion honored.
- Named exports; no default exports; one component per folder.

## 6. Extract one component (`library add <name>`)

1. Read every usage in the app. Generalize the API to cover them all, without adding props nobody uses.
2. Move it into the library with its tokens, story, test and doc page (`design/components/<name>.md`, DOCUMENT.md template).
3. Replace the app's copies with the library import. Behavior and look must stay identical: run typecheck, tests and a screenshot compare.
4. Add a changeset (package) or the registry item.

One component per step, and the app works after each one.

## 7. Docs and quality

- **Storybook** (current major; CSF 4 is the recommended story format): one story per variant and state, `tags: ['autodocs']` for the props table, `@storybook/addon-a11y` with `parameters.a11y.test = 'error'` so accessibility failures break CI. Native: Xcode previews and DocC, Compose previews, Widgetbook for Flutter.
- Each component page also includes the system page from `design/components/` (when to use, do/don't, anatomy with tokens).
- Tests: behavior with Testing Library, accessibility with axe (the a11y addon), visuals with screenshot comparison (Chromatic or Playwright).
- A **foundations** section in the docs site is generated from the tokens (palette, type scale, spacing, radius, motion), the same content as the system PDF.

## 8. Versioning and release

- Semver. Breaking: removing or renaming a prop, a variant or a token; changing a default's look or behavior. Deprecate first (console warning plus a doc note), remove in the next major.
- Changesets for package releases; each changeset names the components touched. Tag registry releases too (`#v1.2.0` works in `registryDependencies`).
- Token changes go through `token` mode first, then the library release. `design/CHANGELOG.md` and the library changelog link to each other.
- `library release`: build, run tests and the a11y check, version, publish (asks before publishing anything).

## 9. Keep app and library in sync

After the library exists, the agent block in `CLAUDE.md` points to it: import from the library first; anything new that repeats goes through `library add`, not into the app's `ui/`. `review-component` checks library components against the API conventions above.
