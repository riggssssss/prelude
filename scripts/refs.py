#!/usr/bin/env python3
"""Visual references: store images, tag what the user likes, extract palettes.

Usage:
  python3 refs.py add <image path or URL> --aspects typography,color --note "love the tight headlines"
  python3 refs.py add shot.png --aspects overall --avoid --note "too busy"
  python3 refs.py set 3 --analysis "Geometric grotesque, large x-height..."    # agent writes analysis
  python3 refs.py set 3 --similar "Satoshi (free, Fontshare); General Sans (free)"
  python3 refs.py list [--aspect typography]
  python3 refs.py palette <image>                                              # palette only
  --dir design/references (default)

Images are copied byte-for-byte into the folder (never edited). Palette: dominant
colors with their share of the image, merged in OKLab. Needs Pillow, or macOS sips.
"""
import argparse
import datetime
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request

ASPECTS = ["overall", "typography", "color", "layout", "spacing", "iconography", "imagery", "illustration",
           "motion", "components", "texture", "tone", "logo"]
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".svg", ".avif"}


def pixels(path):
    """Downsampled RGB pixels. Pillow first, sips + BMP fallback (macOS)."""
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
        im.thumbnail((96, 96))
        return list(im.getdata())
    except ImportError:
        pass
    except Exception:
        return []
    if not shutil.which("sips"):
        return []
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "x.bmp")
        r = subprocess.run(["sips", "-s", "format", "bmp", "-Z", "96", path, "--out", out],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if r.returncode or not os.path.exists(out):
            return []
        data = open(out, "rb").read()
    off = struct.unpack_from("<I", data, 10)[0]
    w, h = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    if bpp not in (24, 32):
        return []
    step = bpp // 8
    row = (w * step + 3) & ~3
    px = []
    for y in range(abs(h)):
        base = off + y * row
        for x in range(w):
            b, g, r_ = data[base + x * step: base + x * step + 3]
            px.append((r_, g, b))
    return px


def oklab(rgb):
    lin = [(c / 255) / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb]
    r, g, b = lin
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def palette(path, n=6):
    px = pixels(path)
    if not px:
        return []
    buckets = {}
    for p in px:
        k = tuple(c >> 3 for c in p)  # 32 levels per channel
        e = buckets.setdefault(k, [0, 0, 0, 0])
        e[0] += p[0]; e[1] += p[1]; e[2] += p[2]; e[3] += 1
    cols = sorted(([e[0] / e[3], e[1] / e[3], e[2] / e[3], e[3]] for e in buckets.values()), key=lambda c: -c[3])
    merged = []  # merge perceptually close colors (OKLab distance)
    for c in cols:
        lab = oklab(c[:3])
        for m in merged:
            if math.dist(lab, m["lab"]) < 0.06:
                t = m["n"] + c[3]
                m["rgb"] = [(m["rgb"][i] * m["n"] + c[i] * c[3]) / t for i in range(3)]
                m["n"] = t
                break
        else:
            merged.append({"rgb": c[:3], "n": c[3], "lab": lab})
    total = sum(m["n"] for m in merged)
    top = sorted(merged, key=lambda m: -m["n"])[:n]
    return [{"hex": "#" + "".join(f"{round(v):02X}" for v in m["rgb"]), "share": round(100 * m["n"] / total, 1)} for m in top]


def size(path):
    try:
        from PIL import Image
        return list(Image.open(path).size)
    except Exception:
        pass
    if shutil.which("sips"):
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
        nums = re.findall(r"pixel(?:Width|Height):\s*(\d+)", out)
        if len(nums) == 2:
            return [int(nums[0]), int(nums[1])]
    return None


def load(d):
    p = os.path.join(d, "references.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {"references": []}


def save(d, data):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "references.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "ref"


def cmd_add(a):
    aspects = [x.strip() for x in a.aspects.split(",") if x.strip()]
    bad = [x for x in aspects if x not in ASPECTS]
    if bad:
        sys.exit(f"unknown aspect(s): {', '.join(bad)}. Use: {', '.join(ASPECTS)}")
    data = load(a.dir)
    rid = max([r["id"] for r in data["references"]] + [0]) + 1
    os.makedirs(a.dir, exist_ok=True)
    src = a.source
    if re.match(r"^https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "prelude-refs"})
        with urllib.request.urlopen(req, timeout=20) as r:
            ctype = r.headers.get("Content-Type", "")
            if not ctype.startswith("image/"):
                sys.exit(f"URL is not an image ({ctype or 'unknown type'}). Save the image and pass the file instead.")
            ext = "." + ctype.split("/")[1].split(";")[0].replace("jpeg", "jpg").replace("svg+xml", "svg")
            body = r.read()
        name = f"{rid:02d}-{slug(os.path.basename(src.split('?')[0]) or 'web')}{'' if src.lower().endswith(ext) else ext}"
        dest = os.path.join(a.dir, name)
        with open(dest, "wb") as f:
            f.write(body)
    else:
        if not os.path.isfile(src):
            sys.exit(f"not found: {src}")
        ext = os.path.splitext(src)[1].lower()
        if ext not in IMG_EXT:
            sys.exit(f"not an image: {src}")
        name = f"{rid:02d}-{slug(os.path.splitext(os.path.basename(src))[0])}{ext}"
        dest = os.path.join(a.dir, name)
        shutil.copyfile(src, dest)  # byte-for-byte
    ref = {"id": rid, "file": name, "source": src, "aspects": aspects, "avoid": a.avoid, "note": a.note or "",
           "added": datetime.date.today().isoformat(), "size": size(dest),
           "palette": palette(dest) if ext != ".svg" else [], "analysis": "", "similar": ""}
    data["references"].append(ref)
    save(a.dir, data)
    pal = " ".join(f'{c["hex"]} {c["share"]}%' for c in ref["palette"])
    print(f"ref {rid:02d} {'AVOID ' if a.avoid else ''}[{', '.join(aspects)}] {dest}")
    if pal:
        print(f"  palette: {pal}")
    print("  next: look at the image, then `refs.py set {} --analysis \"...\"` for the tagged aspects only.".format(rid))


def cmd_set(a):
    data = load(a.dir)
    ref = next((r for r in data["references"] if r["id"] == a.id), None)
    if not ref:
        sys.exit(f"no reference {a.id}")
    for k in ("analysis", "similar", "note"):
        v = getattr(a, k)
        if v is not None:
            ref[k] = v
    if a.aspects:
        ref["aspects"] = [x.strip() for x in a.aspects.split(",") if x.strip()]
    if a.avoid is not None:
        ref["avoid"] = a.avoid == "yes"
    save(a.dir, data)
    print(f"ref {a.id:02d} updated")


def cmd_list(a):
    refs = load(a.dir)["references"]
    if a.aspect:
        refs = [r for r in refs if a.aspect in r["aspects"] or "overall" in r["aspects"]]
    if not refs:
        print("No references yet. Add one: refs.py add <image> --aspects <aspect> --note \"what you like\"")
        return
    for r in refs:
        flag = "AVOID " if r.get("avoid") else ""
        print(f"{r['id']:02d} {flag}[{', '.join(r['aspects'])}] {r['file']}  {r.get('note', '')}")
        if r.get("analysis"):
            print(f"   analysis: {r['analysis'][:160]}")
        if r.get("similar"):
            print(f"   similar: {r['similar'][:160]}")
        if r.get("palette"):
            print("   palette: " + " ".join(f'{c["hex"]} {c["share"]}%' for c in r["palette"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default="design/references")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("source")
    p.add_argument("--aspects", default="overall", help=", ".join(ASPECTS))
    p.add_argument("--note")
    p.add_argument("--avoid", action="store_true", help="what NOT to do")
    p = sub.add_parser("set")
    p.add_argument("id", type=int)
    p.add_argument("--analysis")
    p.add_argument("--similar")
    p.add_argument("--note")
    p.add_argument("--aspects")
    p.add_argument("--avoid", choices=["yes", "no"])
    p = sub.add_parser("list")
    p.add_argument("--aspect", choices=ASPECTS)
    p = sub.add_parser("palette")
    p.add_argument("image")
    a = ap.parse_args()
    if a.cmd == "add":
        cmd_add(a)
    elif a.cmd == "set":
        cmd_set(a)
    elif a.cmd == "list":
        cmd_list(a)
    else:
        print(json.dumps(palette(a.image), indent=1))


if __name__ == "__main__":
    main()
