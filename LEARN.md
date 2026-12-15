# Learn: the user's style and lessons

Two layers, so personal taste stays personal and quality improvements reach everyone:

| Layer | What | Where | Shared |
|---|---|---|---|
| **Taste** | how this person designs: type, color temperament, shape, depth, density, motion | `~/.claude/prelude/taste.md` | never: local, outside the skill and any repo |
| **Lessons** | corrections the user made, each marked `taste` or `quality` | `~/.claude/prelude/lessons.md` | `taste`: never. `quality`: only through `learn promote`, by whoever maintains the skill |

`$PRELUDE_HOME` overrides `~/.claude/prelude`. Create the folder on first write. Never write either file inside the skill folder or a project repo, never put logos, brand names, client names or brand hex values in them: habits and measurements only.

## `learn <folders>`

1. **Confirm the list.** Only folders the user named. Ask once: "Any of these a client's brand rather than your own taste?" Those still count for structure (spacing, depth, motion), not for color or type families.
2. **Measure:** `python3 <skill>/scripts/learn_scan.py <folders>`. Read each project's `IDENTITY.md` principles if present: they are the user's own words, the strongest evidence. Screenshots only if a dev server is running.
3. **Keep what repeats.** A trait counts when it shows in at least 2 projects, or is stated in an `IDENTITY.md`. One project alone is that project, not taste. Conflicting traits (lines in 2, shadows in 2): record both as "varies", never pick.
4. **Show** the draft profile, 15-25 lines, each with its evidence ("hairlines, no shadows: 3 of 5"). The user strikes or corrects lines. Ask nothing else.
5. **Write** `taste.md`. Re-running `learn` merges: new evidence updates counts, user corrections win over measurements.

```markdown
# Taste profile
Updated <date> from <n> projects. Local only.

## Type
- Hierarchy by size, weights 400 and 500 only (4 of 5; stated in 2 IDENTITY.md)
- Body 15-16, display up to 120 on portfolios (3 of 5)
## Color
- Neutral-led: 75-90% of color uses are neutrals; one accent at most (4 of 5)
## Shape and depth
- Hairlines over shadows (3 of 5) · radius: varies (square 2, pill 2)
## Space and density
- ...
## Motion
- ease-out curves, 200-500ms, Lenis on portfolios (3 of 5)
## Never
- (from lessons and IDENTITY.md "avoid" lines)
## Lessons (taste)
- <date>: "type too big in the app" → operate surface, item titles at ui size
```

## Lessons, while working

When the user corrects a visual result ("too big", "it moves", "too many colors"): fix it first, then append one line to `lessons.md` and say "Noted." in one line, nothing more.

```
- 2026-12-15 · quality · segmented control moved on press (Mesa) → STABILITY.md rules 1, 4, 5, 6
- 2026-12-15 · taste · prefers smaller app type than the default → taste.md Type
```

- **taste**: a matter of preference; another good designer could choose otherwise. Goes into `taste.md`.
- **quality**: anyone would call it a defect (moves, unreadable, inconsistent, breaks a platform norm or a standard). Check whether the skill already covers it; if it does, note the rule that was missed: the skill needs a stronger check, not a new rule.

## Using the profile

- `start`, phase 1: read `taste.md` before asking. Its traits fill slots as "from your style" (inferred weight in the clarity meter), confirmed in one line, never asked.
- Phases 2-7: the profile beats the direction's defaults where `PRODUCT.md` doesn't decide. Label those choices "from your style" in the proposal.
- **The brief wins.** A product need, a client brand or an accessibility rule overrides taste.
- **No sameness.** Each project gets one signature choice that is not in the profile (a typeface, an accent, a motion moment), proposed as such. Taste is the starting point, not the result.
- No profile: everything works as before.

## `learn promote` (improving the defaults for everyone)

For the skill's maintainer. Turns `quality` lessons into skill changes.

1. List `quality` lessons not yet promoted, grouped by topic, with how often each happened.
2. For each, find evidence beyond this user: a standard, platform guideline or study (SOURCES.md levels). No evidence: it stays a lesson; one person's correction is not a default.
3. Draft the change: the rule in the right file, a check in REVIEW.md or a script, a SOURCES.md row. Prefer strengthening a check over adding prose.
4. Show the diff; apply only what the user approves; mark the lessons `promoted <commit or date>`.
5. Only if the skill folder is a git repo the user controls: offer to commit. Never push unasked.

Users who aren't the maintainer: `learn promote` drafts the same changes as text for an issue on the skill's repository, for them to post if they want. Prelude never posts it.
