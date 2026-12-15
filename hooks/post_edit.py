#!/usr/bin/env python3
"""PostToolUse hook (Write, Edit, MultiEdit): check the lines the agent just wrote.

In a project with IDENTITY.md, finds hand-written colors, spaces, radii, type
sizes and durations in the new lines of a UI file and tells the agent which
token to use instead. Values not in the system are flagged as off-system.
Silent when clean, outside Prelude projects, or with `edit-check off` in the
Settings table of IDENTITY.md. Never fails the edit.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import audit_tokens as at  # noqa: E402

MARK = "♩"
MAX_SHOWN = 8
SKIP_NAME = re.compile(r"(logo|brand|illustration|\.test\.|\.spec\.|tokens?\.)", re.I)
SKIP_LINE = re.compile(r"<(svg|path|circle|rect|ellipse|polygon|line|g|stop|linearGradient)\b|\bd=\"|@media|@container")
HOVER = re.compile(r":hover\b")
HOVER_GATE = re.compile(r"hover\s*:\s*hover|hoverOnlyWhenSupported")
WEB = {".css", ".scss", ".sass", ".less", ".html", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".astro"}
MARKUP = {".html", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
SIDES = [  # (extensions, pattern, start/end form)
    (WEB, r"\b(?:margin|padding|border)-(?:left|right)\b", "`margin-inline-start` / `padding-inline-end` / `border-inline-start`"),
    (WEB, r"(?<![\w-])(?:left|right)\s*:\s*[-\d'\"v]", "`inset-inline-start` / `inset-inline-end` (RN: `start` / `end`)"),
    (WEB, r"\b(?:text-align|textAlign|float)\s*:\s*['\"]?(?:left|right)\b", "`start` / `end`"),
    (WEB, r"\b(?:margin|padding|border)(?:Left|Right)\b", "`marginInlineStart` (CSS-in-JS) or `marginStart` (React Native)"),
    (MARKUP, r"(?<![\w-])-?(?:ml|mr|pl|pr|left|right|border-[lr]|rounded-[lr]|rounded-[tb][lr]|scroll-[mp][lr])-[\w\[\]./-]+|(?<![\w-])text-(?:left|right)\b", "Tailwind `ms-` `me-` `ps-` `pe-` `start-` `end-` `border-s` `rounded-s` `text-start`"),
    ({".swift"}, r"\b(?:leftAnchor|rightAnchor)\b|\.(?:left|right)\b(?=\s*$|\s*[,)])", "`leadingAnchor` / `.leading` / `.natural`"),
    ({".kt", ".kts"}, r"\b(?:left|right)\s*=\s*\d|AbsoluteAlignment|Arrangement\.Absolute", "`start` / `end`, `Alignment.*Start`"),
    ({".dart"}, r"EdgeInsets\.(?:only\((?=[^)]*\b(?:left|right):)|fromLTRB)|\bAlignment\.\w*(?:Left|Right)\b|TextAlign\.(?:left|right)\b", "`EdgeInsetsDirectional`, `AlignmentDirectional`, `TextAlign.start`"),
]
CAT_WORDS = {
    "color": ("color", "bg", "surface", "text", "border", "fg", "accent"),
    "space": ("space", "gap", "inset", "pad", "margin", "gutter"),
    "radius": ("radius", "corner"),
    "type": ("font-size", "text", "type", "size"),
    "motion": ("dur", "duration", "time", "delay"),
}


def find_root(path):
    cur = os.path.dirname(os.path.abspath(path))
    home = os.path.expanduser("~")
    while True:
        if os.path.isfile(os.path.join(cur, "IDENTITY.md")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur or cur == home:
            return None
        cur = parent


def token_files(root):
    """Paths named on the IDENTITY.md `Tokens:` line, else design/tokens/*."""
    with open(os.path.join(root, "IDENTITY.md"), encoding="utf-8") as f:
        text = f.read()
    if re.search(r"edit-check\W+off", text, re.I):
        return None
    found = []
    m = re.search(r"^tokens?\s*:\s*(.+)$", text, re.I | re.M)
    if m:
        for cand in re.findall(r"[\w./-]+\.(?:json|css|scss|ts|js|swift|kt|dart)", m.group(1)):
            for base in (root, os.path.join(root, os.path.dirname(cand.split()[0]))):
                p = os.path.normpath(os.path.join(base, cand))
                if os.path.isfile(p) and p not in found:
                    found.append(p)
    tdir = os.path.join(root, "design", "tokens")
    if os.path.isdir(tdir):
        for n in sorted(os.listdir(tdir)):
            p = os.path.join(tdir, n)
            if n.endswith((".json", ".css")) and p not in found:
                found.append(p)
    return found


def names_by_value(files):
    """value key -> token names, from CSS custom properties (var() chains resolved)."""
    raw = {}
    for p in files:
        if p.endswith((".css", ".scss")):
            with open(p, encoding="utf-8") as f:
                for name, val in re.findall(r"--([\w-]+)\s*:\s*([^;]+);", f.read()):
                    raw.setdefault(name, val.strip())

        elif p.endswith(".json"):
            try:
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
            except (ValueError, OSError):
                continue

            def walk(node, path):
                if isinstance(node, dict) and "$value" in node:
                    v = node["$value"]
                    if isinstance(v, (str, int, float)):
                        v = str(v)
                        m = re.fullmatch(r"\{([\w.-]+)\}", v)
                        raw.setdefault("-".join(path), f"var(--{m.group(1).replace('.', '-')})" if m else v)
                elif isinstance(node, dict):
                    for k, child in node.items():
                        if not k.startswith("$"):
                            walk(child, path + [k])

            walk(data, [])

    def resolve(v, depth=0):
        m = re.fullmatch(r"var\(--([\w-]+)\)", v)
        if m and depth < 8 and m.group(1) in raw:
            return resolve(raw[m.group(1)], depth + 1)
        return v

    out = []
    for name, val in raw.items():
        alias = val.startswith("var(")
        for cat, key, raw_val in at.extract(f"x: {resolve(val)};", ".css"):
            out.append((name, alias, key, raw_val))
    return out


def fits(cat, name):
    return any(w in name for w in CAT_WORDS.get(cat, ()))


def suggest(cat, key, tokens):
    """Exact tokens for this value and role, else the nearest token of the role."""
    exact = [(n, a) for n, a, k, _ in tokens if k == key and fits(cat, n)]
    if exact:
        exact.sort(key=lambda na: (not na[1], len(na[0])))  # semantic aliases first
        return "use " + " or ".join(f"var(--{n})" for n, _ in exact[:2]), True
    if cat == "color":
        return "not a color token of the system", False
    near = []
    for n, a, k, v in tokens:
        if fits(cat, n):
            try:
                near.append((abs(float(k) - float(key)), not a, len(n), n, v))
            except ValueError:
                pass
    if not near:
        return f"no {cat} token found", False
    near.sort()
    _, _, _, n, v = near[0]
    return f"not a {cat} token; nearest: var(--{n}) ({v})", False


def new_line_numbers(text, payload):
    """Line numbers (1-based) of the text the tool just wrote."""
    tool = payload.get("tool_name")
    inp = payload.get("tool_input", {})
    if tool == "Write":
        return None  # whole file
    chunks = [inp.get("new_string", "")] if tool == "Edit" else [e.get("new_string", "") for e in inp.get("edits", [])]
    lines = set()
    for chunk in chunks:
        if not chunk.strip():
            continue
        idx = text.find(chunk)
        if idx < 0:
            return None
        start = text.count("\n", 0, idx) + 1
        lines.update(range(start, start + chunk.count("\n") + 1))
    return lines


def main():
    payload = json.load(sys.stdin)
    path = payload.get("tool_input", {}).get("file_path") or ""
    ext = os.path.splitext(path)[1]
    if ext not in at.EXTS or not os.path.isfile(path) or SKIP_NAME.search(os.path.basename(path)):
        return
    root = find_root(path)
    if root is None:
        return
    rel = os.path.relpath(path, root)
    if rel.startswith(("design" + os.sep, "node_modules")):
        return
    files = token_files(root)
    if not files:
        return
    if os.path.realpath(path) in {os.path.realpath(f) for f in files}:
        return
    tokens = names_by_value(files)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    only = new_line_numbers(text, payload)

    off, literal, hover, sides = [], [], [], []
    side_rules = [(re.compile(rx), hint) for exts, rx, hint in SIDES if ext in exts]
    gated = bool(HOVER_GATE.search(text))
    for i, line in enumerate(text.splitlines(), 1):
        if only is not None and i not in only:
            continue
        if at.is_comment(line) or SKIP_LINE.search(line):
            continue
        if not gated and HOVER.search(line):
            hover.append(f"{rel}:{i} `:hover` outside `@media (hover: hover)`")
        for rx, hint in side_rules:
            m = rx.search(line)
            if m:
                sides.append(f"{rel}:{i} `{m.group(0).strip()}`: use {hint}")
                break
        for cat, key, raw in at.extract(line, ext):
            if cat not in at.DEFAULT_CATS or key in at.FREE[cat]:
                continue
            tip, exact = suggest(cat, key, tokens)
            (literal if exact else off).append(f"{rel}:{i} `{raw}`: {tip}")
    if not off and not literal and not hover and not sides:
        return

    parts, notes = [], []
    if off or literal:
        shown = (off + literal)[:MAX_SHOWN]
        more = len(off) + len(literal) - len(shown)
        parts.append(
            "Prelude: the lines you just wrote use hand-written visual values. IDENTITY.md allows tokens only.\n"
            + "\n".join(f"- {s}" for s in shown)
            + (f"\n- ...and {more} more" if more else "")
            + "\nUse the token names (for platforms other than CSS, the same token in its generated file). "
            "A value not in the system: pick the nearest token by its role, or propose `token add` to the user. "
            "Deliberate (brand asset, optical correction, platform rule)? Keep it and say why in one line. "
            "Never edit logos or brand SVGs."
        )
        n = len(off) + len(literal)
        notes.append(f"{n} hand-written value{'s' if n != 1 else ''}")
    if hover:
        parts.append(
            "Prelude: touch has no hover (skill prelude, TOUCH.md).\n"
            + "\n".join(f"- {s}" for s in hover[:MAX_SHOWN])
            + "\nWrap hover styles in `@media (hover: hover)` so they don't stick after a tap. "
            "Anything the hover reveals must also be reachable by tap and keyboard (`:focus-within`), "
            "and tappable elements need a visible `:active` state."
        )
        notes.append(f"{len(hover)} ungated hover")
    if sides:
        parts.append(
            "Prelude: left/right breaks right-to-left languages (skill prelude, LOCALE.md rule 6).\n"
            + "\n".join(f"- {s}" for s in sides[:MAX_SHOWN])
            + "\nUse the start/end form. Physical on purpose (a map, a slider's track, a mirrored icon)? Keep it and say why in one line."
        )
        notes.append(f"{len(sides)} left/right")
    print(json.dumps({
        "decision": "block",
        "reason": "\n\n".join(parts),
        "systemMessage": f"{MARK} Prelude: {', '.join(notes)} in {os.path.basename(path)}",
    }, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
