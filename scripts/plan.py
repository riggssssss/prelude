#!/usr/bin/env python3
"""Keep design/plan.json: the ordered queue of UI work (PLAN.md).

The agent changes the plan only through this script, so items are never
deleted or rewritten by accident.

  plan.py init --kind review|build --from draft.json [--replace]
  plan.py status
  plan.py next [ID]
  plan.py set ID STATUS [--reason TEXT] [--evidence PATH_OR_TEXT ...]
  plan.py finding ITEM_ID --severity 0-4 --where W --rule R --evidence E
  plan.py fix FINDING_ID STATUS [--reason TEXT] [--same]
  plan.py add --id ID --type screen|component|pattern|shell|consistency
              [--path P] [--why W] [--status S] [--after ID] [--evidence E ...]

ID can be an item ("checkout") or a block ("checkout/summary").
Output is English; translate it for the user.
"""
import argparse
import datetime
import json
import os
import sys
import tempfile

PLAN = os.path.join("design", "plan.json")
ITEM_STATUS = ["todo", "active", "spec", "built", "done", "skipped"]
FINDING_STATUS = ["open", "fixed", "verified", "wontfix", "queued"]
TYPES = ["shell", "screen", "component", "pattern", "consistency"]
NEEDS_REASON = {"skipped", "wontfix"}


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def load():
    if not os.path.exists(PLAN):
        die(f"no {PLAN}. Create one with `/prelude plan` or `/prelude review all`.")
    with open(PLAN, encoding="utf-8") as f:
        return json.load(f)


def save(plan):
    os.makedirs(os.path.dirname(PLAN), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(PLAN), suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, PLAN)


def today():
    return datetime.date.today().isoformat()


def find(plan, ident):
    """Return (item, block) for an item id or a block id."""
    for item in plan["items"]:
        if item["id"] == ident:
            return item, None
        for block in item.get("blocks", []):
            if block["id"] == ident:
                return item, block
    die(f"no item or block '{ident}'. Ids: {', '.join(i['id'] for i in plan['items'])}")


def all_findings(plan):
    for item in plan["items"]:
        for fnd in item.get("findings", []):
            yield item, fnd


def check_item(item):
    for key in ("id", "type", "status"):
        if key not in item:
            die(f"item without '{key}': {item}")
    if item["type"] not in TYPES:
        die(f"item {item['id']}: type must be one of {TYPES}")
    if item["status"] not in ITEM_STATUS:
        die(f"item {item['id']}: status must be one of {ITEM_STATUS}")
    item.setdefault("blocks", [])
    item.setdefault("findings", [])
    item.setdefault("evidence", [])
    for block in item["blocks"]:
        block.setdefault("status", "todo")


def line(plan):
    items = plan["items"]
    done = sum(i["status"] in ("done", "skipped") for i in items)
    opened = [f for _, f in all_findings(plan) if f["status"] in ("open", "fixed")]
    major = sum(f["severity"] >= 3 for f in opened)
    kind = "Review" if plan["kind"] == "review" else "Build"
    nxt = next_item(plan)
    queued = sum(f["status"] == "queued" for _, f in all_findings(plan))
    head = f"{kind} · {done} of {len(items)} done · {len(opened)} findings open ({major} major)"
    if queued:
        head += f" · {queued} queued"
    if nxt is None:
        return head + "\nNext: plan complete. Suggest `/prelude update` and `/prelude document`."
    why = f", {nxt['why']}" if nxt.get("why") else ""
    verb = "continue" if nxt["status"] not in ("todo",) else "start"
    return head + f"\nNext: {verb} {nxt['id']}{why} -> /prelude next"


def next_item(plan):
    for state in (("active", "spec", "built"), ("todo",)):
        for item in plan["items"]:
            if item["status"] in state:
                return item
    return None


def cmd_init(a):
    if os.path.exists(PLAN) and not a.replace:
        die(f"{PLAN} exists. Use `status`, or --replace (old plan kept as plan.<date>.json).")
    with open(a.source, encoding="utf-8") as f:
        draft = json.load(f)
    items = draft["items"] if isinstance(draft, dict) else draft
    ids = set()
    for item in items:
        check_item(item)
        if item["id"] in ids:
            die(f"duplicate id {item['id']}")
        ids.add(item["id"])
    if os.path.exists(PLAN):
        os.replace(PLAN, os.path.join("design", f"plan.{today()}.json"))
    plan = {
        "version": 1,
        "kind": a.kind,
        "created": today(),
        "order": draft.get("order", "") if isinstance(draft, dict) else "",
        "next_finding": 1,
        "items": items,
    }
    save(plan)
    print(f"saved {PLAN}: {len(items)} items")
    print(line(plan))


def cmd_status(a):
    plan = load()
    for n, item in enumerate(plan["items"], 1):
        opened = sum(f["status"] in ("open", "fixed") for f in item["findings"])
        blocks = item["blocks"]
        bdone = sum(b["status"] in ("done", "skipped") for b in blocks)
        extra = f" · blocks {bdone}/{len(blocks)}" if blocks else ""
        extra += f" · {opened} open" if opened else ""
        print(f"{n:>2}. [{item['status']}] {item['id']} ({item['type']}){extra}")
        path = item.get("path")
        if path and not os.path.exists(path):
            print(f"    warning: path missing: {path}. Refresh the inventory; don't drop the item.")
    print()
    print(line(plan))


def cmd_next(a):
    plan = load()
    item = find(plan, a.id)[0] if a.id else next_item(plan)
    if item is None:
        print(line(plan))
        return
    print(json.dumps(item, indent=2, ensure_ascii=False))
    print()
    print(line(plan))


def cmd_set(a):
    plan = load()
    item, block = find(plan, a.id)
    if a.status not in ITEM_STATUS:
        die(f"status must be one of {ITEM_STATUS}")
    if a.status in NEEDS_REASON and not a.reason:
        die(f"'{a.status}' needs --reason")
    target = block or item
    if a.evidence:
        target.setdefault("evidence", []).extend(a.evidence)
    if a.status == "done" and block is None:
        if not item["evidence"]:
            die(f"{item['id']}: 'done' needs evidence (audit output, screenshot path). Add --evidence.")
        if any(b["status"] not in ("done", "skipped") for b in item["blocks"]):
            die(f"{item['id']}: blocks not done: "
                + ", ".join(b["id"] for b in item["blocks"] if b["status"] not in ("done", "skipped")))
        unresolved = [f["id"] for f in item["findings"] if f["status"] in ("open", "fixed")]
        if unresolved:
            die(f"{item['id']}: findings still open or not verified: {', '.join(unresolved)}. "
                "Fix and verify, or mark them queued/wontfix.")
    target["status"] = a.status
    if a.reason:
        target["reason"] = a.reason
    target["updated"] = today()
    if block is not None and item["status"] == "todo":
        item["status"] = "active"
    save(plan)
    print(f"{a.id}: {a.status}")
    print(line(plan))


def cmd_finding(a):
    plan = load()
    item, block = find(plan, a.item)
    if not 0 <= a.severity <= 4:
        die("severity must be 0-4 (PLAN.md §7)")
    fid = f"F{plan.get('next_finding', 1)}"
    plan["next_finding"] = plan.get("next_finding", 1) + 1
    item["findings"].append({
        "id": fid,
        "severity": a.severity,
        "block": block["id"] if block else None,
        "where": a.where,
        "rule": a.rule,
        "evidence": a.evidence,
        "status": "open",
        "found": today(),
    })
    save(plan)
    print(f"{fid} added to {item['id']}")
    same = [(i["id"], f["id"]) for i, f in all_findings(plan)
            if f["where"] == a.where and f["rule"] == a.rule and f["id"] != fid
            and f["status"] in ("open", "queued")]
    if same:
        print("same finding elsewhere: " + ", ".join(f"{i}:{f}" for i, f in same)
              + ". Fix at the source once (PLAN.md §6).")


def cmd_fix(a):
    plan = load()
    if a.status not in FINDING_STATUS:
        die(f"status must be one of {FINDING_STATUS}")
    if a.status in NEEDS_REASON and not a.reason:
        die(f"'{a.status}' needs --reason")
    target = next((f for _, f in all_findings(plan) if f["id"] == a.id), None)
    if target is None:
        die(f"no finding {a.id}")
    group = [target]
    if a.same:
        group += [f for _, f in all_findings(plan)
                  if f is not target and f["where"] == target["where"] and f["rule"] == target["rule"]
                  and f["status"] not in ("verified", "wontfix")]
    for fnd in group:
        if a.status == "verified" and fnd["status"] != "fixed":
            die(f"{fnd['id']} is '{fnd['status']}': mark it fixed, rescan, then verified.")
    for fnd in group:
        fnd["status"] = a.status
        if a.reason:
            fnd["reason"] = a.reason
        fnd["updated"] = today()
    save(plan)
    print(", ".join(f["id"] for f in group) + f": {a.status}")


def cmd_add(a):
    plan = load()
    if any(i["id"] == a.id for i in plan["items"]):
        die(f"id {a.id} exists")
    item = {"id": a.id, "type": a.type, "status": a.status}
    if a.path:
        item["path"] = a.path
    if a.why:
        item["why"] = a.why
    check_item(item)
    if a.evidence:
        item["evidence"] = a.evidence
    if a.status == "done" and not item["evidence"]:
        die("'done' needs --evidence")
    item["added"] = today()
    pos = len(plan["items"])
    if a.after:
        pos = [i["id"] for i in plan["items"]].index(find(plan, a.after)[0]["id"]) + 1
    plan["items"].insert(pos, item)
    save(plan)
    print(f"added {a.id} at position {pos + 1}")
    print(line(plan))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init")
    s.add_argument("--kind", choices=["review", "build"], required=True)
    s.add_argument("--from", dest="source", required=True)
    s.add_argument("--replace", action="store_true")
    s.set_defaults(func=cmd_init)

    s = sub.add_parser("status")
    s.set_defaults(func=cmd_status)

    s = sub.add_parser("next")
    s.add_argument("id", nargs="?")
    s.set_defaults(func=cmd_next)

    s = sub.add_parser("set")
    s.add_argument("id")
    s.add_argument("status")
    s.add_argument("--reason")
    s.add_argument("--evidence", nargs="+")
    s.set_defaults(func=cmd_set)

    s = sub.add_parser("finding")
    s.add_argument("item")
    s.add_argument("--severity", type=int, required=True)
    s.add_argument("--where", required=True, help="token:<name> | component:<name> | pattern:<name> | screen")
    s.add_argument("--rule", required=True)
    s.add_argument("--evidence", required=True)
    s.set_defaults(func=cmd_finding)

    s = sub.add_parser("fix")
    s.add_argument("id")
    s.add_argument("status")
    s.add_argument("--reason")
    s.add_argument("--same", action="store_true",
                   help="also every finding with the same where and rule (fixed at the source)")
    s.set_defaults(func=cmd_fix)

    s = sub.add_parser("add")
    s.add_argument("--id", required=True)
    s.add_argument("--type", choices=TYPES, required=True)
    s.add_argument("--path")
    s.add_argument("--why")
    s.add_argument("--status", default="todo", choices=ITEM_STATUS)
    s.add_argument("--after")
    s.add_argument("--evidence", nargs="+")
    s.set_defaults(func=cmd_add)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
