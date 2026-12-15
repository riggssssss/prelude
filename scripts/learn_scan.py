#!/usr/bin/env python3
"""Measure a designer's habits across their own projects (LEARN.md).

Reads code only, locally, and prints what each project does and what repeats
across projects ("seen in 3 of 4"). Stores nothing: the agent writes the
profile from this output.

  python3 learn_scan.py ~/work/app-a ~/work/site-b ~/work/tool-c
  python3 learn_scan.py ~/work/app-a --json

Measured per project: type families, sizes and weights, hierarchy by size or
weight, uppercase and tracking, color temperament (neutral share, accent hues,
saturation), radius family, borders vs shadows, spacing grid, motion
durations, easing and libraries, stack.
"""
import argparse
import colorsys
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_tokens as at  # noqa: E402

RE_FAMILY = re.compile(r"font-family\s*:\s*([^;}{]+)", re.I)
RE_NEXTFONT = re.compile(r"import\s*\{([^}]+)\}\s*from\s*['\"]next/font/(?:google|local)['\"]")
RE_GFONT = re.compile(r"fonts\.googleapis\.com/css2?\?family=([^\"'&:]+)")
RE_FONTSOURCE = re.compile(r"['\"]@fontsource(?:-variable)?/([\w-]+)")
RE_WEIGHT = re.compile(r"font-?weight\s*[:=]\s*['\"]?(\d{3}|bold|normal|semibold|medium)", re.I)
RE_TW_WEIGHT = re.compile(r"\bfont-(thin|extralight|light|normal|medium|semibold|bold|extrabold|black)\b")
RE_SHADOW = re.compile(r"(box-shadow\s*:\s*(?!none)[^;]+|\bshadow-(?:sm|md|lg|xl|2xl)\b|shadow(?:Color|Offset|Radius)\s*:)", re.I)
RE_HAIRLINE = re.compile(r"border(?:-(?:top|bottom|left|right))?(?:-width)?\s*:\s*(?:0\.5|1)px|\bborder(?:-[trblxy])?\b(?!-)", re.I)
RE_UPPER = re.compile(r"text-transform\s*:\s*uppercase|\buppercase\b|textTransform\s*:\s*['\"]uppercase", re.I)
RE_TRACK = re.compile(r"letter-spacing\s*:\s*(-?[\d.]+)(em|px|rem)", re.I)
RE_EASE = re.compile(r"cubic-bezier\([^)]*\)|\bease(?:-in-out|-in|-out)?\b|\blinear\b|\bspring\b|type\s*:\s*['\"]spring['\"]")
SKIP = {"out", "public", "static", "vendor", "vendors", ".vercel", ".output", "storybook-static", "generated"}
WEIGHT_WORDS = {"normal": 400, "medium": 500, "semibold": 600, "bold": 700, "thin": 100, "extralight": 200,
                "light": 300, "extrabold": 800, "black": 900}
GENERIC = {"sans-serif", "serif", "monospace", "system-ui", "-apple-system", "blinkmacsystemfont", "inherit",
           "ui-sans-serif", "ui-serif", "ui-monospace", "segoe ui", "roboto", "helvetica", "arial", "var",
           "apple color emoji", "segoe ui emoji", "initial", "helvetica neue", "noto sans", "emoji"}
LIBS = {
    "motion": ("framer-motion", "motion", "gsap", "@react-spring/web", "react-native-reanimated", "animejs"),
    "scroll": ("lenis", "@studio-freight/lenis", "locomotive-scroll"),
    "ui": ("@radix-ui/react-slot", "@radix-ui/react-dialog", "react-aria-components", "@base-ui-components/react",
           "@headlessui/react", "@mui/material", "@chakra-ui/react", "antd", "@mantine/core"),
    "css": ("tailwindcss", "styled-components", "@emotion/react", "sass", "@vanilla-extract/css"),
    "3d": ("three", "@react-three/fiber"),
    "framework": ("next", "astro", "vite", "nuxt", "@sveltejs/kit", "expo", "react-native"),
}


def hsv(color):
    c = color.lower()
    m = re.fullmatch(r"#([0-9a-f]{6})(?:[0-9a-f]{2})?", c)
    if m:
        r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
        return colorsys.rgb_to_hsv(r, g, b)
    m = re.match(r"rgba?\((\d+)[, ]+(\d+)[, ]+(\d+)", c)
    if m:
        return colorsys.rgb_to_hsv(*(int(x) / 255 for x in m.groups()))
    m = re.match(r"oklch\(([\d.]+%?)\s+([\d.]+)\s+([\d.]+)", c)
    if m:
        light = float(m.group(1).rstrip("%")) / (100 if "%" in m.group(1) else 1)
        return float(m.group(3)) / 360, min(1.0, float(m.group(2)) / 0.3), light
    return None


def families(text):
    out = []
    for raw in RE_FAMILY.findall(text):
        for part in raw.split(","):
            name = part.strip().strip("'\"").strip()
            if (name and name.lower() not in GENERIC and not name.startswith(("var(", "$", "{"))
                    and re.fullmatch(r"[\w .-]{2,40}", name)):
                out.append(name)
                break
    for group in RE_NEXTFONT.findall(text):
        out += [n.strip().replace("_", " ") for n in group.split(",") if n.strip()]
    out += [f.replace("+", " ") for f in RE_GFONT.findall(text)]
    out += [f.replace("-", " ").title() for f in RE_FONTSOURCE.findall(text)]
    return out


def deps(root):
    found = {}
    p = os.path.join(root, "package.json")
    if os.path.isfile(p):
        try:
            with open(p, encoding="utf-8") as f:
                pkg = json.load(f)
            names = set(pkg.get("dependencies", {})) | set(pkg.get("devDependencies", {}))
            for kind, libs in LIBS.items():
                hit = [lib for lib in libs if lib in names]
                if hit:
                    found[kind] = hit
        except (ValueError, OSError):
            pass
    if os.path.isfile(os.path.join(root, "components.json")):
        found.setdefault("ui", []).append("shadcn/ui")
    return found


def grid_of(values):
    nums = [float(v) for v in values if float(v) >= 4]
    if not nums:
        return None
    for g in (8, 4):
        if sum(n % g == 0 for n in nums) / len(nums) >= 0.8:
            return g
    fib = {5, 8, 13, 21, 34, 55, 89}
    if sum(n in fib for n in nums) / len(nums) >= 0.6:
        return "fibonacci"
    return "free"


def scan(root):
    counts = {c: Counter() for c in ("color", "space", "radius", "type", "motion")}
    fams, weights, eases = Counter(), Counter(), Counter()
    shadows = hairlines = upper = 0
    tracking = []
    for path in at.files([root], set()):
        ext = os.path.splitext(path)[1]
        parts = set(path.split(os.sep))
        if parts & SKIP or ".min." in path or os.path.getsize(path) > 200_000:
            continue  # builds, vendored and minified files are not the designer's choices
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        fams.update(families(text))
        for w in RE_WEIGHT.findall(text) + RE_TW_WEIGHT.findall(text):
            weights[int(w) if w.isdigit() else WEIGHT_WORDS.get(w.lower(), 400)] += 1
        shadows += len(RE_SHADOW.findall(text))
        hairlines += len(RE_HAIRLINE.findall(text)) if ext in (".css", ".scss", ".less") else 0
        upper += len(RE_UPPER.findall(text))
        tracking += [float(n) * (1 if u == "em" else 1 / 16) for n, u in RE_TRACK.findall(text)]
        eases.update(e.lower().split("(")[0] if "bezier" in e else e.lower() for e in RE_EASE.findall(text))
        for line in text.splitlines():
            if at.is_comment(line):
                continue
            for cat, val, _ in at.extract(line, ext):
                if cat in counts:
                    counts[cat][val] += 1

    # color temperament
    chroma_hues, neutral, sats = Counter(), 0, []
    for val, n in counts["color"].items():
        h = hsv(val)
        if not h:
            continue
        hue, sat, v = h
        if sat < 0.12 or v < 0.12:
            neutral += n
        else:
            chroma_hues[int(hue * 360) // 30 * 30] += n
            sats += [sat] * n
    total_color = neutral + sum(chroma_hues.values())
    chromatic = sum(chroma_hues.values())
    accents = [h for h, n in chroma_hues.most_common() if chromatic and n / chromatic >= 0.15]

    sizes = [(float(v), n) for v, n in counts["type"].items()]
    common = sorted(sizes, key=lambda x: -x[1])
    body = next((s for s, _ in common if 13 <= s <= 18), None)
    biggest = max((s for s, n in sizes if n >= 1), default=None)
    radii = counts["radius"]
    r_total = sum(radii.values()) or 1
    r_share = {
        "square (0-2)": sum(n for v, n in radii.items() if float(v) <= 2) / r_total,
        "small (3-6)": sum(n for v, n in radii.items() if 3 <= float(v) <= 6) / r_total,
        "medium (7-14)": sum(n for v, n in radii.items() if 7 <= float(v) <= 14) / r_total,
        "large (15-40)": sum(n for v, n in radii.items() if 15 <= float(v) <= 40) / r_total,
        "pill (>40)": sum(n for v, n in radii.items() if float(v) > 40) / r_total,
    }
    used_weights = [w for w, n in weights.most_common() if n >= 2]
    return {
        "project": os.path.basename(os.path.abspath(root)),
        "has_identity": os.path.isfile(os.path.join(root, "IDENTITY.md")),
        "stack": deps(root),
        "type": {
            "families": [f for f, _ in fams.most_common(4)],
            "body": body,
            "largest": biggest,
            "sizes": [f"{s:g}" for s, _ in sorted(common[:8])],
            "distinct_sizes": len(sizes),
            "weights": sorted(used_weights),
            "hierarchy": "weight" if len(used_weights) >= 3 else "size",
            "uppercase_uses": upper,
            "tracking": sorted({round(t, 3) for t in tracking})[:6],
        },
        "color": {
            "neutral_share": round(neutral / total_color, 2) if total_color else None,
            "accent_hues": accents,
            "mean_saturation": round(sum(sats) / len(sats), 2) if sats else None,
            "distinct": len(counts["color"]),
        },
        "shape": {
            "radius_family": max(r_share, key=r_share.get) if radii else None,
            "radius_values": [v for v, _ in radii.most_common(5)],
            "depth": "shadows" if shadows > hairlines else ("lines" if hairlines else "flat"),
            "shadows": shadows,
            "hairlines": hairlines,
        },
        "space": {
            "grid": grid_of(counts["space"]),
            "top": [v for v, _ in counts["space"].most_common(8)],
            "distinct": len(counts["space"]),
        },
        "motion": {
            "durations": [v for v, _ in counts["motion"].most_common(5)],
            "easing": [e for e, _ in eases.most_common(3)],
        },
    }


def summarize(projects):
    """Traits that repeat across projects, with how many show them."""
    n = len(projects)
    lines = []

    def tally(label, values):
        c = Counter(v for v in values if v not in (None, [], ""))
        for value, k in c.most_common(3):
            if k >= 2 or n == 1:
                lines.append(f"- {label}: {value} (seen in {k} of {n})")

    tally("body size", [p["type"]["body"] for p in projects])
    tally("hierarchy by", [p["type"]["hierarchy"] for p in projects])
    tally("type family", [f for p in projects for f in p["type"]["families"][:2]])
    tally("depth", [p["shape"]["depth"] for p in projects])
    tally("radius family", [p["shape"]["radius_family"] for p in projects])
    tally("spacing grid", [p["space"]["grid"] for p in projects])
    tally("accent hues", [len(p["color"]["accent_hues"]) for p in projects])
    tally("easing", [e for p in projects for e in p["motion"]["easing"][:1]])
    for kind in ("motion", "scroll", "ui", "css", "framework"):
        tally(f"{kind} library", [lib for p in projects for lib in p["stack"].get(kind, [])])
    neutral = [p["color"]["neutral_share"] for p in projects if p["color"]["neutral_share"] is not None]
    if neutral:
        lines.append(f"- neutral share of color uses: {min(neutral):.0%}-{max(neutral):.0%}")
    upper = sum(p["type"]["uppercase_uses"] > 3 for p in projects)
    lines.append(f"- uppercase labels used in {upper} of {n}")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    projects = [scan(p) for p in a.paths if os.path.isdir(p)]
    if a.json:
        print(json.dumps({"projects": projects, "repeats": summarize(projects)}, indent=2, ensure_ascii=False))
        return
    for p in projects:
        t, c, s = p["type"], p["color"], p["shape"]
        print(f"## {p['project']}{' (has IDENTITY.md)' if p['has_identity'] else ''}")
        print(f"stack: {', '.join(l for v in p['stack'].values() for l in v) or 'unknown'}")
        print(f"type: {', '.join(t['families']) or 'system'} · body {t['body']} · largest {t['largest']} · "
              f"{t['distinct_sizes']} sizes · weights {t['weights']} · hierarchy by {t['hierarchy']} · "
              f"uppercase {t['uppercase_uses']}")
        print(f"color: {c['distinct']} distinct · neutral {c['neutral_share']} · accent hues {c['accent_hues']} · "
              f"saturation {c['mean_saturation']}")
        print(f"shape: radius {s['radius_family']} {s['radius_values']} · depth {s['depth']} "
              f"({s['shadows']} shadows, {s['hairlines']} lines)")
        print(f"space: grid {p['space']['grid']} · top {p['space']['top']} · {p['space']['distinct']} distinct")
        print(f"motion: {p['motion']['durations']} ms · {p['motion']['easing']}\n")
    print("## Repeats")
    print("\n".join(summarize(projects)))


if __name__ == "__main__":
    main()
