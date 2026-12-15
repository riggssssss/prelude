# Design a screen or flow

Product design starts at the problem, not the UI. Discover, define, structure, design, hand off, review, scaled to one screen or flow, inside `IDENTITY.md`.

1. **Problem and success.** User's job here, trigger, cost of failure, metric (completion, time, errors, usage). Ask what `PRODUCT.md` doesn't answer. Done: one job story ("When ___, I want ___, so ___") and a metric.
2. **Flow.** Steps from entry to exit with branches (success, error, cancel, back). Text or Mermaid. Done: every path ends somewhere; no dead ends.
3. **Content and hierarchy** ([STRUCTURE.md](STRUCTURE.md)). Objects on the screen with attributes and actions; organizing axis and default sort; everything ranked by importance to the job; one primary action; every field and element justified (delete test, friction list). Done: ranked list, single primary action, nothing unjustified.
4. **Structure.** Pick pattern (GRID.md), box wireframe at compact and expanded. Group with the cheapest cue (STRUCTURE.md §3). Pick table, list or cards by data shape (§6). Map blocks to existing components; missing one: `component` mode first. Done: every block is an existing or specced component.
5. **States.** empty (first use, no results, cleared), loading, error (network, validation, permission), minimal content, long content, offline. Done: each state has content and component; for each control, what it changes is named and nothing above that region moves (STABILITY.md): conditional notes reserve space, numbers are tabular. No task depends on hover (TOUCH.md). Dates, numbers and money name their locale format; no sentence split across elements (LOCALE.md).
6. **Handoff.** Build spec:
   - components and tokens per block, no loose measurements;
   - behavior: tap, type, back, keyboard;
   - motion: enter/exit with tokens;
   - accessibility: focus order, headings, accessible names, status announcements;
   - final copy per `design/content/voice-and-tone.md`;
   - edge cases and open decisions.
   Done: someone not in this conversation could build it without asking.
7. **Build order:** skeleton and grid, then blocks top to bottom, then states, then compact and expanded, then motion last (PLAN.md §2).
8. **Design QA after build:** `review` against spec and system: whole screen, then block by block, then states (REVIEW.md §Passes).

Save spec to `design/screens/<name>.md` if the project keeps them; small changes can stay in conversation.
