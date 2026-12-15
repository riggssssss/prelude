#!/usr/bin/env python3
"""Double-stranded type scale 13/16 x phi, per device class.

Usage:
  python3 type_scale.py                    # operate surface (apps, tools): the default
  python3 type_scale.py --surface read     # articles, docs, long reading
  python3 type_scale.py --surface persuade # landing, portfolio, campaign
  python3 type_scale.py --step 1           # everything one step bigger
  python3 type_scale.py --title-step 1     # titles and display only
  python3 type_scale.py --body-step 1      # body, label, caption only
  python3 type_scale.py --density high     # high | medium | low (titles only)
  python3 type_scale.py --body-min 13      # exception: dense desktop tool
  python3 type_scale.py --css              # fluid CSS vars with clamp()
  python3 type_scale.py --base 17          # iOS: strand anchored on 17pt body (Dynamic Type)

One step ~ x1.27 (sqrt phi); scale alternates 1.23 / 1.31.
Line height: running text (body, and caption on read surfaces) = two steps up
(~1.6); single-line UI text and titles = next step (~1.25-1.3).
"""
import argparse

PHI = (1 + 5 ** 0.5) / 2
def make_scale(base=16):
    return [v for v in sorted({round(b * PHI ** n) for b in (13, base) for n in range(-2, 5)}) if v >= 10]


SCALE = make_scale()
# 10 13 16 21 26 34 42 55 68 89 110 144
#  0  1  2  3  4  5  6  7  8  9  10  11

# scale index per class: mobile, tablet, desktop (medium density)
SURFACES = {
    # Apps and tools. Like Apple and Material: the item title is the UI size at a
    # heavier weight (iOS headline 17 semibold, M3 titleMedium 16); screen titles
    # stop at 34 (iOS large title), no page-size display inside the product.
    "operate": {
        "caption": (1, 1, 1),
        "label":   (2, 2, 2),
        "ui":      (2, 2, 2),
        "body":    (2, 2, 2),
        "title-3": (2, 2, 2),
        "title-2": (3, 3, 3),
        "title-1": (4, 5, 5),
        "display": (5, 6, 6),
    },
    # Long reading: the original content scale.
    "read": {
        "caption": (1, 1, 1),
        "label":   (1, 2, 2),
        "body":    (2, 2, 2),
        "title-3": (3, 3, 3),
        "title-2": (4, 4, 4),
        "title-1": (5, 5, 6),
        "display": (6, 7, 8),
    },
    # Landing and portfolio: titles one step stronger.
    "persuade": {
        "caption": (1, 1, 1),
        "label":   (1, 2, 2),
        "body":    (2, 2, 2),
        "title-3": (3, 3, 4),
        "title-2": (4, 5, 5),
        "title-1": (5, 6, 7),
        "display": (7, 8, 9),
    },
}
ROLES = SURFACES["operate"]
TITLES = {"title-3", "title-2", "title-1", "display"}
RUNNING = {"body"}  # two steps of line height; everything else one
DENSITY_ROLES = {"operate": {"title-1", "display", "label"}}
DENSITY = {"high": -1, "medium": 0, "low": 1}
CLASSES = ("mobile <600", "tablet 600-1199", "desktop >=1200")
VW = (360, 1440)


def table(step, title_step, body_step, density, body_min, surface="operate"):
    rows = {}
    dens_roles = DENSITY_ROLES.get(surface, TITLES)
    running = RUNNING | ({"caption", "label"} if surface != "operate" else set())
    for role, idxs in SURFACES[surface].items():
        extra = step + (title_step if role in TITLES else body_step)
        if role in dens_roles and not (role == "label" and density != "high"):
            extra += DENSITY[density]  # labels only get denser, never bigger
        vals = []
        for i in idxs:
            j = max(1, min(len(SCALE) - 3, i + extra))
            vals.append((SCALE[j], SCALE[j + 2] if role in running else SCALE[j + 1]))
        rows[role] = vals
    # Titles stay strictly ordered after any shift: bump to the next step.
    chain = ["title-2", "title-1", "display"]
    for lower, upper in zip(chain, chain[1:]):
        for c in range(3):
            if rows[upper][c][0] <= rows[lower][c][0]:
                j = SCALE.index(rows[lower][c][0]) + 1
                rows[upper][c] = (SCALE[j], SCALE[j + 1])
    # Body never below minimum (16 web): legibility doesn't depend on screen width.
    floor = (body_min, SCALE[SCALE.index(body_min) + 2]) if body_min in SCALE else (body_min, round(body_min * 1.6))
    rows["body"] = [floor if t < body_min else (t, lh) for t, lh in rows["body"]]
    return rows


def warnings(rows, surface="operate"):
    order = ["caption", "body", "title-3", "title-2", "title-1", "display"]
    if surface == "operate":
        order.remove("title-3")  # same size as ui/body by design, heavier weight
    out = []
    for c, cls in enumerate(CLASSES):
        for a, b in zip(order, order[1:]):
            if rows[a][c][0] >= rows[b][c][0]:
                out.append(f"warning: {cls}: {a} ({rows[a][c][0]}) not smaller than {b} ({rows[b][c][0]}); separate by weight or one more step")
    return out


def clamp(lo, hi):
    if lo == hi:
        return f"{lo / 16:g}rem"
    slope = (hi - lo) / (VW[1] - VW[0])
    base = lo - slope * VW[0]
    # rem + vw term keeps browser zoom working (WCAG 1.4.4).
    return f"clamp({lo / 16:g}rem, {base / 16:.4f}rem + {slope * 100:.4f}vw, {hi / 16:g}rem)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--step", type=int, default=0)
    ap.add_argument("--title-step", type=int, default=0)
    ap.add_argument("--body-step", type=int, default=0)
    ap.add_argument("--density", choices=DENSITY, default="medium")
    ap.add_argument("--surface", choices=SURFACES, default="operate",
                    help="operate: apps and tools · read: long reading · persuade: landing, portfolio")
    ap.add_argument("--body-min", type=int, default=16)
    ap.add_argument("--css", action="store_true")
    ap.add_argument("--base", type=int, default=16, help="body size strand: 16 web/Android, 17 iOS")
    a = ap.parse_args()
    global SCALE
    SCALE = make_scale(a.base)
    if a.base != 16 and a.body_min == 16:
        a.body_min = a.base
    rows = table(a.step, a.title_step, a.body_step, a.density, a.body_min, a.surface)

    if a.css:
        print(":root {")
        for role, vals in rows.items():
            print(f"  --font-size-{role}: {clamp(vals[0][0], vals[2][0])};")
            print(f"  --line-height-{role}: {vals[2][1] / vals[2][0]:.3f};")
        print("}")
        return

    print(f"Scale: {' · '.join(map(str, SCALE))}")
    print(f"Surface: {a.surface} · step {a.step:+d}, titles {a.title_step:+d}, body {a.body_step:+d}, density {a.density}\n")
    print(f"{'role':10}" + "".join(f"{c:>18}" for c in CLASSES))
    for role, vals in rows.items():
        print(f"{role:10}" + "".join(f"{f'{t}/{lh}':>18}" for t, lh in vals))
    for w in warnings(rows, a.surface):
        print(w)
    if a.surface == "operate":
        print("\nui: single-line text (list rows, table cells, inputs, menus). body: paragraphs only.")
        print("title-3: item and card titles, ui size at a heavier weight (600).")
    print("\nsize/line-height px. iOS: 17pt body + Dynamic Type; Android: sp. See TYPOGRAPHY.md.")


if __name__ == "__main__":
    main()
