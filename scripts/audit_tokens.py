#!/usr/bin/env python3
"""Audit or inventory hand-written visual values. Web, React Native, Tailwind,
SwiftUI, Jetpack Compose, Flutter.

Audit (values not in tokens):
  python3 audit_tokens.py --tokens src/theme/tokens.ts src/
  python3 audit_tokens.py --tokens design/tokens/tokens.json --tokens extra.css src/

Inventory (no tokens: count every value per category, group near-duplicates):
  python3 audit_tokens.py src/
  python3 audit_tokens.py src/ --json

Categories: color, space, radius, type, motion (+ size: width/height/position,
only with --all). Token files may be JSON, TS/JS, CSS, Swift, Kotlin or Dart:
every color and number in them counts as allowed. Exit 1 if audit finds values.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".js", ".jsx", ".ts", ".tsx", ".mjs",
        ".vue", ".svelte", ".astro", ".swift", ".kt", ".kts", ".dart"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".turbo", "coverage", "Pods",
             ".expo", "ios/build", "android/build", ".dart_tool", "DerivedData"}
FREE = {"color": set(), "space": {"0", "1", "2"}, "radius": {"0"}, "type": {"0"},
        "motion": {"0"}, "size": {"0", "1", "2"}}
DEFAULT_CATS = ["color", "space", "radius", "type", "motion"]

NUM = r"(-?\d*\.?\d+)"
RE_HEX = re.compile(r"(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
RE_0X = re.compile(r"\b0x([0-9a-fA-F]{8})\b")
RE_CFN = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab|lch|lab)\([^)]*\)", re.I)
RE_CSS_LEN = re.compile(r"(?<![\w.-])" + NUM + r"(px|rem|em)\b")
RE_TIME = re.compile(r"(?<![\w.-])" + NUM + r"(ms|s)\b")
RE_PROP = re.compile(r"([a-zA-Z-]+)\s*:")
# JS/TS style objects (React Native, styled, inline styles): unitless numbers.
RE_JS = re.compile(r"\b(margin\w*|padding\w*|gap|rowGap|columnGap|border\w*Radius|borderRadius|"
                   r"fontSize|lineHeight|letterSpacing|duration|delay|elevation|shadowRadius|"
                   r"width|height|minWidth|minHeight|maxWidth|maxHeight|top|bottom|left|right)"
                   r"\s*[:=]\s*" + NUM + r"\b(?!\s*(?:px|rem|em|ms|%|s\b|\.))")
# SwiftUI
RE_SW_PAD = re.compile(r"\.padding\((?:\.[a-zA-Z]+,\s*)?" + NUM + r"\)")
RE_SW_RAD = re.compile(r"(?:\.cornerRadius\(|cornerRadius:\s*|RoundedRectangle\(cornerRadius:\s*)" + NUM)
RE_SW_KV = re.compile(r"\b(spacing|size|radius|duration|response|delay)\s*:\s*" + NUM)
# Compose / Flutter
RE_DPSP = re.compile(r"\b" + NUM + r"\.(dp|sp)\b")
RE_MILLIS = re.compile(r"\b(milliseconds|durationMillis|delayMillis)\s*[:=]\s*(\d+)")
RE_DART_EDGE = re.compile(r"EdgeInsets\.\w+\(([^)]*)\)")
RE_DART_RAD = re.compile(r"(?:BorderRadius\.circular|Radius\.circular)\(" + NUM + r"\)")


def key(x):
    return f"{round(float(x), 2):g}"


def norm_color(c):
    c = c.lower().replace(" ", "")
    if c.startswith("#") and len(c) in (4, 5):
        c = "#" + "".join(ch * 2 for ch in c[1:])
    if c.startswith("#") and len(c) == 9 and c.endswith("ff"):
        c = c[:7]
    return c


def argb_to_hex(h):
    h = h.lower()
    return "#" + h[2:] if h[:2] == "ff" else "#" + h[2:] + h[:2]


def css_category(before):
    """Category from the nearest property name before the value."""
    props = RE_PROP.findall(before)
    p = props[-1].lower() if props else ""
    if "radius" in p:
        return "radius"
    if any(k in p for k in ("font", "line-height", "letter")):
        return "type"
    if any(k in p for k in ("margin", "padding", "gap", "inset", "space")):
        return "space"
    if any(k in p for k in ("transition", "animation", "duration", "delay")):
        return "motion"
    return "size"


def js_category(prop):
    p = prop.lower()
    if "radius" in p:
        return "radius"
    if p in ("fontsize", "lineheight", "letterspacing"):
        return "type"
    if p.startswith(("margin", "padding")) or "gap" in p:
        return "space"
    if p in ("duration", "delay"):
        return "motion"
    return "size"


def extract(line, ext):
    """Yield (category, normalized value, raw text) for each literal on the line."""
    for h in RE_HEX.findall(line):
        yield "color", norm_color(h), h
    for h in RE_0X.findall(line):
        yield "color", argb_to_hex(h), "0x" + h
    for c in RE_CFN.findall(line):
        yield "color", norm_color(c), c
    for m in RE_CSS_LEN.finditer(line):
        n, u = m.groups()
        px = float(n) * (16 if u in ("rem", "em") else 1)
        yield css_category(line[:m.start()]), key(px), n + u
    for n, u in RE_TIME.findall(line):
        yield "motion", key(float(n) * (1000 if u == "s" else 1)), n + u
    seconds = ext == ".swift"
    if ext in (".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".astro", ".dart"):
        for prop, n in RE_JS.findall(line):
            yield js_category(prop), key(n), f"{prop}: {n}"
    if ext == ".swift":
        for n in RE_SW_PAD.findall(line):
            yield "space", key(n), f".padding({n})"
        for n in RE_SW_RAD.findall(line):
            yield "radius", key(n), f"cornerRadius {n}"
        for k, n in RE_SW_KV.findall(line):
            if k in ("duration", "response", "delay"):
                yield "motion", key(float(n) * (1000 if seconds else 1)), f"{k}: {n}"
            else:
                yield {"spacing": "space", "size": "type", "radius": "radius"}[k], key(n), f"{k}: {n}"
    if ext in (".kt", ".kts"):
        for n, u in RE_DPSP.findall(line):
            yield ("type" if u == "sp" else "space"), key(n), f"{n}.{u}"
    if ext in (".kt", ".kts", ".dart"):
        for k, n in RE_MILLIS.findall(line):
            yield "motion", key(n), f"{k}: {n}"
    if ext == ".dart":
        for args in RE_DART_EDGE.findall(line):
            for n in re.findall(NUM, args):
                yield "space", key(n), f"EdgeInsets {n}"
        for n in RE_DART_RAD.findall(line):
            yield "radius", key(n), f"circular({n})"


def allowed_from(paths):
    colors, nums = set(), set()
    for p in paths:
        with open(p, encoding="utf-8") as f:
            text = f.read()
        colors.update(norm_color(h) for h in RE_HEX.findall(text))
        colors.update(argb_to_hex(h) for h in RE_0X.findall(text))
        colors.update(norm_color(c) for c in RE_CFN.findall(text))
        for n, u in re.findall(NUM + r"\s*(rem|em|px|ms|s)?\b", text):
            x = float(n)
            nums.add(key(x))
            if u in ("rem", "em"):
                nums.add(key(x * 16))
            if u == "s" or (u == "" and "." in n and abs(x) < 10):
                nums.add(key(x * 1000))  # seconds-based durations (CSS s, Swift)
    return colors, nums


def is_comment(line):
    s = line.strip()
    return s.startswith(("//", "/*", "*", "<!--"))


def files(paths, skip):
    for p in paths:
        if os.path.isfile(p):
            if os.path.realpath(p) not in skip:
                yield p
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
            for n in names:
                fp = os.path.join(root, n)
                if os.path.splitext(n)[1] in EXTS and os.path.realpath(fp) not in skip:
                    yield fp


def scan(paths, skip, cats):
    for path in files(paths, skip):
        ext = os.path.splitext(path)[1]
        try:
            with open(path, encoding="utf-8") as f:
                lines = f.readlines()
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(lines, 1):
            if is_comment(line):
                continue
            for cat, val, raw in extract(line, ext):
                if cat in cats:
                    yield path, i, cat, val, raw


def clusters(values):
    """Group numeric values within ~10% of each other (near-duplicates)."""
    nums = sorted(values, key=float)
    groups, cur = [], []
    for v in nums:
        if cur and float(v) > float(cur[0]) * 1.1 + 0.5:
            groups.append(cur)
            cur = []
        cur.append(v)
    if cur:
        groups.append(cur)
    return [g for g in groups if len(g) > 1]


def inventory(paths, cats, as_json, top):
    data = defaultdict(Counter)
    for _, _, cat, val, _ in scan(paths, set(), cats):
        data[cat][val] += 1
    out = {}
    for cat in cats:
        c = data.get(cat, Counter())
        entry = {"distinct": len(c), "uses": sum(c.values()), "values": c.most_common(top)}
        if cat != "color":
            entry["near_duplicates"] = [[(v, c[v]) for v in g] for g in clusters(c)]
        out[cat] = entry
    if as_json:
        print(json.dumps(out, indent=2))
        return
    if not any(e["uses"] for e in out.values()):
        print("No visual values found in the given paths.")
        return
    for cat, e in out.items():
        if not e["uses"]:
            continue
        print(f"\n{cat}: {e['distinct']} distinct values, {e['uses']} uses")
        print("  " + "  ".join(f"{v}×{n}" for v, n in e["values"]))
        for g in e.get("near_duplicates", []):
            print("  near-duplicates: " + ", ".join(f"{v} ({n})" for v, n in g))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokens", action="append", default=[], help="token file (repeatable)")
    ap.add_argument("--all", action="store_true", help="also width/height/position values")
    ap.add_argument("--json", action="store_true", help="inventory as JSON")
    ap.add_argument("--top", type=int, default=15, help="values shown per category in inventory")
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()
    cats = DEFAULT_CATS + (["size"] if a.all else [])

    if not a.tokens:
        inventory(a.paths, cats, a.json, a.top)
        return

    colors, nums = allowed_from(a.tokens)
    skip = {os.path.realpath(t) for t in a.tokens}
    found = Counter()
    for path, i, cat, val, raw in scan(a.paths, skip, cats):
        ok = val in colors if cat == "color" else (val in nums or val in FREE[cat])
        if not ok:
            print(f"{path}:{i}: off-system {cat}: {raw}")
            found[cat] += 1
    total = sum(found.values())
    if total:
        print(f"\n{total} off-system values: " + ", ".join(f"{c} {n}" for c, n in found.most_common()))
    else:
        print("No off-system values.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
