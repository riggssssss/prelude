#!/usr/bin/env python3
"""Scaffold design/doc/content.json from tokens.json, so values are never copied by hand.

Usage:
  python3 scaffold_doc.py design/tokens/tokens.json --title Halden --lang es --out design/doc/content.json

Builds pages from semantic tokens: color (palette + contrast), typography (type
scale), spacing (proximity ladder), shape (radius by role), motion (durations).
Then add by hand: intros, brand page (logo, fonts), space-example, icons, components.
Existing content.json is never overwritten unless --force.
"""
import argparse
import json
import os
import re
import sys

REF = re.compile(r"^\{([^}]+)\}$")
LADDER = ["optical", "tight", "related", "item", "group", "section", "region", "landmark"]
T = {"en": {"color": "Color", "palette": "Palette", "contrast": "Contrast", "type": "Typography", "scale": "Type scale",
            "space": "Spacing", "ladder": "Proximity ladder", "shape": "Shape", "radius": "Radius by role",
            "motion": "Motion", "dur": "Durations", "sub": "Design system"},
     "es": {"color": "Color", "palette": "Paleta de color", "contrast": "Contraste", "type": "Tipografía", "scale": "Jerarquía",
            "space": "Espaciado", "ladder": "Escalera de proximidad", "shape": "Forma", "radius": "Radios por rol",
            "motion": "Movimiento", "dur": "Duraciones", "sub": "Sistema de diseño"}}


def flatten(node, path=(), out=None):
    out = {} if out is None else out
    if isinstance(node, dict) and "$value" in node:
        out[path] = node
    elif isinstance(node, dict):
        for k, v in node.items():
            if not k.startswith("$"):
                flatten(v, path + (k,), out)
    return out


def resolve(tokens, path, depth=0):
    v = tokens[path]["$value"]
    m = REF.match(v) if isinstance(v, str) else None
    if m and depth < 20:
        ref = tuple(m.group(1).split("."))
        if ref in tokens:
            return resolve(tokens, ref, depth + 1)
    return v


def px(v):
    m = re.match(r"^(-?\d*\.?\d+)\s*(px|rem|ms|s)?$", str(v))
    if not m:
        return None
    n = float(m.group(1)) * {"rem": 16, "s": 1000}.get(m.group(2), 1)
    return int(n) if n == int(n) else n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tokens")
    ap.add_argument("--title", required=True)
    ap.add_argument("--lang", default="en", choices=list(T))
    ap.add_argument("--version", default="v0.1.0")
    ap.add_argument("--out", required=True)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if os.path.exists(a.out) and not a.force:
        sys.exit(f"{a.out} exists; edit it, or use --force to regenerate from tokens.")
    tr = T[a.lang]
    with open(a.tokens, encoding="utf-8") as f:
        toks = flatten(json.load(f))
    sem = {p: resolve(toks, p) for p in toks if p[0] != "primitive"}

    colors = [(p, v) for p, v in sem.items() if p[0] == "color" and isinstance(v, str) and v.startswith("#")]
    palette = [{"name": "-".join(p[1:]), "hex": v, "token": "-".join(p)} for p, v in colors]
    texts = [c for c in palette if "text" in c["name"] or c["name"] in ("action", "base")]
    surfaces = [c for c in palette if any(k in c["name"] for k in ("surface", "background", "bg"))]
    pairs = [{"name": f'{t["name"]} / {s["name"]}', "fg": t["hex"], "bg": s["hex"]} for t in texts for s in surfaces][:8]

    sizes = {p[-1]: px(v) for p, v in sem.items() if p[:2] == ("font", "size") and px(v)}
    lhs = {p[-1]: px(v) for p, v in sem.items() if p[:2] in (("font", "line-height"), ("font", "lineHeight")) and px(v)}
    rows = [{"role": k, "size": v, "lh": lhs.get(k, ""), "token": f"font-size-{k}"}
            for k, v in sorted(sizes.items(), key=lambda kv: -kv[1])]

    space = {p[-1]: px(v) for p, v in sem.items() if p[0] == "space" and px(v) is not None}
    levels = [{"name": n, "px": space[n]} for n in LADDER if n in space]
    radius = [{"role": p[-1].replace("radius-", ""), "px": px(v) if px(v) is not None else 9999, "token": "-".join(p),
               "shape": next((s for s in ("small", "control", "input", "container", "overlay", "pill") if s in p[-1]), "container")}
              for p, v in sem.items() if p[0] == "radius"]
    durs = [{"recipe": p[-1], "duration": px(v)} for p, v in sem.items()
            if p[0] == "motion" and "dur" in p[-1] and px(v) is not None]

    pages = []
    if palette:
        cards = [{"type": "palette", "label": tr["palette"], "colors": palette}]
        if pairs:
            cards.append({"type": "contrast", "label": tr["contrast"], "pairs": pairs})
        pages.append({"title": tr["color"], "intro": "", "cards": cards})
    if rows:
        pages.append({"title": tr["type"], "intro": "", "cards": [{"type": "type-scale", "label": tr["scale"], "rows": rows}]})
    if levels:
        pages.append({"title": tr["space"], "intro": "", "cards": [{"type": "space-ladder", "label": tr["ladder"], "levels": levels}]})
    if radius:
        pages.append({"title": tr["shape"], "intro": "", "cards": [{"type": "radius", "label": tr["radius"], "values": radius}]})
    if durs:
        pages.append({"title": tr["motion"], "intro": "", "cards": [{"type": "motion", "label": tr["dur"], "rows": durs}]})

    doc = {"title": a.title, "subtitle": tr["sub"], "version": a.version, "lang": a.lang,
           "fonts": {"sans": "", "mono": "", "import": ""}, "sample": "", "pages": pages}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print(f"wrote {a.out}: {len(pages)} pages ({len(palette)} colors, {len(rows)} type roles, {len(levels)} space levels, "
          f"{len(radius)} radii, {len(durs)} durations)")
    print("next: fill fonts, sample, intros; add brand page, space-example, icons, components.")


if __name__ == "__main__":
    main()
