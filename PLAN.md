# Plan: build and review in order, resumable across sessions

One queue of UI work in a coherent order, saved in the project so any session (or any agent) knows what is done and what comes next. Two kinds of plan:
- `plan`: building UI (new project or new feature set).
- `review all`: reviewing an existing UI, screen by screen, block by block.

`next` does the next item. Neither plan starts work without the user.

## 1. Files

- `design/plan.json`: the queue. JSON, not Markdown: agents rewrite Markdown lists freely and are less likely to overwrite JSON ([Anthropic, long-running agents](SOURCES.md#plans-and-review-order)). Edited only through `scripts/plan.py`.
- `design/PROGRESS.md`: human log, append only. One entry per step: date, item, what happened, findings, next. Written in the project docs' language.

```json
{
  "version": 1,
  "kind": "review",
  "created": "2026-12-15",
  "order": "shell, then top tasks in journey order, then secondary, then system screens, then consistency",
  "items": [
    {
      "id": "checkout",
      "type": "screen",
      "path": "src/app/checkout/page.tsx",
      "why": "top task 1: pay",
      "status": "todo",
      "blocks": [
        {"id": "checkout/summary", "path": "src/app/checkout/Summary.tsx", "status": "todo"}
      ],
      "findings": [
        {"id": "F7", "severity": 3, "where": "component:Button", "rule": "all buttons one radius",
         "evidence": "Button.tsx:14 radius 6px, token radius-control 8px", "status": "open"}
      ],
      "evidence": []
    }
  ]
}
```

Statuses: item `todo` → `active` → `done` (or `skipped` with a reason). Build items also pass through `spec` and `built`. Finding: `open` → `fixed` → `verified`, or `wontfix` with a reason, or `queued` (left for later).

**Rules for the agent** (the failure modes long-running agents show: doing too much at once, declaring victory early, losing state):
- One item per `next`. Stop after it, even if the next one looks quick.
- Never delete or rewrite items or findings. Only change `status`, add findings and evidence, append items the user approved.
- `done` needs evidence: clean audit output for the item's files and, when a render was possible, a screenshot taken after the last change. No evidence: leave it `active` and say what is missing.
- A finding is `verified` only after a rescan or a new screenshot shows the fix.
- Write `PROGRESS.md` before ending the step, so a new session can pick up from the file alone.

## 2. The order, and why

**Build (`plan`):**

| # | Item | Why here |
|---|---|---|
| 0 | Foundations: tokens, motion recipes, layout primitives, overlay host (ARCHITECTURE.md) | everything else consumes them |
| 1 | Shell: layout, navigation, header, footer | on every screen; fix once, every screen inherits it |
| 2 | Top-task screens, in journey order (entry, main task, confirmation) | the job the product exists for; the core components emerge from them |
| 3 | Secondary screens (settings, profile, lists of history…) | reuse what 2 produced |
| 4 | System screens and states: empty, error, 404, offline, auth, loading | depend on the components above; often forgotten |
| 5 | Consistency pass (interface inventory, §5) | catches drift between screens |

Components are not planned up front. Each one is specced (`component`) the first time a screen needs it, then reused. Building a kit before any screen needs it produces parts nobody uses (Frost: components come from real screens).

Inside each screen, the steps follow SCREEN.md, then build in this order: skeleton and grid, then blocks top to bottom in reading order, then states, then window classes (compact, then expanded), then motion last. Motion depends on the final layout; polish before states hides missing states.

**Review (`review all`):** the same order, items 1 to 5. Shell first, because a fix there propagates. Then top tasks, because problems there cost the most.

**Top tasks.** Take them from `PRODUCT.md` (user, job). Missing or vague: ask once, "Which 1-3 things must users be able to do?", with options inferred from the routes. Usually about ten top tasks matter in a product; for one project's screens, 1-3 is enough to order the queue.

**Templates, not instances.** A product page used by 200 products is one item. Review one instance of each pattern; note the instance used.

**Size.** Over 12 screens: queue top tasks and the shell, then ask whether to add the rest. A plan nobody finishes helps less than a short one done.

## 3. Creating a plan

1. **Inventory.** Routes or screens (`app/`, `pages/`, `screens/`, `views/`, `routes/`, the router file, native navigation graphs). For each: path and the blocks it renders (direct child sections or components with one job each: hero, filters, results, summary, footer). For build: the screens from `PRODUCT.md`, the screen specs and the user's list.
2. **Order** per §2, with one `why` per item.
3. **Show** the plan as a numbered list grouped by stage, with item count and a rough size ("9 screens, about one session each for the big ones"). Ask with the question tool: start now (recommended), reorder, remove items, or only save it.
4. **Save** with `python3 <skill>/scripts/plan.py init --kind review|build --from <draft.json>`, write the first `PROGRESS.md` entry, and confirm the agent block in `CLAUDE.md` has the plan line (OUTPUT.md).

Done: `design/plan.json` saved with every item ordered and justified, user approved.

## 4. `next`

1. `python3 <skill>/scripts/plan.py next`: prints the next item (first `active`, else first `todo`) and the status line. `next <id>` jumps to a specific item; the order is a recommendation, not a cage.
2. Mark it `active`. Read the item's last `PROGRESS.md` entry if it was started before.
3. Do the item:
   - **Review item:** REVIEW.md with the screen's three passes (REVIEW.md §Passes): whole screen, then each block in reading order, then states and window classes. Record every finding with `plan.py finding`.
   - **Build item:** SCREEN.md (spec) → build → REVIEW.md.
   - **Consistency item:** §5.
4. **Decide fixes** with the question tool: fix severity 3-4 now (recommended when any exist), fix all, queue the findings and continue, or stop here. Fixes follow §6.
5. **Close:** evidence, `plan.py set <id> done`, `PROGRESS.md` entry.
6. **End every step with the status footer** (user's language):

```
Review · 3 of 9 screens · 5 findings open (1 major)
Next: Settings, top task 2 → /prelude next
```

Then stop. The user types `/prelude next`, or says "next" or "sigue": both mean `next`.

## 5. Consistency pass (interface inventory)

Last item of every plan. Collect one instance of each unique element across the screens, grouped by category: buttons, form controls, headings, lists, cards and blocks, navigation, icons, messages (toasts, banners, errors), media, colors in use, motion. Look at each group side by side.
- Same job, different look: merge into one component or one variant (ARCHITECTURE.md). `find_duplicates.py` helps.
- Same look, different name: one name.
- Unique for a reason: keep, log the reason.
Done: each category has one look per job, or a logged reason.

## 6. Fixing in the right place

- **Fix at the source.** Same finding on 2 or more screens, or inside a shared component: fix the token (`token change`) or the component once, then mark the finding `fixed` on every item that had it. Never patch screen by screen what a component causes.
- **Order:** severity, highest first. Same severity: token, then component, then pattern, then screen, because fixes higher up propagate.
- **Batch, then verify.** One batch per item. Rescan the touched files and screenshot the touched blocks once. Only what the fix touched is re-reviewed, not the whole screen.
- **Suggest a commit** before a fix batch, so it can be reverted. Never commit unasked.

## 7. Severity

Nielsen's scale, with the three factors he names: frequency, impact, persistence. Ratings by one evaluator are unreliable, so rate from evidence, not taste.

| Level | Meaning here | Typical |
|---|---|---|
| 4 Catastrophe | blocks a top task or fails a standard | contrast or target below AA, focus lost, broken flow, content unreachable |
| 3 Major | visibly breaks the system on a top task, or repeats on many screens | two primaries, wrong hierarchy, inconsistent component, missing error state |
| 2 Minor | off-system but works | hand-written value close to a token, spacing one step off |
| 1 Cosmetic | weak alone (REVIEW.md step 5) | one off-grid gap; report only in a cluster |
| 0 Deliberate | logged reason in code or `design/decisions/` | not reported |

## 8. Keeping the assistant on track

- The agent block in `CLAUDE.md` names `design/plan.json` (OUTPUT.md), so a new session knows the plan exists without being told about Prelude.
- **Session start:** when a session touches UI and the plan has open items, the first reply says it in one line, the status footer, and offers `/prelude next`. It never starts the item unasked, and never hijacks a different task the user asked for.
- **Unplanned work:** the user builds or fixes something outside the plan. Do it. If it is a screen or component, append it to the plan as `done` with its evidence, so the plan stays true.
- **Plan out of date** (screens added or removed in code): `plan.py status` warns about paths that no longer exist. Offer to refresh the inventory; never drop items silently.
- `help` shows the plan's status line when a plan exists.
