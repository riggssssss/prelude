# Maintain tokens

Tokens are the system's API: every change hits everything using them. Tiers, naming, versioning: DOCUMENT.md, "Scale and governance".

Usage: `token add|change|rename|deprecate <name> [new]`

1. **Justify.** Add: covered by an existing token? Used in ≥ 2 places? Comes from the system's scale (Fibonacci in `init` projects, the anchored scale in `extract` projects, color ramp, duration steps)? Not from a scale = exception, needs `design/decisions/` entry. Change/deprecate: find every use (`grep -rn '<name>'` in code and `design/`). Done: know why and where.
2. **Tier and name.** Primitive, semantic or component. Name `[category]-[role]-[variant]-[state]` by intent, English, kebab-case. Components never consume primitives. Done: unique name describing role, not value.
3. **Check.** Color: `scripts/fibo_color.py --contrast` light and dark, every pair where used. Type size: `scripts/type_scale.py`. Space, radius, duration: on its scale. Done: each check has its result.
4. **Show impact.** What changes, use count, affected screens/components, version type (patch, minor, major). Wait for approval.
5. **Apply.**
   - Add: `tokens.json` (+ `tokens.dark.json`), regenerate `tokens.css`, document in foundation page and `IDENTITY.md`.
   - Change: same; meaning changes = major.
   - Rename: create new, mark old `"$deprecated": "use <new>"` pointing to new value, migrate uses if asked.
   - Deprecate: `"$deprecated": "use <replacement>"`, keep ≥ one minor version, remove at next major.
   - Always: `design/CHANGELOG.md` entry, version bump in `IDENTITY.md`.
   Done: tokens, docs, CHANGELOG and version agree; audit finds no uses of a removed token.
