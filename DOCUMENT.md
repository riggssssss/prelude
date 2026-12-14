# Document the design system

Docs make the system outlive its creator. Undocumented, it degrades the moment a second person or agent builds. This mode creates and maintains `design/`: docs and usage guides for foundations, components and patterns, separate from code. Write docs in the user's language.

## Usage

- `document`: everything (Markdown pages + PDF); create missing, update changed.
- `document pdf`: only regenerate the PDF.
- `document component <name>` / `document pattern <name>` / `document guide`: one page.
- `design/` exists and code changed since: use `update` (UPDATE.md).

Documenting an existing coded component: read it fully (props, variants, states, styles), document what it really does. Off-system code is never documented as correct: note in "Pending", propose `review-component`.

Each page has two readers: **usage guide** on top (when and how to use, for whoever designs or builds screens); **spec** below (anatomy, tokens, states, for whoever builds or maintains the component).

## Deliverable: system document (PDF)

Besides the Markdown pages, `document` produces a standalone **brand-guideline style document**: `design/doc/system.pdf` (+ self-contained `system.html`). Clean cards with thin borders, small gray labels, logo construction grid with hatched clear space, large type specimens, palette swatches, type scale, spacing, radii, contrast, motion. It's what you share with people outside the code.

1. Scaffold `design/doc/content.json` from the tokens: `python3 <skill>/scripts/scaffold_doc.py <tokens.json> --title <product> --lang <lang> --out design/doc/content.json` (palette, contrast, type scale, spacing ladder, radius, durations; never overwrites without `--force`). Then add by hand only what tokens can't know: fonts, sample sentence, page intros, brand page, `space-context` and `space-example`, layout devices, motion recipes, component and pattern pages.
2. Logo and symbol: reference the user's original files (copy them byte-for-byte into `design/doc/assets/` or point `src` at their location). Never redraw, trace, simplify or edit them. No file: ask; if none exists, skip the brand page. The script warns when an SVG uses live `<text>` (renders with whatever font is installed) or external references: ask the user for an outlined version instead of fixing it yourself.
3. Icons: `python3 <skill>/scripts/collect_icons.py <src> --root . --out design/doc/icons.json --assets design/doc/assets/icons` collects the icons the code actually uses (local SVGs as-is, Lucide rebuilt from the library's own data, font/system icons by name with use counts). Reference it from an `icons` card with `"source": "icons.json"`.
4. `python3 <skill>/scripts/build_doc.py design/doc/content.json --out design/doc/system.pdf`
5. Check the result visually (open the HTML or PDF); fix overflowing cards by moving them to another page or changing `span`. Every page should be readable at a glance: one idea per page, an `intro` line that says the rule, visuals before tables.

```json
{
  "title": "Halden", "subtitle": "Design system", "version": "v0.1.0", "date": "YYYY-MM-DD", "lang": "es",
  "logo": "assets/logo.svg",
  "fonts": { "sans": "Hanken Grotesk", "mono": "Geist Mono", "import": "<Google Fonts URL or @font-face CSS>" },
  "sample": "<real product sentence for type specimens>",
  "pages": [
    { "title": "Brand", "cards": [
      { "type": "logo", "label": "Logo", "src": "assets/logo.svg", "height": 92, "clearspace": 64 },
      { "type": "logo", "label": "Symbol", "src": "assets/symbol.svg", "span": "third" },
      { "type": "fonts", "label": "Typefaces", "span": "twothirds",
        "items": [{ "family": "Hanken Grotesk", "role": "Primary", "note": "Regular 400 · Medium 500" }] } ] }
  ]
}
```

Top level also takes `logo_height` (cover mark, default 55). Built-in labels (Contents, Recipe, Avoid…) exist in English and Spanish; for any other language add `labels`: `{"Contents": "Sommaire", …}` so nothing shows in English.

**Logos on a big artboard** (common in Illustrator/Affinity exports: a 5906×5906 canvas with a small mark): the document measures the painted area in the browser and crops only the display to it, so size, centering and clear space refer to the mark. The embedded file stays byte for byte; never "fix" the SVG's viewBox.

| Card `type` | Fields |
|---|---|
| `logo` | `src`, `height` (of the painted mark), `clearspace` (px), `max_width`, `variants[]`: `{src, bg, label, height}` (user's own files only: black, white, color) |
| `fonts` | `items[]`: `family`, `role`, `note`, `mono`, `specimen`, `weights[]` (e.g. `[400, 500]`, shown in each weight); `glyphs` (string, or `false`; one family shows its character set by default) |
| `palette` | `colors[]`: `name`, `hex`, `token`, `weight` (relative width) |
| `contrast` | `pairs[]`: `name`, `fg`, `bg` (ratio and level computed) |
| `type-scale` | `rows[]`: `role`, `size`, `lh`, `weight`, `token`, `sample`, `family` |
| `space-ladder` | `levels[]`: `name`, `px`, `example`; `note` |
| `space-context` | `rows[]`: `context` ("Title → subtitle"), `token`, `px` |
| `spacing` | `values[]`: `name`, `px` (raw scale; prefer ladder + context) |
| `radius` | `family`, `values[]`: `role`, `px`, `token`, `use`, `shape` (small · control · input · container · overlay · pill), `nested: {padding}` for concentric demo |
| `space-example` | a real component with redlines: `padding`, `padding_token`, `radius`, `width`, `blocks[]`: `{kind: eyebrow·title·text·chips·buttons·input·image·divider, text, items, gap, gap_token, what}` or `{gap, token, what}` between blocks |
| `layout-devices` | `devices[]`: `kind` (mobile·tablet·desktop), `name`, `margin`, `gutter`, `cols`, `section`; `height` |
| `references` | moodboard: `source` (`../references/references.json`) or `items[]`; `aspect` filter, `cols`, `height`, `lines` (analysis lines shown), `limit` |
| `icons` | `source` (icons.json) or `items[]`; `family`, `size`, `sizes[]` (`{px, text, font}` pairs icon with text), `library` filter, `offset`, `limit`, `note` |
| `motion` | `preset`, `rows[]`: `recipe`, `motion`, `duration`, `easing` (named or `cubic-bezier()`: curve drawn), `curve` [x1,y1,x2,y2] |
| `table` | `columns[]`, `rows[][]` |
| `text` | `title`, `body[]`, `bullets[]`, `do[]`, `dont[]` (a page of only text cards flows from the top, no stretched boxes) |
| `image` | `src`, `caption` |

Every card: `label`, `span` (`full` · `twothirds` · `half` · `third`), optional `rows_span`. Every page: `title`, `intro` (one line: the rule of the page), `cards`. Cover and table of contents are generated; pages are numbered. One idea per page; 1 to 4 cards. Suggested pages: principles, references (moodboard), brand, color, typography, icons, spacing (ladder + text and component context), spacing in context (`space-example` on 1-2 real components), layout per device and radius by role, motion, then one page per key component and pattern (`text` + `image` cards with usage guide and do/don't). Text in the doc's `lang`.

User wants .docx instead: build the same content with the `docx` skill.

## Principles

- **One source of truth.** Values live in `tokens.json`; docs reference token names, never copy values.
- **Document decisions, not only results.** "Primary is S 55 because it covers large areas" survives; "#66AEE3" doesn't explain.
- **Examples before rules.** One do + one don't beats a paragraph [craft, Curtis/EightShapes].
- **Same structure for same page type.**

## Writing the docs

Readers are designers and developers looking something up mid-task. They want the rule, the token and an example.

- **Lead with the rule or answer.** "Buttons use `radius-control`." No run-up ("It's important to note that…", "Let's dive in"), and no closing verdict that repeats the paragraph ("That's what makes it consistent").
- **Plain words, concrete detail.** Write "the card's corners are 13px, the image inside 5px", not "a robust, seamless shape language". Cut stock AI words (crucial, robust, seamless, elevate, delve, pivotal, landscape, testament) and sales tone.
- **No invented contrasts.** Avoid "not just a button, it's an experience". Keep a real contrast that informs ("not 16: body is 17 on iOS").
- **Lists only for real items.** No padding to three items. Bold only for terms a newcomer needs, not every noun. Headings help find things; don't repeat the heading in the first sentence.
- **Protect facts.** Token names, values, numbers, evidence levels, sources and decisions are copied exactly. Editing for style never changes a rule's strength ("must" stays "must").
- **About the subject, not the document.** Skip "this section describes" or "the table below shows". Keep provenance that matters ("measured", "from Figma 2026-12").
- **Check before saving.** Reread each page as its reader. Would a designer find the answer in the first two lines?

English docs and the `humanizer` skill installed: run it on the prose before saving. Code blocks, tokens and paths stay untouched.

## Structure

```
PRODUCT.md
IDENTITY.md                  summary + index, entry point
design/
  README.md                  system usage guide
  tokens/                    tokens.json, tokens.dark.json, tokens.css
  foundations/               typography · color · icons · spacing · grid · motion
  components/<name>.md
  patterns/<name>.md         forms, errors, empty states, loading, navigation...
  screens/<name>.md          optional screen specs
  content/voice-and-tone.md
  decisions/0001-<title>.md
  CHANGELOG.md
  CONTRIBUTING.md
```

## Template: foundation

Summary (3 lines: what and why) · scale or role table by token name · usage rules with evidence level · do/don't pairs · approved exceptions.

## Template: component

```markdown
# <Component>
<What it is, one sentence.>

<!-- Usage guide -->
## When to use
## When not to use         (and what instead, linked)
## How to use              (how many per screen, rank vs others, placement, combinations)
## Examples                (real product cases, screenshot or link, minimal usage code)
## Content                 (max label length, casing, action verb, truncation)
## Do / Don't

<!-- Spec -->
## Anatomy                 (numbered parts, each with size, space, color token)
## Variants                | variant | when | tokens that change |
## Sizes                   | size | height | text | icon | padding |
## States                  rest · hover · focus · pressed · selected · disabled · error · loading
## Behavior and motion     (interaction, keyboard, choreography tokens)
## Accessibility           (role, name, keyboard, focus, measured contrast, touch target)
## Pending                 (code vs system deviations; empty if none)
## Related
## History                 (version + change, linked to CHANGELOG)
```

Variant that exists for one case only = example, not variant.

## Template: pattern

```markdown
# <Pattern>
<Problem solved, one sentence.>

<!-- Usage guide -->
## When it applies
## When not
## Solution                (steps or sketch, components linked)
## Context variants
## Content                 (copy per voice-and-tone)
## Do / Don't
## Product examples

<!-- Spec -->
## Accessibility           (focus, announcements, reading order)
## Motion
## Related
```

Patterns nearly every product needs: forms and validation, error messages, empty states, loading and skeletons, destructive confirmation, notifications, navigation, search and filters, onboarding.

## System usage guide: design/README.md

First page a newcomer (person or agent) reads:
1. What the system is (3 lines), link to `IDENTITY.md`.
2. Start: import tokens (CSS, JSON, platform), where components live in code.
3. Build a screen: find a pattern, compose existing components, missing piece = spec first (`component`), review when done (`review-screen`).
4. Unbreakable rules: tokens only, one primary action per screen, measured contrast, reduced motion.
5. Request a change: link to `CONTRIBUTING.md`.
6. Index: foundations, components, patterns, one line each.

## Voice and tone

`content/voice-and-tone.md`: voice is constant (personality from `PRODUCT.md`); tone shifts with situation (success, error, waiting, destructive). Include 3-5 voice traits as "we are / we are not", tone-by-situation table with examples, product glossary, casing/number/date rules, button formula (verb + object: "Save changes", not "OK").

## Decisions

Non-obvious decision someone could revert unaware gets a short record:

```markdown
# 0001. <Title>
Date: YYYY-MM-DD. Status: accepted | superseded by 000X.
## Context
## Decision
## Consequences
```

## Scale and governance (goes in CONTRIBUTING.md)

**Three token tiers** (OUTPUT.md): primitive → semantic → component. Components never consume primitives. Names `[category]-[role]-[variant]-[state]`, English kebab-case. Component tokens only when a component must be tunable alone.

**Semver for the system** (tokens are an API):
- patch: value fix, same intent (failing contrast).
- minor: new token, component or variant.
- major: rename or remove token/variant, or change meaning.

**Deprecation:** `"$deprecated": "use <replacement>"`, keep ≥ one minor, remove at next major, CHANGELOG entry.

**Contribution:** before a new component or token: solved by existing variant/example? Then no. Used in ≥ 2 places? If not, stays local until it repeats. If created: spec (`component`/`token`), page, CHANGELOG.

## Check

- Pages reference tokens by name; no copied values.
- Every coded component has a page; every page has a real component.
- CHANGELOG covers every change since last version.
- `IDENTITY.md` and `design/README.md` link every page.
- Every component and pattern page has usage guide (when, when not, how, do/don't) plus spec.
