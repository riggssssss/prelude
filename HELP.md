# Help

One-shot reference card. Show it in the user's language, as is, then stop: don't start any mode. Prefix it with the project status when it applies.

## Project status

Check quickly, no deep scan:
- `IDENTITY.md`: version, `Synced with:` commit and date, open decisions count.
- Commits since the sync: `git rev-list --count <synced>..HEAD`.
- `design/plan.json`: `python3 <skill>/scripts/plan.py status`, last two lines.

One status line and one suggested command:
- no `IDENTITY.md` → "No system yet: `/prelude start`." (existing UI: "it will document what you have and tidy it gently").
- open plan → its footer: "Review · 3 of 9 done… Next: Settings → `/prelude next`."
- commits since sync → "N commits since the docs were updated: `/prelude docs`."
- open decisions → "N open decisions: `/prelude change <phase>`."
- else → "System up to date (vX, synced <date>)."

## Card

| You want to | Type |
|---|---|
| Set up the system (new or existing project) | `/prelude start` · `start express` · `start complete` |
| Plan what to build, in order | `/prelude plan` |
| Continue where you left off, any session | `/prelude next` (or just "next" / "sigue") |
| Define something before building it | `/prelude spec <component, pattern or screen>` |
| Check what was built | `/prelude review` (infers what, then asks what to fix) · `review checkout` · `review checkout/summary` · `review checkout fix` (fix without asking) · `review all` |
| Change part of the system | `/prelude change color` · `change token radius-control 10` · `change scroll smooth` · `change` (lists all) |
| Docs and PDF, up to date | `/prelude docs` · `docs pdf` |
| Images you like | `/prelude ref add <image>` (anytime, even before `start`) |
| Share components with other projects | `/prelude library` |
| Figma | `/prelude figma pull <url>` · `figma push <url>` |
| Teach it your style (stays on your computer) | `/prelude learn ~/work/app ~/work/site` |
| Not sure | `/prelude`, or say it in your words: `/prelude the buttons look different on each screen` |

Phases for `change`: `product` · `stack` · `typography` · `color` · `icons` · `spacing` · `grid` · `motion`.

## Good practices

- **Product before pixels.** A concrete user, a real context and references with why decide everything else.
- **Feed references early.** Drop screenshots into `design/references/` and say what you like in each.
- **Spec, build, review.** Ten minutes of `spec` saves a redesign.
- **Never type a raw value.** Every color, size, space, radius and duration is a token. After each edit Prelude flags hand-written values and names the token to use.
- **Repeat = global.** Used twice → a component; screens only compose.
- **One motion language, one direction, one accent.**
- **Keep it in sync.** `docs` after each feature or sprint.
- **Brand assets are sacred.** Prelude never redraws a logo.
- **Accessibility is not a phase.** When a rule clashes with a standard, the standard wins.

## Rhythm

| When | Do |
|---|---|
| Once per project | `start` |
| Each new piece | `spec`, build, `review` (or `plan` + `next`) |
| Each feature or sprint | `docs` |
| Product changes direction | `change product`, then the phases it affects |
| Before a release | `review all`, `docs pdf` |

## Files it keeps

`PRODUCT.md` (what the product is) · `IDENTITY.md` (the system) · tokens (path in `IDENTITY.md`) · `design/` (docs, specs, decisions, changelog, PDF, `plan.json` and `PROGRESS.md`) · a short block in `CLAUDE.md`/`AGENTS.md`. Each session opens with `♩ Prelude · <product> v<version>` so you know it is on.
