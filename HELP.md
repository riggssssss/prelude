# Help

One-shot reference card. Show it in the user's language, as is, then stop: don't start any mode. Prefix it with the project status when it applies.

## Project status (first, if it applies)

Check quickly, no deep scan:
- `IDENTITY.md` exists? Read its header: version, `Synced with:` commit and date, tokens path, open decisions count.
- Commits since the sync: `git rev-list --count <synced>..HEAD`.
- `design/doc/system.pdf` exists?
- `design/plan.json` exists? `python3 <skill>/scripts/plan.py status`, last line only.

Then one line of status and one suggested next command:
- no `IDENTITY.md`, no UI code → "No system yet: start with `/prelude init` (or `init express`)."
- no `IDENTITY.md`, UI code → "UI without a documented system: `/prelude extract`."
- plan with open items → its status footer: "Review · 3 of 9 done… Next: Settings → `/prelude next`."
- commits since sync > 0 → "N commits since last sync: `/prelude update`."
- open decisions → "N open decisions in IDENTITY.md: `/prelude phase <name>` to close them."
- else → "System up to date (vX, synced <date>)."

## Card

### Start

| Situation | Command |
|---|---|
| New project | `/prelude init`: asks express, normal or complete first. Shortcuts: `init express`, `init complete` |
| Existing project | `/prelude extract` (document what exists, gentle cleanup, nothing looks new) |
| Design lives in Figma | `/prelude figma pull <url>`, then `extract` |
| Not sure | `/prelude` (decides for you) |
| Have images you like | `/prelude ref add <image> <aspect>` (typography, color, overall...), anytime, even before `init` |

### Build

| When | Command |
|---|---|
| Before a new component | `/prelude component <name>` |
| Before a new screen or flow | `/prelude screen <name>` |
| A problem that repeats (forms, errors, empty states) | `/prelude pattern <name>` |
| Plan what to build, in order | `/prelude plan` (shell, main screens, secondary, states, consistency) |
| After building | `/prelude review-screen` · `/prelude review-component` (path, name, or nothing: it infers) |
| Review one part of a screen | `/prelude review-block checkout/summary` (or just `hero`) |
| Review the whole app, screen by screen | `/prelude review-all`, then `/prelude next` (or "sigue") each time |
| Continue where you left off, any session | `/prelude next` |

### Maintain

| When | Command |
|---|---|
| Need a value the system lacks | `/prelude token add <name>` |
| Change, rename or retire a token | `/prelude token change\|rename\|deprecate <name>` |
| Change part of the system (color, type...) | `/prelude phase <name>` |
| Share components with other projects (library like shadcn/ui) | `/prelude library`, then `/prelude library add <component>` one by one |
| Change one setting (smooth scroll, button shape, density, motion preset...) | `/prelude config` to list, `/prelude config <key> <value>` to change |
| After a batch of changes | `/prelude update` |
| Docs, usage guides, PDF | `/prelude document` · `document pdf` · `document component <name>` |
| Sync designers' Figma | `/prelude figma push <url>` |
| Find things like a reference | `/prelude ref find <id>` |
| Moodboard page in the PDF | `/prelude ref board` |
| This card | `/prelude help` |

Phases: `product` · `stack` · `typography` · `color` · `icons` · `spacing` · `grid` · `motion`.

### Good practices

- **Feed references early.** Drop screenshots into `design/references/` and say what you like in each ("the typography", "the overall feel"). Every phase reads them; "avoid" ones too.
- **Product before pixels.** Spend time on phase 1: concrete user, real context, personality at the extremes, references with why. It decides everything else.
- **Spec, build, review.** Every new component or screen: `component`/`screen` → build → `review-*`. Ten minutes of spec saves a redesign.
- **Never type a raw value.** Color, size, space, radius, duration: always a token. Missing one is a signal: `token add`, not a hand-written number.
- **Reuse before creating.** Check `design/components/` first; a variant beats a new component.
- **Repeat = global.** Used twice → component in `ui/` or `patterns/`; screens only compose. Overlays always through the global Sheet/Dialog.
- **Pick spacing by relationship**, not by eye: "title to subtitle" is `space-related`, always.
- **One motion language.** Don't mix springs and curves, or bounce and calm; change the preset if the feel is wrong.
- **One direction, one accent.** Timeless base for product UI; trends in swappable layers.
- **Keep it in sync.** Run `update` after each feature or sprint; the PDF regenerates with it.
- **Brand assets are sacred.** Give Prelude the original logo and icon files; it never redraws them.
- **Accessibility is not a phase.** Contrast, touch targets and reduced motion are checked everywhere; when a rule clashes with a standard, the standard wins.

### Rhythm

| Cadence | Do |
|---|---|
| Once per project | `init` or `extract` |
| Every new piece | `component` / `screen` / `pattern`, then `review-*` |
| Every feature or sprint | `update` (docs + PDF) |
| When the product changes direction | `phase product`, then the phases it affects |
| Before a release | `review-all` (or `review-screen` on key screens), `document pdf` |

### Files it keeps

`PRODUCT.md` (what the product is) · `IDENTITY.md` (the system, read before any UI work) · `design/plan.json` + `design/PROGRESS.md` (the queue and its log, when there is a plan) · tokens (path in `IDENTITY.md`) · `design/` (docs, components, patterns, decisions, changelog, PDF) · a short block in `CLAUDE.md`/`AGENTS.md` that keeps every session on the system.
