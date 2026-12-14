#!/usr/bin/env python3
"""Collect the icons a project actually uses, for the system document.

Usage:
  python3 collect_icons.py src/ --root . --out design/doc/icons.json --assets design/doc/assets/icons

Finds:
- local SVG files (referenced as-is, never modified);
- lucide-react / lucide-react-native imports: SVG rebuilt from the library's own
  icon data in node_modules (same geometry the app renders);
- name-based libraries (glyph fonts or system symbols, listed by name + uses):
  @expo/vector-icons, react-native-vector-icons, Material Symbols, SF Symbols,
  Compose Icons.*, Flutter Icons.*.
Output: icons.json with items [{name, library, uses, src?}] for build_doc.py.
"""
import argparse
import json
import os
import re
from collections import Counter, defaultdict

CODE = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".vue", ".svelte", ".astro", ".html", ".swift", ".kt", ".dart"}
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".expo", "Pods", ".dart_tool", "DerivedData", "coverage"}
LUCIDE = ("lucide-react", "lucide-react-native", "lucide-vue-next", "lucide-svelte")

RE_IMPORT = re.compile(r"import\s*\{([^}]*)\}\s*from\s*['\"](lucide-[\w-]+)['\"]", re.S)
RE_VECTOR = re.compile(r"<(\w+)\s[^>]*?name=[\"']([\w-]+)[\"']")
VECTOR_LIBS = re.compile(r"from\s*['\"](@expo/vector-icons|react-native-vector-icons/\w+)['\"]")
RE_SF = re.compile(r"(?:systemName|systemImage):\s*\"([\w.]+)\"")
RE_MAT_HTML = re.compile(r"material-symbols-\w+[\"'][^>]*>\s*([a-z0-9_]+)\s*<")
RE_COMPOSE = re.compile(r"\bIcons\.(Filled|Outlined|Rounded|Sharp|TwoTone|Default|AutoMirrored\.\w+)\.(\w+)")
RE_FLUTTER = re.compile(r"\bIcons\.([a-z][a-z0-9_]+)\b")


def walk(paths, exts):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for root, dirs, names in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
            for n in names:
                if os.path.splitext(n)[1] in exts:
                    yield os.path.join(root, n)


def lucide_index(root, pkg):
    """Map exported names to icon files using the package's own index."""
    base = os.path.join(root, "node_modules", pkg, "dist", "esm")
    idx = {}
    for fname in (f"{pkg}.js", "lucide-react.js", "lucide-react-native.js", "index.js"):
        f = os.path.join(base, fname)
        if os.path.exists(f):
            text = open(f, encoding="utf-8").read()
            for m in re.finditer(r"export\s*\{([^}]*)\}\s*from\s*['\"]\./icons/([\w-]+)\.js['\"]", text):
                for name in re.findall(r"default as (\w+)", m.group(1)):
                    idx[name] = os.path.join(base, "icons", m.group(2) + ".js")
            break
    return idx


def kebab(name):
    name = re.sub(r"^Lucide|Icon$", "", name)
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "-", name).lower()


def lucide_svg(path):
    """Rebuild the SVG from lucide's iconNode data (no geometry changes)."""
    text = open(path, encoding="utf-8").read()
    els = []
    for tag, attrs in re.findall(r"\[\s*\"(\w+)\"\s*,\s*\{([^}]*)\}\s*\]", text):
        kv = [(k, v) for k, v in re.findall(r"(\w[\w-]*):\s*\"([^\"]*)\"", attrs) if k != "key"]
        els.append(f"<{tag} " + " ".join(f'{k}="{v}"' for k, v in kv) + "/>")
    if not els:
        return None
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + "".join(els) + "</svg>")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="source dirs to scan (and SVG icon dirs)")
    ap.add_argument("--root", default=".", help="project root (where node_modules lives)")
    ap.add_argument("--out", required=True, help="icons.json path")
    ap.add_argument("--assets", required=True, help="dir for rebuilt library SVGs")
    a = ap.parse_args()

    uses = Counter()
    lib_of = {}
    lucide_names = defaultdict(set)

    for f in walk(a.paths, CODE):
        try:
            text = open(f, encoding="utf-8").read()
        except (UnicodeDecodeError, OSError):
            continue
        for names, pkg in RE_IMPORT.findall(text):
            for n in [x.split(" as ")[-1].strip() for x in names.split(",") if x.strip()]:
                orig = [x for x in names.split(",") if x.strip().endswith(n)][0].split(" as ")[0].strip()
                lucide_names[pkg].add(orig)
                key = ("lucide", orig)
                uses[key] += len(re.findall(r"<" + re.escape(n) + r"[\s/>]", text)) or 1
                lib_of[key] = pkg
        vec = VECTOR_LIBS.findall(text)
        if vec:
            for comp, name in RE_VECTOR.findall(text):
                key = (comp, name)
                uses[key] += 1
                lib_of[key] = vec[0] + "/" + comp if vec[0] == "@expo/vector-icons" else vec[0]
        for name in RE_SF.findall(text):
            uses[("sf", name)] += 1
            lib_of[("sf", name)] = "SF Symbols"
        for name in RE_MAT_HTML.findall(text):
            uses[("material", name)] += 1
            lib_of[("material", name)] = "Material Symbols"
        if f.endswith((".kt",)):
            for style, name in RE_COMPOSE.findall(text):
                key = ("compose", f"{style}.{name}")
                uses[key] += 1
                lib_of[key] = "Compose Material Icons"
        if f.endswith(".dart"):
            for name in RE_FLUTTER.findall(text):
                uses[("flutter", name)] += 1
                lib_of[("flutter", name)] = "Flutter Icons"

    os.makedirs(a.assets, exist_ok=True)
    out_dir = os.path.dirname(os.path.abspath(a.out))
    items = []

    for pkg, names in lucide_names.items():
        idx = lucide_index(a.root, pkg)
        for n in sorted(names):
            path = idx.get(n) or os.path.join(a.root, "node_modules", pkg, "dist", "esm", "icons", kebab(n) + ".js")
            item = {"name": kebab(n), "library": pkg, "uses": uses[("lucide", n)]}
            if os.path.exists(path):
                svg = lucide_svg(path)
                if svg:
                    dest = os.path.join(a.assets, kebab(n) + ".svg")
                    with open(dest, "w", encoding="utf-8") as fh:
                        fh.write(svg)
                    item["src"] = os.path.relpath(dest, out_dir)
            items.append(item)

    for (kind, name), n in uses.items():
        if kind == "lucide":
            continue
        items.append({"name": name, "library": lib_of[(kind, name)], "uses": n})

    for f in walk(a.paths, {".svg"}):
        items.append({"name": os.path.splitext(os.path.basename(f))[0], "library": "local SVG",
                      "uses": None, "src": os.path.relpath(os.path.abspath(f), out_dir)})

    items.sort(key=lambda i: (i["library"], -(i["uses"] or 0), i["name"]))
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump({"items": items}, fh, ensure_ascii=False, indent=1)
    by_lib = Counter(i["library"] for i in items)
    drawn = sum(1 for i in items if i.get("src"))
    print(f"wrote {a.out}: {len(items)} icons ({drawn} drawable) · " + ", ".join(f"{k} {v}" for k, v in by_lib.items()))
    missing = [i["name"] for i in items if i["library"] in LUCIDE and not i.get("src")]
    if missing:
        print("not found in node_modules (run npm install?): " + ", ".join(missing))


if __name__ == "__main__":
    main()
