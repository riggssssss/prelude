# Spec a component

Spec before building. Without it, every screen invents its own button.

1. **Exists already?** Check `design/components/` and code. Similar exists: almost always a new variant or example, not a new component. Apply contribution rule (DOCUMENT.md). Done: new, variant or reuse, confirmed by user.
2. **Job.** Problem solved, screens it appears in, data in, actions out. Done: explainable in one sentence without describing looks.
3. **Anatomy.** Box sketch of parts; each part gets tokens: type role, color role, space, radius, icon. Done: every part has size, space and color token; no raw values.
4. **Variants and sizes.** Minimum set; each justified by a real case. Done: each variant has use case and list of tokens it changes.
5. **States.** rest, hover, focus, pressed, selected, disabled, error, loading: those that apply, and why the rest don't. Done: each state has visual change by token and choreography (MOTION.md); no state changes the control's size or position, weight included; swapping labels and changing numbers keep their width (STABILITY.md). Hover is pointer only: each thing it reveals has a touch path and a keyboard path, and tappable parts have a pressed state (TOUCH.md).
6. **Content and edge cases.** Long text, longest translation (short labels × 3 when none exists yet, LOCALE.md), right-to-left, no text, no icon, big number, empty value. Done: each has a solution (truncate, wrap, min, max); every string is a catalog key; start/end only.
7. **Accessibility.** Role, accessible name, keyboard, focus order, contrast measured with script, touch target. Done: each point has a concrete value or rule.
8. **Code shape** (ARCHITECTURE.md): layer (ui or pattern), folder, API (variant enums, compound parts instead of booleans, controlled/uncontrolled), no outer margin, motion recipes. Done: API sketch the user approves.
9. **Write page** with component template (DOCUMENT.md) at `design/components/<name>.md`; component tokens only if needed (TOKENS.md); CHANGELOG entry.

Then build. Then `review-component`.
