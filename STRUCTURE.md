# Structure, clutter and friction

Structure comes before style. A screen with the right content model, one clear hierarchy and honest groups looks calm even in plain gray boxes. A screen without them looks noisy whatever the palette. Work in this order: content model, ranking, grouping, layout, then style.

## 1. Model the content

- **Objects first** [craft, OOUX, Sophia Prater]. List the things the user deals with (project, invoice, message), their attributes, their relationships and the actions on each. Screens are views of objects. The same object looks and behaves the same everywhere: one card, one row, one detail page.
- **Pick the organizing axis from the task** [craft, Wurman's LATCH]: Location, Alphabet, Time, Category, Hierarchy (magnitude). A timeline sorts by time, a catalog by category, a leaderboard by magnitude. The default sort is the user's most common question, never the database order.
- **Rank everything on the screen** by importance to the job (SCREEN.md step 3). The rank decides size, position and contrast. Two items with the same rank look the same.

## 2. Hierarchy

- **One primary per view:** one primary action, one focal element. Everything else is secondary or tertiary.
- **Three levels of emphasis are enough:** primary, secondary, tertiary. A fourth level usually means something should go.
- **Signals:** size, weight, contrast, color, position, space around. Change one or two signals per level; changing all of them at once shouts.
- **Position is free emphasis.** Top and left get read first in left-to-right scripts. Without strong cues people scan in an F shape. With clear, front-loaded headings they scan the headings only (the "layer cake"), the most effective way to scan [measured, NN/g eyetracking]. So write headings that say what's below, and put the key word first.
- **Blur test:** blur or squint at the screen. You should still see the primary, then the groups, in rank order.

## 3. Grouping

People see groups before they read [measured, Gestalt research]. Use the cheapest cue that works, in this order:

| Cue | Principle | Cost in noise |
|---|---|---|
| Space | proximity (SPACING.md ladder) | none |
| Alignment | continuity: shared edges read as one structure | none |
| Same style | similarity | low |
| Shared background | common region [measured, Palmer 1992] | low |
| Border or divider | common region | medium |
| Shadow or elevation | figure-ground | high |
| Connector line | uniform connectedness [measured, Palmer & Rock 1994] | high, use for real links only |

Rules:
- **A container must earn its border.** If space already separates the group, the border is noise. No card inside a card unless the inner one is a different object.
- **One cue per boundary.** Background and border and shadow on the same card is triple-counting.
- **Dividers or space, not both.** Space between groups larger than space inside them (SPACING.md "inner < outer") usually removes the need for lines.
- **Shared edges.** Few alignment lines per screen; every element starts on one of them. Each new edge adds noise.

## 4. Clutter

Clutter is "excess items, or their representation or organization, that degrade performance at some task" [measured, Rosenholtz et al. 2007]. It comes from density of color, contrast, texture and edges. First impressions form in about 50ms, and **lower visual complexity plus a familiar layout** is judged more appealing [measured, Lindgaard 2006; Tuch 2012; Reinecke 2013, where complexity mattered more than colorfulness]. Those judgments carry over to perceived usability and trust [measured, Tractinsky 2000; the direction of the effect is debated].

Common sources, and the fix:

| Source | Fix |
|---|---|
| border + background + shadow stacked | one cue (section 3) |
| many type sizes, weights or colors in one region | ≤ 3 sizes and 2 weights per region; color only for meaning |
| an icon on every label | icons only where they speed recognition (actions, status, nav) |
| equal emphasis everywhere | rank, then demote |
| labels repeating what the value says ("Email: name@x.com" under an "Email" heading) | drop the redundant label |
| permanent help text, hints, badges | show on demand or on error |
| chrome repeated per item (buttons on every row) | act on selection or in a menu; on hover only for pointer devices, with a touch path (TOUCH.md) |
| decoration with no job | remove; keep one signature moment (STYLES.md) |
| many accent colors | one accent; semantic colors only for state |

Tools, in order: **remove, merge, demote, hide** (progressive disclosure). Disclose by real usage: the first level holds what most people need most of the time, and the way to the second level is obvious [standard, NN/g progressive disclosure]. Over-hiding has a cost too: a hidden option is an option people don't find.

**Delete test:** remove an element in your head. If nobody would miss it, delete it.

## 5. Friction

Friction is every bit of effort between intent and result: decisions, typing, waiting, reading, recovering. Remove bad friction; keep good friction.

Remove:
- **Smart defaults.** Most people keep the default [measured, Johnson & Goldstein 2003]. Pick the default that's right for most, and make it easy to change.
- **Infer before asking:** location, locale, the last value used, data the system already has. Every field must change something.
- **Fewer, clearer choices.** Decision time grows with the number of options (Hick-Hyman) [measured in the lab; in UI it holds for unfamiliar choices, while people scan familiar lists]. Group and order long lists rather than only cutting them.
- **Undo over confirm** for reversible actions. Confirmation dialogs get clicked through.
- **Keep context:** inline edit, sheets over full pages, preserve scroll and input on back.
- **Feedback within 0.1s** for every action; a skeleton or progress indicator beyond 1s [standard, Nielsen response-time limits 0.1 / 1 / 10s].
- **Complexity is conserved** [craft, Tesler's law]: what the user doesn't do, the system must. Move it to the system, not to a help page.

Keep or add (good friction): destructive or irreversible actions (type the name, hold to delete), payments, permissions, anything where a slip costs more than a pause.

## 6. Data

| Shape | Use |
|---|---|
| table | many items, many comparable attributes, scanning and sorting |
| list | items with 1-3 attributes, scanned top to bottom |
| cards | visual items (images), or items with different shapes |
| detail page | one item in depth |
| chart | trend, comparison, part-to-whole, where the shape matters more than the values |

Tables [craft, typographic practice]:
- Text left-aligned, numbers right-aligned with tabular figures, so digits line up. Headers align like their column.
- Units in the header, not in every cell. Same precision down a column.
- Light horizontal rules or zebra, not both; no vertical rules unless columns crowd.
- Sticky header, a sensible default sort, the key column first.
- Row height from the density setting (SPACING.md), at least the touch target on touch screens.

Numbers: round to what helps decide (1.2k, not 1,234.56 in a summary). Show change with sign and direction, not color alone.

Charts: maximize data, drop decoration that hurts reading (heavy grids, 3D, background images). Embellishment can make a chart easier to remember but not easier to read accurately [measured, Bateman et al. 2010]: only for one-off editorial charts, never in dashboards. For palettes and marks use the `dataviz` skill when installed.

States are structure too: empty, loading, error, partial, long content (SCREEN.md step 5).

## 7. How structure feels

| Trait | Usually reads as | Evidence |
|---|---|---|
| low complexity, familiar layout | trustworthy, easy, appealing | measured (Tuch 2012, Reinecke 2013) |
| clutter, competing emphasis | effortful, stressful, cheap | measured for effort (Rosenholtz 2007); "cheap" is craft |
| generous space, few elements | calm, premium, confident | craft (editorial and luxury practice) |
| dense, aligned, tabular | efficient, professional, for experts | craft (pro tools, finance) |
| strict grid and alignment | ordered, reliable, technical | craft (Swiss style) |
| broken grid, overlap | energetic, editorial, risky | craft |
| curved shapes, soft corners | friendly, safe | measured preference for curves (Bar & Neta 2006); "friendly" is craft |
| one strong focal point | clear, intentional | craft |

Preferences shift with age, gender, education and culture [measured, Reinecke & Gajos 2014]. The personality in `PRODUCT.md` decides which feeling to aim for.

## 8. Checks

Run these in `review-screen` and before handing off a `screen` spec:
1. **Blur:** primary, then groups, in rank order.
2. **5 seconds:** someone who looks for 5 seconds can say what the screen is for and what to do.
3. **Count:** primary actions (1), emphasis levels (≤ 3), type sizes per region (≤ 3), accents (1), boundary cues per group (1), alignment edges (few).
4. **Delete:** each element justifies itself.
5. **Friction:** fields that change nothing, confirms that could be undos, choices without a default.
