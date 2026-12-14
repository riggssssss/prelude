#!/usr/bin/env python3
"""Fibonacci palette from one hue, with WCAG contrast check.

Usage:
  python3 fibo_color.py 205.5            # hue in degrees
  python3 fibo_color.py 205.5 --json     # JSON for tokens
  python3 fibo_color.py --contrast '#0F578C' '#F7FAFC'

Steps 1-2 (primary, text): averlo.co formula.
Steps 3-4 (background, accent) and neutral ramps: ours.
"""
import json
import math
import sys

FIB = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
GOLDEN_ANGLE = 360 / ((1 + 5 ** 0.5) / 2) ** 2  # 137.507...


def hsb_to_hex(h, s, b):
    s, b = s / 100, b / 100
    c = b * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = b - c
    sector = int(h // 60) % 6
    r, g, bl = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][sector]
    return "#" + "".join(f"{round((v + m) * 255):02X}" for v in (r, g, bl))


def hex_to_rgb(hx):
    hx = hx.lstrip("#")
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    return [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def luminance(hx):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in hex_to_rgb(hx)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hex_to_oklch(hx):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in hex_to_rgb(hx)]
    r, g, b = lin
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_to_hex(l, c, h):
    """OKLCH (l 0..1, c, h deg) to sRGB hex, reducing chroma until in gamut."""
    while True:
        a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
        l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = [
            4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_,
        ]
        if all(-1e-4 <= v <= 1 + 1e-4 for v in rgb) or c <= 0:
            break
        c -= 0.002
    gam = [12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in rgb]
    return "#" + "".join(f"{round(min(max(v, 0), 1) * 255):02X}" for v in gam)


def palette(h):
    accent_h = (h + GOLDEN_ANGLE) % 360
    colors = {
        "primary": {"hsb": [h, 55, 89], "source": "averlo step 1"},
        "text": {"hsb": [h, 89, 55], "source": "averlo step 2"},
        "background": {"hsb": [h, 3, 97], "source": "ours: S 3, B 97 (89+8)"},
        "accent": {"hsb": [round(accent_h, 1), 55, 89], "source": "ours: hue + 137.5 (golden angle)"},
        "accent-analog": {"hsb": [round((h + 34) % 360, 1), 55, 89], "source": "ours: hue + 34"},
        "accent-text": {"hsb": [round(accent_h, 1), 89, 55], "source": "ours: flipped accent pair"},
    }
    for v in colors.values():
        v["hex"] = hsb_to_hex(*v["hsb"])
    # Neutral ramps in OKLCH, tinted with primary's perceptual hue.
    # Light: L = 100 - F (fine steps near white, where surfaces live).
    # Dark: L = 13 + F up to 55 (fine steps near dark surface), text at L 97.
    _, _, h_ok = hex_to_oklch(colors["primary"]["hex"])
    chroma = 0.012
    light = {f"n-{100 - f}": oklch_to_hex((100 - f) / 100, chroma, h_ok) for f in FIB}
    dark = {f"n-{13 + f}": oklch_to_hex((13 + f) / 100, chroma, h_ok) for f in FIB[:-1]}
    dark["n-97"] = oklch_to_hex(0.97, chroma, h_ok)

    # Dark-mode roles (ours): primary/accent one Fibonacci step less saturated (55 -> 34) so they don't vibrate.
    colors["primary-dark"] = {"hsb": [h, 34, 89], "source": "ours: dark mode, S 55 -> 34"}
    colors["action-dark"] = {"hsb": [h, 34, 89], "source": "ours: dark mode action fill, dark text on it"}
    colors["accent-dark"] = {"hsb": [round(accent_h, 1), 34, 89], "source": "ours: dark mode accent"}
    # Semantic (conventional hues): soft background S8 B97, strong text/icon S89 B55.
    for name, hue in (("success", 145), ("warning", 40), ("error", 5), ("info", 210)):
        colors[f"{name}-soft"] = {"hsb": [hue, 8, 97], "source": "ours: semantic background S8 B97"}
        soft = hsb_to_hex(hue, 8, 97)
        for bright in (55, 34, 21):  # step B down the Fibonacci scale until body-text contrast on its soft bg
            if contrast(hsb_to_hex(hue, 89, bright), soft) >= 4.5:
                break
        colors[f"{name}"] = {"hsb": [hue, 89, bright], "source": f"ours: semantic text/icon S89 B{bright}"}
    for v in colors.values():
        v["hex"] = hsb_to_hex(*v["hsb"])
    return colors, light, dark


def contrast_table(colors, light=None, dark=None):
    named = dict(colors)
    for k, v in (light or {}).items():
        named[k + "@light"] = {"hex": v}
    for k, v in (dark or {}).items():
        named[k + "@dark"] = {"hex": v}
    colors = named
    pairs = [("text", "background"), ("text", "primary"), ("primary", "background"),
             ("accent", "background"), ("accent-text", "background"), ("#FFFFFF", "primary"),
             ("#FFFFFF", "text"), ("#FFFFFF", "accent-text"),
             ("n-45@light", "n-99@light"), ("n-45@light", "n-95@light"),
             ("n-97@dark", "n-14@dark"), ("n-68@dark", "n-14@dark"), ("n-68@dark", "n-21@dark"),
             ("primary-dark", "n-14@dark"), ("n-14@dark", "action-dark"),
             ("success", "success-soft"), ("warning", "warning-soft"), ("error", "error-soft"), ("info", "info-soft"),
             ("error", "background")]
    rows = []
    for a, b in pairs:
        ha = colors[a]["hex"] if a in colors else a
        hb = colors[b]["hex"] if b in colors else b
        r = contrast(ha, hb)
        use = "body text" if r >= 4.5 else "large text / icons / UI borders" if r >= 3 else "decoration only"
        rows.append((a, b, round(r, 2), use))
    return rows


def main(argv):
    if argv and argv[0] == "--contrast":
        print(round(contrast(argv[1], argv[2]), 2))
        return
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0 if argv else 1)
    try:
        h = float(argv[0]) % 360
    except ValueError:
        sys.exit(f"hue must be a number in degrees, got {argv[0]!r}. See --help.")
    colors, light, dark = palette(h)
    rows = contrast_table(colors, light, dark)
    if "--json" in argv:
        print(json.dumps({"colors": colors, "neutral-light": light, "neutral-dark": dark,
                          "contrast": rows}, ensure_ascii=False, indent=2))
        return
    for k, v in colors.items():
        hh, s, b = v["hsb"]
        print(f"{k:15} HSB {hh:6}° {s:3}% {b:3}%  {v['hex']}  ({v['source']})")
    print("\nNeutral light (L = 100 - F):", " ".join(f"{k}={v}" for k, v in light.items()))
    print("Neutral dark (L = 13 + F): ", " ".join(f"{k}={v}" for k, v in dark.items()))
    print("\nWCAG 2.x contrast:")
    for a, b, r, use in rows:
        print(f"  {a:14} on {b:13} {r:5}:1  {use}")


if __name__ == "__main__":
    main(sys.argv[1:])
