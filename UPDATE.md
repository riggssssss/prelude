# Update docs

Code moves faster than docs. Detect what changed since last sync, rewrite only what's affected, so `IDENTITY.md` and `design/` tell the truth again.

Rule: **system rules code, code rules docs.** Code changed within the system: update docs. Code left the system: never document as correct, report as deviation.

1. **Baseline.** `IDENTITY.md` header line `Synced with: <commit> · <date>`. Missing: last `design/CHANGELOG.md` entry date. Neither: treat everything as changed. Done: baseline commit or date.
2. **Collect changes.**
   ```bash
   git log --oneline <commit>..HEAD
   git diff --stat <commit>..HEAD
   git diff <commit>..HEAD -- <tokens path>
   ```
   No git: compare UI file mtimes with `design/`. Classify:

   | Type | Example | Affects |
   |---|---|---|
   | token | new, renamed, removed value | `IDENTITY.md`, foundation, pages using it |
   | new component | new file in components dir | new page |
   | changed component | variant, prop, state, styles | its page |
   | removed component | deleted file | page marked deprecated |
   | pattern | new or reworked recurring flow | pattern page |
   | product | `PRODUCT.md` changed | may stale phases: warn, don't rewrite system |

   Done: every changed file typed or discarded as non-visual.
3. **Gaps git can't see.** Code components vs `design/components/`: components without page, pages without component. Run `scripts/audit_tokens.py --tokens <tokens path> <src>`. Done: lists of missing pages, orphan pages, off-system values.
4. **Plan before writing.** Table: page, change, why (commit or finding). Separate:
   - **Docs update:** code changed within system.
   - **Deviations:** code left system. Per item: fix code, or accept into system (`token add`, decision record).
   - **Product changes:** phases possibly stale. Propose `phase <name>`, never rewrite here.
   Wait for approval; user decides each deviation.
5. **Rewrite** approved pages only, with DOCUMENT.md templates. Keep hand-written content still true (examples, decisions, do/don't). Removed component page: not deleted, marked `Status: deprecated, replaced by <x>`, kept one version. Done: every planned page written, nothing outside plan touched.
6. **Version and seal.** Bump system version (patch/minor/major, DOCUMENT.md) in `IDENTITY.md` and `design/CHANGELOG.md`, one line per change. Accepted deviations to `design/decisions/`. Regenerate the PDF (`document pdf`). Update `Synced with: <current commit> · <date>`. Check `IDENTITY.md` and `design/README.md` link every page and no missing one. Done: version, changelog and seal agree; no broken links.

End with summary: pages created, updated, deprecated; pending deviations; new version.
