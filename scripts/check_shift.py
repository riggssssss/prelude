#!/usr/bin/env python3
"""Find layout that moves when the user operates a control (STABILITY.md).

Opens the page, operates every toggle it finds (tabs, segmented controls,
radios, switches, checkboxes, aria-pressed buttons) one option at a time, and
reports what moved above the content: the control itself, its group,
headings, other controls, and the top of the first list or table. The content
from there down is supposed to change and is ignored.

  python3 check_shift.py http://localhost:5173
  python3 check_shift.py http://localhost:5173/clients --width 390
  python3 check_shift.py URL --click "Cena" --click "Comida"   # specific labels, in order

Needs Playwright for Python (`pip install playwright`; uses the local Chrome,
else `playwright install chromium`). Exit 1 if anything moved.
"""
import argparse
import sys

TOLERANCE = 1  # px

MEASURE = r"""
() => {
  const pick = 'h1,h2,h3,header p,[role=tablist],[role=radiogroup],fieldset,[role=tab],[role=radio],' +
               '[role=switch],label:has(input),button,[aria-pressed],a[role=button],nav,ul,ol,table,dl';
  const path = (e) => { const p = []; for (; e && e !== document.body; e = e.parentElement) {
      const i = e.parentElement ? [...e.parentElement.children].indexOf(e) : 0; p.unshift(e.tagName + i); }
    return p.join('>'); };
  const inList = (e) => !!e.parentElement.closest('li,tbody,dd,[data-shift-ok]');
  const out = {};
  for (const e of document.querySelectorAll(pick)) {
    if (inList(e)) continue;
    const r = e.getBoundingClientRect();
    if (!r.width && !r.height) continue;
    const kind = /^(UL|OL|TABLE|DL)$/.test(e.tagName) ? 'list' :
                 /^H[1-3]$/.test(e.tagName) || e.matches('header p') ? 'text' : 'control';
    out[path(e)] = {x: r.x + scrollX, y: r.y + scrollY, w: r.width, h: r.height, kind,
                    label: (e.getAttribute('aria-label') || e.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40),
                    tag: e.tagName.toLowerCase()};
  }
  return out;
}
"""

TOGGLES = r"""
() => {
  const sel = '[role=tab],[role=radio],input[type=radio],input[type=checkbox],[role=switch],[aria-pressed]';
  const seen = new Set(), out = [];
  for (const e of document.querySelectorAll(sel)) {
    const target = e.matches('input') ? (e.closest('label') || e) : e;
    const text = (target.getAttribute('aria-label') || target.textContent || e.value || '').trim().replace(/\s+/g, ' ');
    if (!text || seen.has(text)) continue;
    seen.add(text); out.push(text.slice(0, 60));
  }
  return out;
}
"""


def diff(before, after):
    """Only what sits above the content: everything from the first list or table
    down is the part that is meant to change, except that list's own top."""
    lists = [b["y"] for b in before.values() if b["kind"] == "list"]
    content_top = min(lists) if lists else float("inf")
    moved = []
    for key, b in before.items():
        a = after.get(key)
        if not a:
            continue
        if b["y"] > content_top + TOLERANCE or (b["kind"] == "list" and b["y"] > content_top):
            continue
        dx, dy, dw = a["x"] - b["x"], a["y"] - b["y"], a["w"] - b["w"]
        dh = a["h"] - b["h"]
        if b["kind"] == "list":
            if abs(dy) > TOLERANCE or abs(dx) > TOLERANCE:
                moved.append((b, dx, dy, 0, 0))
        elif max(abs(dx), abs(dy), abs(dw), abs(dh) if b["kind"] == "control" else 0) > TOLERANCE:
            moved.append((b, dx, dy, dw, dh if b["kind"] == "control" else 0))
    return moved


def fmt(m):
    b, dx, dy, dw, dh = m
    parts = []
    if abs(dx) > TOLERANCE or abs(dy) > TOLERANCE:
        parts.append(f"moved {dx:+.0f},{dy:+.0f}px")
    if abs(dw) > TOLERANCE or abs(dh) > TOLERANCE:
        parts.append(f"resized {dw:+.0f}x{dh:+.0f}px")
    what = {"list": "top of list", "text": "heading", "control": "control"}[b["kind"]]
    return f"  {what} <{b['tag']}> \"{b['label']}\": {', '.join(parts)}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=900)
    ap.add_argument("--click", action="append", help="label of a control to operate (repeatable, in order)")
    a = ap.parse_args()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("needs Playwright: pip install playwright")

    total = 0
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": a.width, "height": a.height})
        page.emulate_media(reduced_motion="reduce")
        page.goto(a.url, wait_until="networkidle")
        labels = a.click or page.evaluate(TOGGLES)
        if not labels:
            print("No toggles found. Pass --click <label> for buttons that change the screen.")
        base = page.evaluate(MEASURE)
        for label in labels:
            loc = page.get_by_text(label, exact=True).first
            if not loc.count():
                loc = page.get_by_role("button", name=label).first
            if not loc.count():
                print(f"skip \"{label}\": not found")
                continue
            loc.click()
            page.wait_for_timeout(600)  # after transitions settle
            now = page.evaluate(MEASURE)
            moved = diff(base, now)
            if moved:
                total += len(moved)
                print(f"\"{label}\" at {a.width}px:")
                for m in moved:
                    print(fmt(m))
            base = now
        browser.close()
    print(f"\n{total} shifts." if total else "\nNothing moved.")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
