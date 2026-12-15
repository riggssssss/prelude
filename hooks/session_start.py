#!/usr/bin/env python3
"""SessionStart hook: say Prelude is active and remind the agent of the system.

Silent unless the session's folder (or a parent) has IDENTITY.md.
Shows one line to the user and adds a short context for the model.
Never fails the session: any error ends quietly.
"""
import json
import os
import re
import subprocess
import sys

MARK = "♩ Prelude"  # ♩, a prelude is a short opening piece


def find_root(start):
    home = os.path.expanduser("~")
    path = os.path.abspath(start)
    while True:
        if os.path.isfile(os.path.join(path, "IDENTITY.md")):
            return path
        parent = os.path.dirname(path)
        if parent == path or path == home:
            return None
        path = parent


def header(root):
    """Name, version, tokens and sync from the first lines, in any language."""
    with open(os.path.join(root, "IDENTITY.md"), encoding="utf-8") as f:
        lines = [next(f, "") for _ in range(12)]
    name = version = tokens = synced = None
    for line in lines:
        text = line.strip()
        if name is None and text.startswith("# "):
            name = text[2:].split(":", 1)[-1].strip()
        elif version is None and (m := re.search(r"\b(\d+\.\d+\.\d+)\b", text)):
            version = m.group(1)
        elif tokens is None and text.lower().startswith("tokens:"):
            tokens = text.split(":", 1)[1].strip()
        elif synced is None and "·" in text and re.search(r"\b[0-9a-f]{7,40}\b", text.split("·")[0]):
            synced = re.search(r"\b[0-9a-f]{7,40}\b", text.split("·")[0]).group(0)
    return name, version, tokens, synced


def plan_status(root):
    path = os.path.join(root, "design", "plan.json")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as f:
        plan = json.load(f)
    items = plan.get("items", [])
    done = sum(i.get("status") in ("done", "skipped") for i in items)
    nxt = next((i for i in items if i.get("status") in ("active", "spec", "built")), None) \
        or next((i for i in items if i.get("status") == "todo"), None)
    opened = [f for i in items for f in i.get("findings", []) if f.get("status") in ("open", "fixed")]
    major = sum(f.get("severity", 0) >= 3 for f in opened)
    return {"kind": plan.get("kind", "build"), "done": done, "total": len(items),
            "next": nxt["id"] if nxt else None, "open": len(opened), "major": major}


def commits_since(root, synced):
    if not synced:
        return 0
    try:
        out = subprocess.run(["git", "-C", root, "rev-list", "--count", f"{synced}..HEAD"],
                             capture_output=True, text=True, timeout=2)
        return int(out.stdout.strip()) if out.returncode == 0 else 0
    except Exception:
        return 0


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    root = find_root(data.get("cwd") or os.getcwd())
    if root is None:
        return
    name, version, tokens, synced = header(root)
    plan = plan_status(root)
    behind = commits_since(root, synced)

    parts = [MARK]
    if name:
        parts.append(f"{name}{' v' + version if version else ''}")
    if plan and plan["next"]:
        parts.append(f"plan {plan['done']}/{plan['total']} → {plan['next']}")
    elif plan:
        parts.append(f"plan {plan['done']}/{plan['total']} ✓")
    if behind:
        parts.append(f"+{behind} commits → /prelude docs")
    user_line = " · ".join(parts)

    rel = os.path.relpath(root, data.get("cwd") or os.getcwd())
    where = "IDENTITY.md" if rel == "." else os.path.join(rel, "IDENTITY.md")
    context = [
        f"Prelude design system is active in this project ({where}). Shown to the user at session start: \"{user_line}\".",
        f"Before creating or changing any UI, read {where} and use only its tokens"
        + (f" ({tokens})" if tokens else "") + "; spec new components or screens (`/prelude spec`), review after building (`/prelude review`).",
        "When a reply applies the system to UI work, you may start it with ♩ so the user sees Prelude is on.",
    ]
    if plan and plan["next"]:
        context.append(
            f"Open {plan['kind']} plan in design/plan.json: {plan['done']} of {plan['total']} done, next `{plan['next']}`, "
            f"{plan['open']} findings open ({plan['major']} major). If this session touches UI, mention it once in the "
            "user's language and offer `/prelude next`; never start it unasked or interrupt another task.")
    if behind:
        context.append(f"{behind} commits since IDENTITY.md was synced: suggest `/prelude docs` when relevant.")

    print(json.dumps({
        "systemMessage": user_line,
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n".join(context)},
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
