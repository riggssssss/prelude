# Settings and setup levels

Many choices have a sensible default. A setting is a choice that can change later without redoing a phase. All settings live in the `## Settings` table of `IDENTITY.md` (key, value, source: asked or default).

## 1. Setup level (asked at the start of `init`)

Ask once, before phase 1, in the user's language, with the steps and a rough time for each level [time is ours, an estimate]:

| Level | What gets asked | Settings | Rough time |
|---|---|---|---|
| **Express** | product essentials (user and job, platform, direction), stack confirmation; phases 2-7 in one proposal, one approval round | all defaults from the direction | ~10 min |
| **Normal** (recommended) | phase 1 as in PRODUCT-BRIEF.md; one proposal per phase with only the 1-2 decisions that change the result | defaults, listed so they can be changed | ~25 min |
| **Complete** | every phase in full, plus the advanced settings below, each with options and a recommendation | all asked | ~45 min |

`start express` and `start complete` skip the question. Every level writes the same files and passes the same checks. A level only changes how much is asked; anything not asked gets the direction's default and is marked "default" in Settings.

## 2. Settings registry

| Key | Values | Default | Phase | Asked in |
|---|---|---|---|---|
| `density` | low · medium · high | from PRODUCT.md | 1, 5 | all |
| `type.surface` | operate · read · persuade | from PRODUCT.md (apps: operate) | 2 | never asked, shown in the proposal |
| `type.base` | 16 web · 17 iOS · 16 Android | platform | 2 | complete |
| `type.scale` | φ-steps per role | TYPOGRAPHY.md | 2 | normal, complete |
| `color.hue` | 0-360 | asked | 3 | all |
| `color.dark` | first-class · inverted · none | first-class | 3 | complete |
| `icons.family` | library or spec | direction | 4 | normal, complete |
| `shape.family` | sharp · soft · round | personality | 5 | normal, complete |
| `shape.buttons` | rounded · capsule | platform and density | 5 | complete |
| `shape.corner` | circular · continuous | circular (web), continuous (iOS) | 5 | complete |
| `space.base` | Fibonacci · ×4 | platform | 5 | complete |
| `overlay.compact` | bottom sheet · dialog | bottom sheet | 6 | complete |
| `overlay.scrim` | dim · dim + blur | dim | 6 | complete |
| `motion.preset` | Calm · Fluid · Material · Snappy · Playful · Cinematic | 2 suggested | 7 | all |
| `motion.press` | scale + color · color only | from preset | 7 | complete |
| `scroll.mode` | native · smooth | native (apps), suggested smooth for portfolio/editorial | 7 | normal (web), complete |
| `scroll.lerp` | 0.07-0.15 | 0.1 | 7 | complete |
| `doc.lang` | language | user's | 8 | never asked |
| `edit-check` | on · off | on | 8 | never asked: after each UI edit, a hook flags hand-written values and names the token |

## 3. `config` mode

- `config`: show the Settings table (value, asked or default) and what each one changes.
- `config <key> <value>`: check the value against the system rules, then change everything that depends on it in one batch: `tokens.json`, generated platform files (`build_tokens.py`), code foundations (ARCHITECTURE.md), `IDENTITY.md`, the doc page. Log it in `design/CHANGELOG.md` (minor version) and offer `update`.
- A change that touches many screens (`shape.family`, `density`, `motion.preset`) lists the affected files first and waits for approval.
