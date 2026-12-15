#!/usr/bin/env python3
"""Fast path for a small token change: one command, a few seconds (TOKENS.md).

Changes one token's value, checks contrast, regenerates the platform files,
updates IDENTITY.md and the changelog. Run from anywhere inside the project.

  python3 quick_change.py color.action darker          # next darker step of its ramp
  python3 quick_change.py color-action lighter
  python3 quick_change.py color.action '#6F520C'       # a value (an existing primitive is reused)
  python3 quick_change.py color.action darker --mode both    # light and dark files
  python3 quick_change.py radius.control 13            # numbers too (px or ms in its own unit)
  python3 quick_change.py color.action darker --dry-run

Stops without writing if a contrast pair falls below its WCAG minimum,
unless --force (then log the exception). Docs and PDF are left for `docs`.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REF = re.compile(r"^\{([^}]+)\}$")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def find_root():
    cur = os.getcwd()
    while True:
        if os.path.isfile(os.path.join(cur, "IDENTITY.md")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            die("no IDENTITY.md here or above")
        cur = parent


def token_json(root):
    with open(os.path.join(root, "IDENTITY.md"), encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"tokens?\s*:\s*([^\n]+)", text, re.I)
    if m:
        for cand in re.findall(r"[\w./-]+\.json", m.group(1)):
            p = os.path.join(root, cand)
            if os.path.isfile(p) and "dark" not in os.path.basename(p):
                return p
    p = os.path.join(root, "design", "tokens", "tokens.json")
    return p if os.path.isfile(p) else die("tokens.json not found (IDENTITY.md `Tokens:` line)")


def node_at(tree, path):
    for k in path:
        if not isinstance(tree, dict) or k not in tree:
            return None
        tree = tree[k]
    return tree if isinstance(tree, dict) and "$value" in tree else None


def find_token(tree, name):
    """Accept color.action, color-action or action (unique)."""
    for sep in (".", "-"):
        parts = name.split(sep)
        for cut in range(len(parts), 0, -1):
            path = parts[:cut - 1] + [sep.join(parts[cut - 1:])] if sep == "-" else parts
            if node_at(tree, path):
                return path
            if sep == ".":
                break
    hits = []

    def walk(node, path):
        if isinstance(node, dict) and "$value" in node:
            if "-".join(path).endswith(name.replace(".", "-")):
                hits.append(path)
        elif isinstance(node, dict):
            for k, v in node.items():
                if not k.startswith("$"):
                    walk(v, path + [k])

    walk(tree, [])
    exact = [h for h in hits if h[-1] == name.split(".")[-1]]
    if len(exact) == 1:
        return exact[0]
    if len(hits) == 1:
        return hits[0]
    die(f"token '{name}' {'is ambiguous: ' + ', '.join('.'.join(h) for h in hits) if hits else 'not found'}")


def resolve(tree, value, depth=0):
    m = REF.match(value) if isinstance(value, str) else None
    if m and depth < 10:
        n = node_at(tree, m.group(1).split("."))
        return resolve(tree, n["$value"], depth + 1) if n else value
    return value


def lum(hexv):
    def ch(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    h = hexv.lstrip("#")
    r, g, b = (ch(h[i:i + 2]) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ramp_step(tree, ref_path, direction):
    """Next darker/lighter sibling of a primitive, by luminance."""
    group = node_parent(tree, ref_path)
    sibs = [(k, v["$value"]) for k, v in group.items()
            if isinstance(v, dict) and isinstance(v.get("$value"), str) and HEX.match(v["$value"])]
    family = ref_path[-1].split("-")[0] if "-" in ref_path[-1] else None
    same = [kv for kv in sibs if family and kv[0].split("-")[0] == family]
    if len(same) >= 2:
        sibs = same  # keep the saturation family (keys like 89-55: saturation-brightness)
    sibs.sort(key=lambda kv: lum(kv[1]))
    keys = [k for k, _ in sibs]
    i = keys.index(ref_path[-1])
    j = i - 1 if direction == "darker" else i + 1
    if not 0 <= j < len(keys):
        die(f"no {direction} step in {'.'.join(ref_path[:-1])}; give a value")
    return ref_path[:-1] + [keys[j]], sibs[j][1]


def node_parent(tree, path):
    for k in path[:-1]:
        tree = tree[k]
    return tree


def find_primitive(tree, hexv):
    found = []

    def walk(node, path):
        if isinstance(node, dict) and "$value" in node:
            if isinstance(node["$value"], str) and node["$value"].lower() == hexv.lower() and path[0] == "primitive":
                found.append(path)
        elif isinstance(node, dict):
            for k, v in node.items():
                if not k.startswith("$"):
                    walk(v, path + [k])

    walk(tree, [])
    return found[0] if found else None


def pairs_for(tree, path):
    """Contrast pairs that matter for a color token, with their WCAG minimum."""
    name = path[-1]
    group = node_parent(tree, path)
    textish = re.search(r"(^|-)(text|fg|ink|icon|link)", name)
    out = []
    partner = name[3:] if name.startswith("on-") else f"on-{name}"
    if partner in group:
        out.append((partner, 4.5))
    if not name.startswith("on-"):
        for ground in ("surface", "background", "bg", "canvas", "panel", "ground", "paper"):
            if ground in group and ground != name:
                out.append((ground, 4.5 if textish else 3.0))
    return out


def apply(path_file, name, change, force, dry, label):
    with open(path_file, encoding="utf-8") as f:
        tree = json.load(f)
    path = find_token(tree, name)
    node = node_at(tree, path)
    old_raw = node["$value"]
    old = resolve(tree, old_raw)
    m = REF.match(old_raw) if isinstance(old_raw, str) else None

    if change in ("darker", "lighter"):
        if not (isinstance(old, str) and HEX.match(old)):
            die(f"{'.'.join(path)} is not a hex color; give a value")
        if m and m.group(1).startswith("primitive"):
            new_ref, new = ramp_step(tree, m.group(1).split("."), change)
            new_raw = "{" + ".".join(new_ref) + "}"
        else:
            die(f"{'.'.join(path)} has a raw value, no ramp to step on; give a value")
    elif HEX.match(change):
        new = change.upper()
        prim = find_primitive(tree, new)
        new_raw = "{" + ".".join(prim) + "}" if prim else new
    else:
        try:
            float(re.sub(r"(px|ms|rem)$", "", change))
        except ValueError:
            die("change must be darker, lighter, a #RRGGBB color or a number")
        unit = re.search(r"(px|ms|rem)$", str(old))
        new = change if re.search(r"(px|ms|rem)$", change) or not unit else change + unit.group(1)
        new_raw = new

    checks = []
    if isinstance(new, str) and HEX.match(new):
        for other, minimum in pairs_for(tree, path):
            ov = resolve(tree, node_parent(tree, path)[other]["$value"])
            if isinstance(ov, str) and HEX.match(ov):
                checks.append((other, contrast(new, ov), minimum))
    failed = [c for c in checks if c[1] < c[2]]
    token = "-".join(path) if path[0] != "primitive" else ".".join(path)
    print(f"{label}: {token} {old} -> {new}" + (f"  ({new_raw})" if new_raw != new else ""))
    for other, ratio, minimum in checks:
        print(f"  contrast with {other}: {ratio:.2f}:1 (min {minimum:g}) {'ok' if ratio >= minimum else 'FAIL'}")
    if failed and not force:
        die("contrast below minimum; nothing written. Pick another value, or --force and log the exception.")
    if not dry:
        node["$value"] = new_raw
        with open(path_file, "w", encoding="utf-8") as f:
            json.dump(tree, f, indent=2, ensure_ascii=False)
            f.write("\n")
    return token, old, new


def regenerate(root, tokens_path, dry):
    pkg = os.path.join(root, "package.json")
    if os.path.isfile(pkg):
        with open(pkg, encoding="utf-8") as f:
            scripts = json.load(f).get("scripts", {})
        for name, cmd in scripts.items():
            if "build_tokens" in cmd:
                print(f"regenerate: npm run {name}")
                if not dry:
                    subprocess.run(["npm", "run", "-s", name], cwd=root, check=True)
                return
    folder = os.path.dirname(tokens_path)
    css = os.path.join(folder, "tokens.css")
    if os.path.isfile(css):
        cmd = [sys.executable, os.path.join(HERE, "build_tokens.py"), tokens_path, "--out", folder, "--formats", "css"]
        dark = os.path.join(folder, "tokens.dark.json")
        if os.path.isfile(dark):
            cmd[3:3] = ["--dark", dark]
        print("regenerate: build_tokens.py -> " + os.path.relpath(css, root))
        if not dry:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        return
    print("regenerate: no build command found; run the project's token build")


def record(root, changes, dry):
    ident = os.path.join(root, "IDENTITY.md")
    with open(ident, encoding="utf-8") as f:
        text = f.read()
    new_text = text
    for token, old, new in changes:
        if isinstance(old, str) and isinstance(new, str):
            lines = new_text.split("\n")
            for i, line in enumerate(lines):
                if token.split("-", 1)[-1] in line and old in line:
                    lines[i] = line.replace(old, new)
            new_text = "\n".join(lines)
    m = re.search(r"\b(\d+)\.(\d+)\.(\d+)\b", new_text)
    version = None
    if m:
        version = f"{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}"
        new_text = new_text[:m.start()] + version + new_text[m.end():]
    log = os.path.join(root, "design", "CHANGELOG.md")
    entry = "\n".join(f"- `{t}`: {o} → {n}" for t, o, n in changes)
    if not dry:
        with open(ident, "w", encoding="utf-8") as f:
            f.write(new_text)
        if os.path.isfile(log):
            with open(log, encoding="utf-8") as f:
                ch = f.read()
            head = f"## {version or 'Unreleased'} · {datetime.date.today().isoformat()}"
            parts = ch.split("\n## ", 1)
            ch = parts[0].rstrip() + f"\n\n{head}\n{entry}\n" + ("\n## " + parts[1] if len(parts) > 1 else "")
            with open(log, "w", encoding="utf-8") as f:
                f.write(ch)
    print(f"recorded: IDENTITY.md{' v' + version if version else ''}, design/CHANGELOG.md. Docs and PDF: next `/prelude docs`.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("token")
    ap.add_argument("change")
    ap.add_argument("--mode", choices=["light", "dark", "both"], default="light")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    root = find_root()
    light = token_json(root)
    dark = os.path.join(os.path.dirname(light), "tokens.dark.json")
    files = []
    if a.mode in ("light", "both"):
        files.append((light, "light"))
    if a.mode in ("dark", "both"):
        if not os.path.isfile(dark):
            die("no tokens.dark.json next to tokens.json")
        files.append((dark, "dark"))
    changes = [apply(p, a.token, a.change, a.force, a.dry_run, label) for p, label in files]
    if a.mode == "light" and os.path.isfile(dark):
        print("  dark mode unchanged (--mode both to change it too)")
    regenerate(root, light, a.dry_run)
    record(root, [c for c, (_, lbl) in zip(changes, files) if lbl == "light"] or changes, a.dry_run)


if __name__ == "__main__":
    main()
