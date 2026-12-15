# Sources and evidence levels

Tell the user which level backs a value.
- **measured**: published experiments or data.
- **standard**: norm or platform guideline (WCAG, Apple, Google). Mandatory or strong convention, not necessarily experimental.
- **craft**: established design/typography practice, no experiment behind it.
- **ours**: this skill's rule, chosen for Fibonacci consistency.

## Perception and proportion

| Rule | Level | Source |
|---|---|---|
| Perceived difference ~ ratio, not subtraction; justifies geometric scales | measured | Weber-Fechner (Fechner 1860) |
| Golden-rectangle preference unreliable; 1.5 or 1.6 do as well; high individual variation | measured | Green, *Perception* 24 (1995); McManus (1980); Boselie (1992); McManus, Cook & Hunt (2010) |
| Fibonacci as proportion system | ours | consecutive ratio → φ; value is consistency |
| Fibonacci sequence | standard | OEIS A000045 |
| Golden angle 137.5° | ours | 360°/φ²; max separation of successive hues, as in phyllotaxis |

## Typography

| Rule | Level | Source |
|---|---|---|
| Measure 45-75, 66 ideal | craft | Bringhurst, *The Elements of Typographic Style* |
| ~55 cpl easiest on screen; 100 cpl faster, same comprehension | measured | Dyson & Kipping (1998); Dyson & Haselgrove, *IJHCS* 54 (2001); Dyson (2004) |
| Text survives 1.5 line height | standard | WCAG 2.2 1.4.12 |
| Resize text, zoom | standard | WCAG 2.2 1.4.4 |
| Double-stranded modular scale | craft | Tim Brown, "More Meaningful Typography", A List Apart (2011) |
| Line height = next step; big titles grow one step per class | ours | derived from 13/16 × φ |
| CSS reference pixel = visual angle | standard | CSS Values and Units, reference pixel |
| Body 17pt iOS, 16sp Android, 13pt macOS, 14px Fluent | standard | Apple HIG; Material 3; Fluent 2 type ramp |

## Color

| Rule | Level | Source |
|---|---|---|
| Primary S 55 B 89, text S 89 B 55 | craft | averlo.co, "Fibonacci colour formula", steps 1-2 |
| Background S 3 B 97, accents, neutral ramps L = 100 − F and 13 + F | ours | steps 3-4 of averlo not read |
| Large areas look lighter and more colorful | measured | Xiao et al., *Color Res. Appl.* 35(4) 2010, 37(1) 2012 |
| Similar hue + lightness contrast preferred | measured | Schloss & Palmer, *Atten. Percept. Psychophys.* 73 (2011) |
| Wheel harmonies | craft | Itten, *The Art of Color* (1961) |
| 60/30/10; 55/34/8/3 | craft / ours | interior design; Fibonacci version |
| OKLCH ~ perceptually uniform | measured | Ottosson (2020) |
| 4.5:1 text, 3:1 large text and UI | standard | WCAG 2.2 1.4.3, 1.4.11 |
| Not color alone | standard | WCAG 2.2 1.4.1 |
| APCA | draft standard | WCAG 3 draft |
| ~8% men, ~0.5% women CVD | measured | clinical prevalence, N. European ancestry |

## Spacing and radius

| Rule | Level | Source |
|---|---|---|
| Inset, squish, stretch, stack, inline | craft | Nathan Curtis, "Space in Design Systems", EightShapes (2016) |
| Space above heading > below; heading spacing > paragraph spacing | craft | Butterick, *Practical Typography*, "Space above and below" |
| Proximity ladder: each relationship level = next Fibonacci step | ours | Gestalt proximity + Weber-Fechner ratio perception |
| Layout spacing scales per window class, components fixed | ours | consistent with Material 3 margins growing by window class |
| iOS layout margins 16pt compact / 20pt regular | standard | UIKit default layout margins |
| Material 3 margins 16dp compact / 24dp medium+ | standard | Material 3 layout, window size classes |
| Trim half-leading when measuring text spacing | standard | CSS Inline Layout 3 `text-box-trim` |
| Radius by role, concentric nesting (outer − padding) | standard + geometric fact | Apple WWDC25 "Get to know the new design system": fixed, capsule, concentric ("concentric shapes calculate their radius by subtracting padding from the parent's"); SwiftUI `ConcentricRectangle`, `concentric(minimum:)`. Equal-gap proof: SPACING.md 6.1 |
| Capsules for touch and standout actions; rounded rectangles for small/medium desktop controls | standard | Apple WWDC25 session 356 |
| Shape scale with role defaults: extra-small 4, small 8, medium 12, large 16, extra-large 28, full | standard | Material 3 tokens (`md.sys.shape.corner.*`, Flutter gen_defaults shape.json) |
| Curved contours preferred over sharp ones | measured | Bar & Neta, *Psychological Science* 17(8) (2006); about objects, not UI; says nothing about how much radius |
| Continuous corners: CSS `corner-shape: superellipse()/squircle` | standard | CSS Borders 4; Chrome intent to ship (2025) |

## Icons, touch, structure

| Rule | Level | Source |
|---|---|---|
| Grid 24, live area 20, stroke 2 | standard | Material Symbols; Lucide |
| Icon weight = text weight | standard | Apple SF Symbols |
| Reach time vs size and distance | measured | Fitts (1954) |
| ~9.2mm min thumb target | measured | Parhi, Karlson & Bederson, MobileHCI (2006) |
| 44pt, 48dp, 24px AA, 44px AAA | standard | Apple HIG; Material 3; WCAG 2.2 2.5.8, 2.5.5 |
| Unlabeled icons misread | measured | Nielsen Norman Group icon usability studies |
| Proximity groups | measured | Gestalt, Wertheimer (1923) |
| Decision time ~ log(options) | measured | Hick (1952); Hyman (1953) |
| F-pattern on text pages | measured | NN/g eye tracking (2006, rev. 2017) |
| Window classes 600/840/1200/1600 | standard | Material 3 window size classes |

## Motion

| Rule | Level | Source |
|---|---|---|
| ~100ms instant; 0.1/1/10s limits | measured | Miller (1968); Card, Moran & Newell (1983); Nielsen (1993) |
| < ~400ms keeps flow | measured | Doherty & Thadani, IBM (1982) |
| Duration differences < ~10-20% hard to perceive | measured | Grondin, "Timing and time perception", *Atten. Percept. Psychophys.* 72 (2010) |
| 89 · 144 · 233 · 377 · 610ms | ours | Fibonacci fitted to thresholds above; value is step separation, not φ itself |
| Material preset easings, shared axis, fade-through, container transform | standard | Material 3 motion guidelines |
| Motion presets as coherent languages | ours | one physics family, few verbs, one transition per navigation type |
| Press 100-160ms, UI < 300ms, ease-out default, never ease-in for responses | craft | Emil Kowalski (`emil-design-eng`) |
| Interruptible springs for gestures | standard | Apple, *Designing Fluid Interfaces*, WWDC 2018 (`apple-design`) |
| Animate only transform/opacity | standard | browser rendering docs (compositor) |
| Reduced motion, flashes, pause | standard | WCAG 2.2 2.3.1, 2.2.2, 2.3.3; `prefers-reduced-motion` |

## Docs and scale

| Rule | Level | Source |
|---|---|---|
| Component docs: intro, examples, design guidelines, code | craft | Nathan Curtis, EightShapes, *Documenting Components* |
| Primitive / semantic / component token tiers | craft | Figma, *Design token architecture*; Adobe Spectrum Design Data; Curtis, *Naming Tokens* |
| `$value` / `$type` format | standard | W3C Design Tokens Community Group format |
| Tokens as API, semver, deprecation | craft | design-system practice; semver.org |
| Discover, define, structure, design, hand off, QA | craft | product design practice |

## Directions and trends

| Rule | Level | Source |
|---|---|---|
| Style catalog (minimalism, glass, neubrutalism, bento, Y2K, etc.) | craft | `ui-ux-pro-max` skill style database (nextlevelbuilder); industry trend roundups 2026 |
| Liquid Glass: translucent material, color sparing in controls, content shines through | standard | Apple, Liquid Glass overview and newsroom (June 2025) |
| Generic AI-design defaults to avoid | craft | Anthropic `frontend-design` skill |
| Juries value consistency and detail over number of effects | craft | Awwwards SOTY analyses (e.g. Digidop) |
| Mapping directions to system knobs; timeless base + trend layers | ours | |

## Overlays and code

| Rule | Level | Source |
|---|---|---|
| Sheet close threshold 0.25, snap points, drag to dismiss | craft | Vaul (Emil Kowalski) defaults |
| M3 bottom sheet: 28dp top corners, drag handle, scrim | standard | Material 3 sheets, Compose `BottomSheetDefaults` |
| iOS detents medium/large, grabber not restylable | standard | UIKit `UISheetPresentationController`, SwiftUI `presentationDetents` |
| Don't animate blur radius; animate opacity | standard | Chrome "Animating a blur"; Motion performance tier list |
| Smooth scroll on native scroll: lerp 0.1 default, respects reduced motion, nested scroll and anchors opt-in, one RAF with GSAP/Motion | standard | Lenis README (darkroomengineering/lenis, v1) |
| Drag must have a single-pointer alternative | standard | WCAG 2.2 2.5.7 Dragging Movements |
| Compound components, no boolean props, children over render props | craft | Vercel `composition-patterns` skill |
| Components own no outer margin; layout primitives | craft | design-system practice (Curtis stack/inline) |

## Structure, clutter, friction

| Rule | Level | Source |
|---|---|---|
| Clutter = excess items or organization that degrade task performance; from feature density and edges | measured | Rosenholtz, Li & Nakano, *J. Vision* 7(2) (2007); Henderson et al. (2009) |
| First impressions in ~50ms, stable | measured | Lindgaard et al., *Behaviour & IT* 25(2) (2006) |
| Low complexity + high prototypicality = most appealing | measured | Tuch et al., *IJHCS* 70(11) (2012) |
| Complexity predicts appeal more than colorfulness; preferences vary by demographics | measured | Reinecke et al., CHI 2013; Reinecke & Gajos, CHI 2014 |
| Beauty raises perceived usability (direction debated) | measured | Tractinsky et al., *Interacting with Computers* 13 (2000); Kurosu & Kashimura (1995) |
| Common region; uniform connectedness | measured | Palmer, *Cognitive Psychology* 24 (1992); Palmer & Rock, *Psychon. Bull. Rev.* 1 (1994) |
| F-pattern without cues; layer-cake scanning with good headings | measured | NN/g eyetracking (2006, 2017) |
| Working memory ~4 chunks | measured | Cowan, *Behav. Brain Sci.* 24 (2001) |
| Choice time grows log with options; weak for familiar scanned lists | measured (lab) | Hick (1952), Hyman (1953) |
| Defaults strongly steer choices | measured | Johnson & Goldstein, *Science* 302 (2003) |
| Progressive disclosure by observed usage | standard | NN/g, "Progressive Disclosure" |
| Response limits 0.1 / 1 / 10s | standard | Nielsen, *Usability Engineering* (1993) |
| Embellished charts more memorable, not more accurate | measured | Bateman et al., CHI 2010 |
| Objects first (OOUX); LATCH; Tesler's conservation of complexity | craft | Prater; Wurman, *Information Anxiety* (1989); Tesler |

## Interview UX

| Rule | Level | Source |
|---|---|---|
| Progress indicators don't reduce drop-off on average; fast-then-slow helps, slow-then-fast hurts | measured | Villar, Callegaro & Yang, *Social Science Computer Review* 31(6) (2013), meta-analysis of 32 experiments |
| Real head start increases persistence toward a goal | measured | Nunes & Drèze, *J. Consumer Research* 32(4) (2006); Kivetz, Urminsky & Zheng, *J. Marketing Research* 43 (2006) |
| Abandonment rises after 7-8 minutes and with each question up to ~15 | measured (vendor data) | SurveyMonkey, ~100k surveys |
| Open questions ~18% item nonresponse vs 1-2% closed; higher with burden | measured (one panel) | Pew Research Center, "Why do some open-ended survey questions result in higher item nonresponse rates" (2021) |
| Visibility of system status | standard | Nielsen, 10 usability heuristics |
| Budget 2-3 rounds, ≤ 8 questions, clarity meter, good enough at 80% | ours | from the above |

## Type for apps

| Rule | Level | Source |
|---|---|---|
| iOS text styles: body 17/22, headline 17 semibold, title1 28, large title 34 | standard | Apple HIG, Typography, "Specifications" |
| Material 3 type scale: body 16/24 and 14/20, title 22, 16, 14; headline 24-32 | standard | m3.material.io, Typography, type scale tokens |
| Line spacing ≥ 1.5 within paragraphs (AAA); content must survive a user-set 1.5 (AA) | standard | WCAG 2.2, 1.4.8 and 1.4.12 |
| Operate surfaces: item title = UI size by weight, screen title ≤ 34 | ours | from the above |

## Stable layout

| Rule | Level | Source |
|---|---|---|
| Expert selection relies on spatial memory of where items were | measured | Cockburn, Gutwin & Greenberg, "A predictive model of menu performance", CHI 2007 |
| Pointing time grows with distance and shrinks with target size | measured | Fitts, *J. Experimental Psychology* 47(6) (1954) |
| Shifts within 500 ms of input are excluded from CLS; a shift is bad when unexpected | standard | web.dev, "Cumulative Layout Shift"; MDN `LayoutShift.hadRecentInput` |
| Segments usually equal width; keep segment and title widths consistent | standard | Apple HIG, Segmented controls |
| Tabular figures give every digit the same advance | standard | OpenType `tnum`; MDN `font-variant-numeric` |
| Reserve bold width with a hidden bold copy | craft | CSS-Tricks, "When you change the font-weight" |
| Ten stability rules and `check_shift.py` | ours | from the above |

## Touch and hover

| Rule | Level | Source |
|---|---|---|
| `hover` and `pointer` media features describe the primary input; touch reports `hover: none` | standard | MDN, `@media (hover)`, `@media (pointer)` |
| Content shown on hover or focus: dismissible, hoverable, persistent | standard | WCAG 2.2, 1.4.13 Content on Hover or Focus |
| Touch browsers emulate hover on tap; `:active` on iOS needs a touch listener | standard | Apple, Safari Web Content Guide, "Handling events" |
| Hover state layers for pointer input; pressed state for touch | standard | Material 3, States |
| Tailwind v4 applies `hover:` only inside `@media (hover: hover)` | standard | Tailwind CSS v4 upgrade guide |
| Seven touch rules | ours | from the above |

## Languages and locales

| Rule | Level | Source |
|---|---|---|
| Expansion from English: ≤10 chars 200-300%, 11-20 180-200%, 21-30 160-180%, 31-50 140-160%, 51-70 151-170%, >70 130%; non-Latin scripts often taller | standard | W3C, "Text size in translation" (IBM figures) |
| Plural categories per language (zero, one, two, few, many, other) | standard | Unicode CLDR, Language Plural Rules |
| String Catalogs with plural and device variants | standard | Apple, "Localizing and varying text with a string catalog"; WWDC23 10155 |
| Double-length, right-to-left and accented pseudolanguages | standard | Apple, Xcode help, "Test localizations" |
| Per-app language (Android 13+), `localeConfig`; pseudolocales `en-XA`, `ar-XB` | standard | Android Developers, "Per-app language preferences", "Test your app with pseudolocales" |
| gen-l10n with ARB and ICU plural/select | standard | Flutter docs, "Internationalizing Flutter apps" |
| Separate URL per language, hreflang listing itself and all others, `x-default`; no automatic redirects | standard | Google Search Central, "Managing multi-regional and multilingual sites", "Tell Google about localized versions" |
| Mirror directional icons; not media controls, clocks, checkmarks | standard | Material, Bidirectionality; Microsoft, Mirroring; Adobe Spectrum, Bi-directionality |
| Eleven locale rules, hook check for left/right | ours | from the above |

## Plans and review order

| Rule | Level | Source |
|---|---|---|
| Evaluate in two passes: first learn the flow, then inspect elements; 3-5 independent evaluators; one finds ~35% | standard | NN/g, Moran & Gordon, "How to Conduct a Heuristic Evaluation" (2023); Nielsen & Molich, CHI 1990 |
| Severity 0-4 from frequency, impact, persistence; one evaluator's ratings unreliable, mean of 3 satisfactory | standard | Nielsen, "Severity Ratings for Usability Problems", NN/g (1994) |
| Interface inventory: one instance of each pattern, grouped by category, then merge, keep or remove | craft | Frost, *Atomic Design*, ch. 4 (2016) |
| Components emerge from real screens; pages and parts designed together | craft | Frost, *Atomic Design*, ch. 2-4 |
| Prioritize by top tasks: ~10 tasks matter most; improving tiny tasks can worsen the whole | craft | McGovern, *Top Tasks* (2018) |
| Design QA as a final check, separate from ongoing review; compare build against spec, file by severity, verify fixes | craft | HubSpot Product Blog, "Avoid design debt with better design QA" |
| Long work across sessions: feature list in JSON (less likely overwritten than Markdown), progress file, read state first, one feature at a time, mark passing only after end-to-end testing | craft | Anthropic Engineering, "Effective harnesses for long-running agents" (2025) |
| Shell first, journey order, fix at the source, one item per step | ours | from the above |

## Skills consulted

`impeccable` 4.1.1 (product before design, `PRODUCT.md`, roles, evidence-based checks; we write its `PRODUCT.md`) · `writing-for-agents` (mattpocock/skills: structure, exit criteria, disclosed reference) · `caveman` (terse style) · `emil-design-eng`, `apple-design`, `animation-vocabulary` (motion).
