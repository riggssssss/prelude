#!/usr/bin/env python3
"""Find repeated styling that should become a global component.

Usage:
  python3 find_duplicates.py src/ [--min-files 2] [--min-props 3]

Detects, across files:
- className strings with the same set of utility classes (Tailwind etc., >= 4 classes);
- style objects with the same properties and values (React Native StyleSheet, inline
  style={{...}}, styled objects; >= --min-props properties);
- CSS rule bodies with the same declarations (>= --min-props).
Order-insensitive. Reports groups found in >= --min-files files, most widespread first.
"""
import argparse
import os
import re
from collections import defaultdict

EXTS = {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".html", ".css", ".scss"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".expo", "coverage"}
RE_CLASS = re.compile(r"""class(?:Name)?\s*=\s*["'`{]+([^"'`}]+)["'`}]""")
RE_OBJ = re.compile(r"\{([^{}]{12,600})\}")
RE_PROP = re.compile(r"([a-zA-Z][\w-]*)\s*:\s*([^,;\n}]+)")
RE_CSS = re.compile(r"([^{}]+)\{([^{}]+)\}")


def walk(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
            for n in names:
                if os.path.splitext(n)[1] in EXTS:
                    yield os.path.join(root, n)


def props(body):
    pairs = []
    for k, v in RE_PROP.findall(body):
        v = v.strip().strip("'\"")
        if k in ("key", "id", "testID", "onPress", "onClick", "ref") or "(" in v and "rgb" not in v and "var" not in v:
            continue
        pairs.append(f"{k}:{v}")
    return frozenset(pairs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--min-files", type=int, default=2)
    ap.add_argument("--min-props", type=int, default=3)
    a = ap.parse_args()

    groups = defaultdict(lambda: defaultdict(list))  # (kind, signature) -> file -> [lines]
    for f in walk(a.paths):
        try:
            text = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        line_of = lambda pos: text.count("\n", 0, pos) + 1
        for m in RE_CLASS.finditer(text):
            cls = frozenset(m.group(1).split())
            if len(cls) >= 4:
                groups[("classes", cls)][f].append(line_of(m.start()))
        if f.endswith((".css", ".scss")):
            for m in RE_CSS.finditer(text):
                p = props(m.group(2))
                if len(p) >= a.min_props:
                    groups[("css", p)][f].append(line_of(m.start()))
        else:
            for m in RE_OBJ.finditer(text):
                p = props(m.group(1))
                if len(p) >= a.min_props:
                    groups[("style", p)][f].append(line_of(m.start()))

    hits = [(k, files) for k, files in groups.items() if len(files) >= a.min_files]
    hits.sort(key=lambda kv: (-len(kv[1]), -sum(len(v) for v in kv[1].values())))
    if not hits:
        print("No repeated styling across files.")
        return
    for (kind, sig), files in hits[:30]:
        shown = " ".join(sorted(sig))
        print(f"\n{kind} repeated in {len(files)} files ({sum(len(v) for v in files.values())} uses): {shown[:140]}")
        for f, lines in files.items():
            print(f"  {f}:{','.join(map(str, lines[:5]))}")
    print(f"\n{len(hits)} repeated groups. Each is a candidate for one global component or variant (ARCHITECTURE.md).")


if __name__ == "__main__":
    main()
