# Figma

Product designers live in Figma. Keep it and the code on the same system. Needs the Figma MCP connected; follow its server instructions (session first, mandatory skills before `use_figma`, `generate_diagram`, `get_design_context`).

Usage: `figma pull <figma url>` · `figma push <figma url>`

## pull: Figma → system

Use when the design file is the source of truth, or as input to `extract`.

1. Parse the URL (fileKey, nodeId; branch URL → branchKey). `create_session` with that key.
2. Read, don't write:
   - variables and modes: `get_variable_defs` on the library page or representative frames;
   - components and text/effect styles: `search_design_system`, `get_libraries`, `get_metadata`;
   - a screenshot per key frame (`get_screenshot`) for the review and the doc.
3. Treat Figma values exactly like code values in EXTRACT.md: inventory, near-duplicates, anchored scale, change budget. Figma vs code differences are deviations: list them, the user decides which side wins.
   Done: every Figma variable mapped to a token or listed as a deviation.

## push: system → Figma

Use after `init`/`extract` or a `token` change, so designers draw with the same tokens.

1. Load the `figma-use` skill (mandatory before `use_figma`). `create_session`.
2. **Never write to the main file directly:** `create_branch`, and work there. Never edit or delete existing components, styles or variables without explicit approval per item.
3. Write:
   - variable collections mirroring the token tiers: `Primitives` (no modes), `Semantic` (modes Light / Dark), `Component` only if used; names `color/text`, `space/item`, `radius/control`, `motion/dur-short`;
   - text styles per type role (size, line height, weight, tracking from TYPOGRAPHY.md);
   - effect styles for elevation;
   - optional: the system document as a Figma page (`html_to_figma` with `design/doc/system.html`).
4. Report what was created, updated, skipped, and the branch link. The user merges in Figma.
   Done: every semantic token exists as a variable with both modes; text styles match the type table.

## Code Connect (optional)

Map coded components to Figma components with the `figma-code-connect` skill, so specs in Figma show the real component code. Only for components that have a page in `design/components/`.
