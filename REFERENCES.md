# Visual references

References are the strongest input a designer has: "this, but for us". Prelude keeps a moodboard per project in `design/references/` and uses it in every phase. Each reference says **what** the user likes about it (an aspect), so a screenshot liked for its typography never drags its colors into the system.

Usage: `ref add <image or URL> [aspects] [note]` · `ref find <id>` · `ref list` · `ref board`

Aspects: `overall` · `typography` · `color` · `layout` · `spacing` · `iconography` · `imagery` · `illustration` · `motion` · `components` · `texture` · `tone` · `logo`. Mark `--avoid` for "not like this".

## add

1. **Ask what they like** if they didn't say: "What do you like here: typography, color, layout, the overall style, something else?" One question, options from the aspects. Also: anything to avoid in it?
2. **Store it** byte-for-byte, with palette extraction:
   ```bash
   python3 <skill>/scripts/refs.py add <image or URL> --aspects typography,color --note "<their words>"
   ```
   Images pasted in chat: save the file first (ask for its path if the session can't), never re-draw or re-create it.
3. **Look at the image** and analyze **only the tagged aspects**, concretely and measurably:

   | Aspect | Write down |
   |---|---|
   | typography | classification (geometric/neo-grotesque/humanist sans, serif type, mono), x-height, contrast, width, terminals, case, tracking, weight contrast between roles, size ratio title/body; 2-3 **candidate families** with confidence (identification from an image is a guess) |
   | color | the extracted palette with shares; temperature, chroma level, light or dark base, how many accents, palette type (COLOR.md) |
   | layout | grid and columns, alignment, density, whitespace share, hierarchy device (size, weight, color, position), asymmetry |
   | spacing | relationship rhythm: tight vs generous, inner vs outer ratio, margins relative to width |
   | overall | closest direction(s) in STYLES.md and the 3-5 traits that make it feel that way |
   | iconography | stroke/fill, weight vs text, corner and cap style, size relative to text |
   | imagery / illustration | photo vs illustration, framing, color treatment, grain, people or objects, mood |
   | motion (video/URL) | physics (springs or curves), verbs, tempo: the closest preset |
   | components | shape, density, states, what's distinctive |

   Save it: `refs.py set <id> --analysis "..."`.
   Done: analysis covers every tagged aspect with concrete values, nothing about untagged ones.

## find (similar)

Look for things like the reference, **for the tagged aspect**:
- **typography:** typefaces in the same classification with similar metrics; for each, license and source (Google Fonts, Fontshare, Adobe Fonts, foundry), free or paid, and the closest free alternative. Web search by text ("fonts similar to <candidate>", "<classification> with large x-height"); never upload the user's image to an external service without asking first.
- **color:** harmony variants from the palette (COLOR.md palette types), and the Fibonacci formula run on its main hue (`fibo_color.py <hue>`).
- **overall / layout / motion:** the STYLES.md direction it belongs to, plus 3-5 live examples found by text search (Awwwards, product sites), each with one line on what matches.
- Save: `refs.py set <id> --similar "..."`. Present as a short list the user can accept or reject.

## list and board

- `refs.py list [--aspect <a>]` shows references with notes, analysis and palette.
- `ref board`: add a `references` card page to `design/doc/content.json` (`source: "../references/references.json"`) and regenerate the doc: the moodboard becomes a page of the system PDF.

## How every phase uses them

- **Before proposing,** each phase runs `refs.py list --aspect <its aspect>` (overall refs always apply) and reads the analysis: typography phase → `typography`; color → `color`; icons → `iconography`; spacing → `spacing`, `layout`; grid → `layout`; motion → `motion`; phase 1 direction → `overall`.
- **Cite them** in the proposal: "Ref 02 (typography): tight neo-grotesque headlines → title tracking -2%, weight 600."
- **Avoid refs** are checked as "not like this" in proposals and in `review-*`.
- **Conflicts** (two refs pulling opposite ways, or a ref vs the product's personality or accessibility): say so and ask which wins; never average them silently.
- **Inspiration, not imitation.** Extract principles and values. Never reproduce a reference's logo, brand marks, distinctive illustrations or a page layout one-to-one; for fonts, propose families the project can license.
