# Phase 1: Product

Visual identity follows product. These answers are inputs to every later phase.

## Budget

Target: 2-3 rounds, at most 8 questions, about 5 minutes of the user's time [ours]. Abandonment climbs after 7-8 minutes and with each question up to ~15 (SOURCES.md). Too short is also a failure: a system built on guesses gets redone. Stop when the product is clear, not when the list ends.

By setup level (CONFIG.md): **express** asks only user and job, platform and direction (1-2 rounds) and infers the rest; **normal** follows this file; **complete** adds the extra questions and confirms every inferred slot.

## Explore first

Read `~/.claude/prelude/taste.md` if it exists (LEARN.md: its traits are "from your style", confirmed, not asked), README, app copy, routes, `package.json` or native project, brand assets, `design/references/`, named competitors, and anything the user already said. Fill every slot you can (table below) as "inferred". Only the rest becomes questions.

## Clarity meter

Phase 1 is a set of slots, not a list of questions.

| Slot | Weight | Asked as |
|---|---|---|
| User and job | 20 | open, one sentence |
| Platform | 10 | options |
| Context of use | 10 | options |
| Density | 10 | options |
| Brand commitments | 10 | yes/no, then files |
| Personality (6 axes) | 15 | inferred, then confirmed |
| References | 10 | images or names, each with why |
| Direction | 15 | pick 1 of 2-3 |

Score: known = full weight, inferred and not yet confirmed = half, unknown = 0. "Open" (user doesn't know) counts as resolved for moving on, not for the score.

Start every round with one status line, in the user's language:

`Product 55% clear · round 2 of ~3 · then: stack, typography… (phase 1 of 9)`

Then one line of what you know so far, so the user can correct it at a glance. The percentage is honest: never inflated, never moved backwards without saying why.

**Order: easy and valuable first.** Confirmations and options before open questions. Progress that moves fast early and slows later keeps people going; the opposite makes them quit (SOURCES.md). Inferences give a real head start: show them as progress already made.

## Question value

Ask a question only if its answer changes a decision in phases 2-8. If every plausible answer leads to the same system, use the default and don't ask.

- **Options over open text.** Give 2-4 concrete options plus "other" (use a choice tool when the harness has one). Open questions go unanswered far more often: ~18% vs 1-2% for closed ones (SOURCES.md). Open text only for user and job.
- **Confirm over ask.** "I read it as serious, contemporary, quiet: right?" costs one glance; six rating scales cost a minute.
- **One topic per question.** No double questions.
- **Each question says why** in a few words: "(sets density and type scale)".

## Rounds

**Round 1: core** (open + options)
1. Who uses it and what job do they come to do? One sentence. What does it do that others don't?
2. Platform: web · iOS · Android · iOS + Android · adaptive (all)?
3. Where is it used and how much fits on a screen? Options mixing context and density, e.g. "desk, long sessions, lots of data" · "phone on the go, short sessions, little per screen" · other.

**Round 2: brand and taste**
4. Existing brand to respect (name, logo, colors, font)? yes → ask for the files · no.
5. 2-3 products they like and one to avoid, each with why; screenshots go to `ref add` tagged by aspect (REFERENCES.md).
6. Personality: propose the six axes inferred from 1-5 as one line (table below); user confirms or corrects only the wrong ones.

| Axis | 1 | 5 |
|---|---|---|
| Tone | serious | playful |
| Era | classic | contemporary |
| Density | airy | dense |
| Temperature | cold, technical | warm, human |
| Expression | quiet, UI disappears | expressive, brand shows |
| Precision | organic, soft | geometric, exact |

**Round 3: direction** ([STYLES.md](STYLES.md))
7. Suggest 2-3 directions that fit personality, job, surface and the `overall` references (one line why, one line risk each). User picks one primary direction and, optionally, one accent trait. Product UI: timeless base, trends in replaceable token layers.

Languages: ask with round 1 as options (one language at launch, built for any · several at launch · includes right-to-left or non-Latin scripts). Default when unanswered: one at launch, built for any, RTL tested (LOCALE.md).

Extra question only for a material gap: accessibility needs (older users, low vision, CVD), technical limits.

## After each reply, close the gaps

One answer often covers several questions; sometimes only one.
1. Map the reply to every slot: answered, partly (vague, or inferred and unconfirmed), not answered.
2. Update the meter and the "what I know" line.
3. Re-ask only the missing slots that still change decisions, sharper than before (options, an example, never the same wording). They go first in the next round and count toward its 3.
4. Nothing missing: say so and move on. No re-ask for its own sake.
5. Skipped twice or "don't know": mark "open" in `PRODUCT.md`, fill from the direction's defaults, continue.

**Good enough.** At 80% with user, job and platform known, offer to move on: the rest is filled from the direction's defaults and marked "inferred" in `PRODUCT.md`. The user can always say "go on" earlier; then do the same.

## Product to system (starting points, not laws)

| Parameter | Affects |
|---|---|
| high density | short type scale, `--density high`, spacing base 8, more columns |
| low density | more display steps, `--density low`, spacing base 13 or 21 |
| high expression | more chroma, display face with character, visible radii |
| low expression | neutrals dominate, one scarce accent |
| geometric | geometric/grotesque sans, radii 3 to 5, straight-cap icons |
| organic | humanist sans or serif, radii 13 to 21, round-cap icons |
| warm | hues 0 to 60°, warm-tinted neutrals |
| cold | hues 180 to 260°, cool-tinted neutrals |
| outdoor / bright light | text contrast 7:1, avoid light grays |
| night / long sessions | first-class dark mode, not an inversion |

Hue/temperature link is cultural convention [craft], not perceptual law. Brand wins.

## Write PRODUCT.md

Project root. Same headings as `impeccable` so both skills share it. Update if exists.

```markdown
# Product

<!-- impeccable:product-schema 1 -->

## Platform
web | ios | android | adaptive

## Users
## Product Purpose
## Positioning
## Operating Context
## Capabilities and Constraints
## Brand Commitments
## Product Principles
## Accessibility & Inclusion
## Visual Personality
[Six axes with values, density, references with why. Direction + accent trait + why.]
## Stack
[Phase 1b, STACK.md.]
```

Omit empty sections. `Visual Personality` is ours; `impeccable` ignores it safely.
