# Extract and harmonize an existing system

Project has UI and an implicit system (vars, theme, components) but no `IDENTITY.md`. Goal: **document what exists and clean it up gently**, so it feels coherent without looking different. Redesign = `init` or `phase <name>`.

**Change budget.** Users should feel "tidier", never "new". Dominant values never change. No value moves more than one step or ~15%, unless the user asks. Physics family of motion (springs vs curves) never switches.

1. **Inventory.**
   - Existing tokens: CSS vars, Tailwind theme, library `theme`, `tokens.ts`, color/size constants, native text styles.
   - Figma file given: `figma pull` (FIGMA.md) and inventory its variables alongside the code.
   - Loose values: `python3 scripts/audit_tokens.py <src>` (inventory mode: counts per category, near-duplicates). `--json` for structured output.
   - Motion: spring vs timing count, durations, curves, verbs (fade, slide, scale...), page/modal transitions.
   - Components: path, variants, states implemented. Patterns: recurring flows.
   Done: every visual value in code inventoried with use count.
2. **Group, find implicit scale.** Per type (color, text size, space, radius, duration, easing): merge near-duplicates (#333 / #343434, 15 / 16px, 200 / 220ms), find the progression. Done: each type has proposed scale + off-scale values with uses.

   **Fit, don't impose.** Exact Fibonacci values (89 · 144 · 233...) are for `init` only; in an existing project they cause dissonance.
   - Anchor the scale on the most-used values, keep a steady ratio (~φ or ~√φ).
   - A step within ~10% of a heavily used value takes that value (160 stays 160, not 144).
   - Round to the project's own grid (4, 8, 10ms...), never to Fibonacci.
   - Motion: pick the closest preset (MOTION-PRESETS.md) to what the code already does.
   - Spacing: map each used value to the relationship it serves (SPACING.md ladder: tight, related, item, group, section...); the ladder keeps the project's values, anchored.
   - Radius: map each used radius to its role (control, container, overlay...); one radius per role.
   - Note in each token's `$description` the values it absorbs and their uses.
3. **Diagnosis and harmonization plan.** Per type: detected scale, values on it, loose values, and the light adjustments: which loose value merges into which step, with use count and size of the change. Flag anything that would exceed the change budget. Ask per type: harmonize as proposed, document as is, or (exceptionally) adopt a new scale. Done: user decides per type.
4. **Write.** `IDENTITY.md`, tokens in three tiers at the project's existing token location (record it in the `Tokens:` header line), and the agent block (OUTPUT.md). Existing `DESIGN.md`: don't edit it; `IDENTITY.md` links to it for what it already covers. `PRODUCT.md` only if missing: short interview, PRODUCT-BRIEF.md round 1. Done: files exist, each token notes its origin ("extracted, 403 uses").
5. **Apply harmonization** (approved types only), in batches by type, smallest risk first (radius, then spacing, color, type, motion):
   - show the per-file change list, apply, run the audit, summarize what changed and how many uses;
   - visible change per batch must stay within the change budget;
   - stop after each batch for approval.
   Done: approved batches applied; audit shows only logged exceptions.
6. **Document.** Go to `document`. Components still off-system get a "Pending" section.
