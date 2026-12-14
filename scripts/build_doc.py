#!/usr/bin/env python3
"""Render the design system document (brand-guideline style) to HTML and PDF.

Usage:
  python3 build_doc.py design/doc/content.json --out design/doc/system.pdf
  python3 build_doc.py content.json --out system.pdf --html-only

content.json: {title, subtitle, version, date, lang, fonts:{sans, mono, import},
  pages:[{title, cards:[{type, span, ...}]}]}. Card types and fields: see DOCUMENT.md.
Images (logo, image cards) are embedded, so the HTML is self-contained.
PDF via headless Chrome/Chromium (A4 landscape, one page per section).
"""
import argparse
import base64
import html
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys

SPAN = {"full": 6, "twothirds": 4, "half": 3, "third": 2}
CHROME = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium",
          "google-chrome", "chromium", "chromium-browser", "chrome"]

# Screen preview only: scale A4 pages to the window width (print/PDF untouched).
FIT_JS = ("<script>(function(){var r=document.documentElement;function f(){"
          "r.style.setProperty('--fit',Math.max(.3,(r.clientWidth-48)/1122.52).toFixed(3))}"
          "f();addEventListener('resize',f)})()</script>")

# Logos are embedded byte for byte. Many SVGs sit on a big empty artboard, so the mark
# reads tiny and off-centre. This measures the painted area in the browser and crops the
# *display* to it (wrapper + offset). The file is never edited.
TRIM_JS = r"""<script>(function(){
function bytes(s){var b=atob(s.split(',')[1]),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return new TextDecoder().decode(u)}
function trim(w){var img=w.querySelector('img'),H=parseFloat(w.dataset.h),src=img.getAttribute('src');
if(src.indexOf('data:image/svg')!==0)return;
var svg=new DOMParser().parseFromString(bytes(src),'image/svg+xml').documentElement;if(!svg||svg.nodeName!=='svg')return;
var vb=(svg.getAttribute('viewBox')||'').trim().split(/[\s,]+/).map(Number);
if(vb.length!==4||vb.some(isNaN))vb=[0,0,parseFloat(svg.getAttribute('width')),parseFloat(svg.getAttribute('height'))];
if(!(vb[2]>0&&vb[3]>0))return;
var box=document.createElement('div');box.style.cssText='position:absolute;left:-200000px;top:0';
svg=document.importNode(svg,true);svg.setAttribute('width',vb[2]);svg.setAttribute('height',vb[3]);svg.setAttribute('preserveAspectRatio','none');
box.appendChild(svg);document.body.appendChild(box);
var inv=svg.getScreenCTM().inverse(),x0=1/0,y0=1/0,x1=-1/0,y1=-1/0;
svg.querySelectorAll('path,rect,circle,ellipse,line,polyline,polygon,text,use,image').forEach(function(el){
 if(el.closest('defs,clipPath,mask,symbol,pattern,marker'))return;
 var cs=getComputedStyle(el);if(cs.display==='none'||cs.visibility==='hidden')return;
 for(var a=el,op=1;a&&a!==box;a=a.parentNode)op*=+getComputedStyle(a).opacity;if(!op)return;
 var t=el.tagName.toLowerCase(),sw=parseFloat(cs.strokeWidth)||0,
  fill=cs.fill!=='none'&&+cs.fillOpacity>0,stroke=cs.stroke!=='none'&&+cs.strokeOpacity>0&&sw>0;
 if(!fill&&!stroke&&t!=='image'&&t!=='use')return;
 var b=el.getBBox(),p=stroke?sw/2:0,m=inv.multiply(el.getScreenCTM());
 [[b.x-p,b.y-p],[b.x+b.width+p,b.y-p],[b.x-p,b.y+b.height+p],[b.x+b.width+p,b.y+b.height+p]].forEach(function(q){
  var X=m.a*q[0]+m.c*q[1]+m.e,Y=m.b*q[0]+m.d*q[1]+m.f;x0=Math.min(x0,X);y0=Math.min(y0,Y);x1=Math.max(x1,X);y1=Math.max(y1,Y)})});
box.remove();
x0=Math.max(x0,vb[0]);y0=Math.max(y0,vb[1]);x1=Math.min(x1,vb[0]+vb[2]);y1=Math.min(y1,vb[1]+vb[3]);
var bw=x1-x0,bh=y1-y0;if(!(bw>0&&bh>0)||bw*bh>.94*vb[2]*vb[3])return;
var s=H/bh,W=parseFloat(w.dataset.w)||1e9;if(bw*s>W)s=W/bw;
w.style.width=bw*s+'px';w.style.height=bh*s+'px';
img.style.cssText='display:block;max-width:none;width:'+vb[2]*s+'px;height:'+vb[3]*s+'px;margin:'+(-(y0-vb[1])*s)+'px 0 0 '+(-(x0-vb[0])*s)+'px';
w.classList.add('trimmed')}
document.querySelectorAll('.trim').forEach(function(w){try{trim(w)}catch(e){}})})()</script>"""

CSS = """
:root{--line:#E7E5E0;--label:#7A766F;--ink:#171615;--soft:#4F4B47;--hatch:#E9E7E1;--fill:#F0EFEB}
@page{size:A4 landscape;margin:0}
*{box-sizing:border-box}
html,body{margin:0;background:#fff;color:var(--ink);font-family:var(--sans);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:297mm;height:210mm;padding:11mm 13mm;break-after:page;display:flex;flex-direction:column;gap:4mm;overflow:hidden}
@media screen{html,body{background:#E4E2DE}body{display:flex;flex-direction:column;align-items:center;gap:24px;padding:24px 0}.page{flex:none;background:#fff;zoom:var(--fit,1);box-shadow:0 1px 2px rgba(0,0,0,.06),0 8px 24px rgba(0,0,0,.08)}}
.head{display:flex;justify-content:space-between;align-items:baseline;font-size:12px;color:var(--label)}
.head b{font-weight:500;color:var(--ink);font-size:20px;letter-spacing:-.01em}
.head b span{color:#B2AEA7;font-weight:400;margin-right:12px;font-variant-numeric:tabular-nums}
.intro{font-size:13.5px;color:var(--soft);margin-top:-2mm;max-width:110ch}
.foot{display:flex;justify-content:space-between;font-size:10.5px;color:#B2AEA7}
.toc{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;align-content:start;margin-top:8mm}
.toc div{display:flex;gap:18px;align-items:baseline;border-top:1px solid var(--line);padding:12px 0;font-size:22px;letter-spacing:-.01em}
.toc span{font-size:13px;color:#B2AEA7;width:26px;font-variant-numeric:tabular-nums}
.toc em{font-style:normal;font-size:12.5px;color:var(--label);margin-left:auto}
.grid{flex:1;min-height:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));grid-auto-rows:minmax(0,1fr);gap:4mm}
.card{position:relative;border:1px solid var(--line);border-radius:14px;background:#fff;padding:20px 22px;overflow:hidden;display:flex;flex-direction:column;min-height:0}
.label{font-size:13px;color:var(--label);position:relative;z-index:2;display:flex;justify-content:space-between}
.label span:last-child{color:#B2AEA7}
.bottom{margin-top:auto}
/* cover */
.cover{justify-content:space-between;padding:16mm 18mm}
.cover h1{font-size:96px;font-weight:500;letter-spacing:-.02em;margin:0;line-height:1}
.cover p{font-size:20px;color:var(--soft);margin:12px 0 0}
.cover .meta{display:flex;gap:28px;font-size:13px;color:var(--label)}
.cover .trim{align-self:flex-start}
/* logo construction */
.logo{padding:0}
.logo .label{position:absolute;top:20px;left:22px}
.construct{position:absolute;inset:0;display:grid;grid-template-columns:1fr var(--cs) auto var(--cs) 1fr;grid-template-rows:1fr var(--cs) auto var(--cs) 1fr}
.construct>div{border-right:1px solid var(--line);border-bottom:1px solid var(--line)}
.construct>div:nth-child(5n){border-right:0}
.construct>div:nth-child(n+21){border-bottom:0}
.construct .h{background:repeating-linear-gradient(135deg,var(--hatch) 0 1px,transparent 1px 7px)}
.construct .m{display:flex;align-items:center;justify-content:center}
.trim{display:block;overflow:hidden;flex:none}.trim img{display:block;height:100%}
.variants{position:absolute;right:16px;bottom:16px;display:flex;gap:10px;z-index:2}
.variants .v{border:1px solid var(--line);border-radius:10px;padding:14px 18px;display:flex;flex-direction:column;align-items:center;gap:8px;font-size:10.5px;color:var(--label)}
/* fonts */
.fonts{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:28px}
.fonts>div{min-width:0;container-type:inline-size}
.glyphs{font-size:22px;line-height:1.3;color:var(--soft);margin-top:14px;overflow:hidden}
.weights{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:15px;margin-bottom:10px}
.fonts .spec{font-size:clamp(26px,12.5cqi,58px);line-height:1.1;margin-bottom:18px;white-space:nowrap}
.fonts .role{font-size:15px}
.fonts .note{font-size:14px;color:var(--label);margin-top:4px}
/* palette */
.swatches{display:flex;gap:12px;height:100%;max-height:240px;min-height:120px}
.sw{flex:var(--w);border-radius:10px;padding:16px 18px;display:flex;flex-direction:column;justify-content:space-between;font-size:15px}
.sw.light{border:1px solid var(--line)}
.sw .tok{font-size:11px;opacity:.7;margin-top:2px}
/* type scale */
.rows{display:flex;flex-direction:column;justify-content:space-evenly;flex:1;min-height:0}
.trow{display:grid;grid-template-columns:150px 1fr;align-items:baseline;gap:16px;border-top:1px solid var(--line);padding-top:6px}
.trow:first-child{border-top:0}
.trow .meta{font-size:11.5px;color:var(--label);line-height:1.4}
.trow .meta b{color:var(--ink);font-weight:500;display:block;font-size:12.5px}
.trow .sample{white-space:nowrap;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent)}
/* spacing, radius */
.scale{display:flex;align-items:flex-end;gap:14px;flex-wrap:wrap}
.scale .it{display:flex;flex-direction:column;align-items:flex-start;gap:8px;font-size:11.5px;color:var(--label)}
.scale .it b{color:var(--ink);font-weight:500}
.scale .bx{background:var(--fill);border:1px solid var(--line)}
.scale .rd{width:72px;height:72px;background:var(--fill);border:1.5px solid var(--soft)}
/* motion */
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{font-weight:400;color:var(--label);text-align:left;padding:6px 8px 6px 0;border-bottom:1px solid var(--line)}
td{padding:7px 8px 7px 0;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
.bar{height:6px;border-radius:3px;background:var(--ink);opacity:.8}
/* contrast */
.pairs{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px}
.pair{border-radius:10px;padding:14px 16px;border:1px solid var(--line)}
.pair .aa{font-size:34px;line-height:1.1}
.pair .r{font-size:12px;margin-top:8px}
/* text */
.text h2{font-size:28px;font-weight:500;letter-spacing:-.01em;margin:14px 0 10px}
.text p,.text li{font-size:15px;line-height:1.6;max-width:70ch;color:var(--soft);margin:0 0 10px}
.text ul{padding-left:18px;margin:0}
.dd{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:14px}
.dd h3{font-size:14px;font-weight:500;margin:0 0 8px;display:flex;gap:8px;align-items:center}
.dd h3:before{content:"";width:9px;height:9px;border-radius:50%;background:var(--c)}
.dd li{font-size:14px;line-height:1.55;color:var(--soft);margin-bottom:6px}
.img{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}
.img img{max-width:100%;max-height:100%;object-fit:contain}
.cap{font-size:12px;color:var(--label);margin-top:8px}

/* spacing context */
.ctx{display:flex;flex-direction:column;justify-content:space-evenly;flex:1;min-height:0}
.crow{display:grid;grid-template-columns:minmax(0,1.3fr) 110px 1fr;align-items:center;gap:14px;padding:5px 0;border-top:1px solid var(--line)}
.crow:first-child{border-top:0}
.crow .c{font-size:12.5px}
.crow .v{display:flex;flex-direction:column;align-items:flex-start}
.crow .v i{display:block;width:96px;height:9px;border-radius:3px;background:#D6D2CB}
.crow .v em{display:block;width:96px;background:repeating-linear-gradient(135deg,#E3C9C0 0 1px,#F6EDE9 1px 5px)}
.crow .tk{font-size:11.5px;color:var(--label);text-align:right}
.crow .tk b{color:var(--ink);font-weight:500;font-size:12.5px;margin-left:8px}
.ladder{display:flex;align-items:flex-end;justify-content:space-between;gap:8px;flex:1;min-height:0;padding:0 8px}
.ladder .x{font-size:10.5px;color:#C4493A;align-self:flex-end;margin-bottom:58px}
.ladder .lv{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:11px;color:var(--label);text-align:center}
.ladder .lv em{display:block;width:52px;background:repeating-linear-gradient(135deg,#E3C9C0 0 1px,#F6EDE9 1px 5px);border-left:2px solid #C9A497;border-right:2px solid #C9A497}
.ladder .lv b{color:var(--ink);font-weight:500;font-size:12.5px}
/* radius roles */
.shapes{display:flex;align-items:flex-end;gap:22px;flex-wrap:wrap;flex:1;min-height:0}
.shp{display:flex;flex-direction:column;gap:8px;font-size:11.5px;color:var(--label)}
.shp b{color:var(--ink);font-weight:500;font-size:12.5px}
.shp .f{background:var(--fill);border:1.5px solid var(--soft);display:flex;align-items:center;justify-content:center;font-size:12px;color:var(--soft);position:relative}
.shp .f.solid{background:var(--ink);border-color:var(--ink);color:#fff}
.shp .in{position:absolute;background:#fff;border:1.5px dashed var(--soft)}
/* space example (redlines on a real component) */
.stage{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;gap:40px}
.sx{position:relative;border:1px solid var(--line);background:#fff;font-family:var(--sans);color:var(--ink)}
.sx .t{text-box:trim-both cap alphabetic}
.sx .gap{position:relative;background:rgba(229,99,80,.16);border-top:1px dashed rgba(229,99,80,.7);border-bottom:1px dashed rgba(229,99,80,.7)}
.sx .gap .a,.sx .pad .a{position:absolute;top:50%;transform:translateY(-50%);white-space:nowrap;font-size:11px;color:#C4493A;display:flex;align-items:center;gap:6px}
.sx .gap .a:before{content:"";display:block;width:var(--lead);border-top:1px solid rgba(229,99,80,.7)}
.sx .pad{position:absolute;background:rgba(80,130,230,.08)}
.sx .ra{position:absolute;top:50%;transform:translateY(-50%);white-space:nowrap;font-size:11px;color:#C4493A;display:flex;align-items:center;gap:6px}
.sx .ra:before{content:"";display:block;width:22px;border-top:1px solid rgba(229,99,80,.7)}
.sx .pad .a{color:#3D6FD0}
.sx .pad .a:after{content:"";display:block;width:14px;border-top:1px solid rgba(80,130,230,.7)}
.sx .row{display:flex;align-items:center}
.sx .ig{align-self:stretch;background:rgba(229,99,80,.16);position:relative}
.sx .ig .a{position:absolute;top:calc(100% + 6px);left:50%;transform:translateX(-50%);font-size:10.5px;color:#C4493A;white-space:nowrap}
.sx .chip{border:1px solid var(--line);border-radius:999px;padding:5px 11px;font-size:12px;color:var(--soft)}
.sx .btn{height:34px;padding:0 14px;display:flex;align-items:center;font-size:13px;font-weight:500}
.sx .btn.p{background:var(--ink);color:#fff}
.sx .btn.s{color:var(--soft);border:1px solid var(--line)}
.sx .fld{border:1px solid var(--line);height:40px;display:flex;align-items:center;padding:0 12px;font-size:13px;color:#A8A39C}
.sx .img{background:var(--fill)}
/* references (moodboard) */
.refs{display:grid;grid-template-columns:repeat(var(--cols),minmax(0,1fr));gap:12px;flex:1;min-height:0;margin-top:12px;align-content:start}
.ref{display:flex;flex-direction:column;gap:7px;min-height:0}
.ref .im{border:1px solid var(--line);border-radius:10px;overflow:hidden;height:var(--h);background:#FAF9F7;position:relative}
.ref .im img{width:100%;height:100%;object-fit:cover;object-position:top;display:block}
.ref.avoid .im img{filter:grayscale(1);opacity:.55}
.ref .badge{position:absolute;top:8px;left:8px;font-size:10.5px;background:#B5483B;color:#fff;border-radius:999px;padding:2px 8px}
.ref .tags{display:flex;flex-wrap:wrap;gap:4px}
.ref .tags span{font-size:10px;border:1px solid var(--line);border-radius:999px;padding:1px 7px;color:var(--soft)}
.ref .nt{font-size:11.5px;color:var(--ink);line-height:1.4}
.ref .an{font-size:10.5px;color:var(--label);line-height:1.4;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:var(--lines);overflow:hidden}
.ref .pal{display:flex;height:8px;border-radius:4px;overflow:hidden;border:1px solid var(--line)}
/* icons */
.icons{display:grid;grid-template-columns:repeat(auto-fill,minmax(78px,1fr));gap:6px;align-content:start;margin-top:8px}
.ic{border:1px solid var(--line);border-radius:8px;height:72px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;padding:4px}
.ic img{display:block}
.ic .n{font-size:9.5px;color:var(--label);max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ic .g{font-family:var(--mono);font-size:10.5px;color:var(--soft);max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ic sup{font-size:8.5px;color:#B2AEA7}
.isizes{display:flex;align-items:center;gap:28px;margin-top:12px;padding:12px 16px;border-radius:10px;background:#FAF9F7;font-size:11px;color:var(--label)}
.isizes div{display:flex;align-items:center;gap:8px;color:var(--ink)}
.isizes small{color:var(--label);font-size:10.5px;margin-left:4px}
.igroup{font-size:12px;color:var(--soft);margin:14px 0 0;display:flex;gap:8px}
.igroup span{color:#B2AEA7}
.inames{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.inames span{font-family:var(--mono);font-size:11px;border:1px solid var(--line);border-radius:6px;padding:4px 8px;color:var(--soft)}
.inames sup{color:#B2AEA7;font-family:var(--sans)}
/* devices */
.devs{flex:1;min-height:0;display:flex;align-items:flex-end;justify-content:space-around;gap:20px;margin-top:12px}
.dev{display:flex;flex-direction:column;gap:10px;align-items:flex-start}
.frame{position:relative;border:1.5px solid var(--soft);border-radius:12px;background:#fff;overflow:hidden}
.frame .m{position:absolute;top:0;bottom:0;background:rgba(80,130,230,.14)}
.frame .cols{position:absolute;top:14%;bottom:8%;display:flex}
.frame .cols i{display:block;background:rgba(229,99,80,.14);height:100%}
.dev .t{font-size:13px;font-weight:500}
.dev .s{font-size:11.5px;color:var(--label);line-height:1.5}
.curve{display:block}
"""


def e(s):
    return html.escape(str(s))


def lum(hx):
    hx = hx.lstrip("#")
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    rgb = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def uses_tag(item):
    n = item.get("uses")
    return f"<sup> ×{n}</sup>" if n else ""


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class Doc:
    def __init__(self, data, base):
        self.d, self.base = data, base
        self.lang = data.get("lang", "en")
        self.warned = set()

    def t(self, en, es):
        """Built-in label. `labels` in content.json ({"English text": "translation"}) wins, for any language."""
        own = self.d.get("labels", {}).get(en)
        if own:
            return own
        return es if self.lang.startswith("es") else en

    def src(self, path):
        """Embed the asset byte-for-byte. Never alters it; only warns."""
        p = os.path.join(self.base, path)
        mime = mimetypes.guess_type(p)[0] or "image/png"
        with open(p, "rb") as f:
            raw = f.read()
        if p.lower().endswith(".svg") and p not in self.warned:
            self.warned.add(p)
            text = raw.decode("utf-8", "ignore")
            if re.search(r"<text[\s>]", text):
                print(f"warning: {path} has live <text>: it renders with installed fonts and may not match the real logo. Ask for an outlined SVG.", file=sys.stderr)
            if re.search(r"""(?:xlink:)?href=["'](?!#|data:)""", text):
                print(f"warning: {path} references external files: they may not render. Ask for a self-contained SVG.", file=sys.stderr)
        return f"data:{mime};base64,{base64.b64encode(raw).decode()}"

    def mark(self, path, h, maxw=None):
        """Logo at height h, display-cropped to its painted area by TRIM_JS. Bytes untouched."""
        mw = f' data-w="{maxw}"' if maxw else ""
        return f'<span class="trim" data-h="{h}"{mw} style="height:{h}px"><img src="{self.src(path)}" alt=""></span>'

    def label(self, c, right=""):
        return f'<div class="label"><span>{e(c.get("label", ""))}</span><span>{e(right)}</span></div>'

    # cards ---------------------------------------------------------------
    def logo(self, c):
        cs, h = c.get("clearspace", 56), c.get("height", 110)
        cells = []
        for r in range(5):
            for col in range(5):
                if (r, col) == (2, 2):
                    cells.append(f'<div class="m">{self.mark(c["src"], h, c.get("max_width", 520))}</div>')
                elif (r, col) in ((1, 2), (3, 2), (2, 1), (2, 3)):
                    cells.append('<div class="h"></div>')
                else:
                    cells.append("<div></div>")
        var = "".join(f'<div class="v" style="background:{e(v.get("bg", "#fff"))}">{self.mark(v["src"], v.get("height", 34), 140)}'
                      f'<span style="color:{"#fff" if v.get("bg") and lum(v["bg"]) < .4 else "var(--label)"}">{e(v.get("label", ""))}</span></div>'
                      for v in c.get("variants", []))
        var = f'<div class="variants">{var}</div>' if var else ""
        return (f'<div class="construct" style="--cs:{cs}px">{"".join(cells)}</div>'
                + self.label(c) + var, "logo")

    def fonts(self, c):
        items = c.get("items", [])
        out = "".join(
            f'<div><div class="spec" style="font-family:\'{e(i["family"])}\',var(--{"mono" if i.get("mono") else "sans"})">'
            f'{e(i.get("specimen", i["family"]))}</div>{self.weights(i)}<div class="role">{e(i.get("role", ""))}</div>'
            f'<div class="note">{e(i.get("note", ""))}</div></div>' for i in items)
        glyphs = ""
        if len(items) == 1 and c.get("glyphs", True):
            fam = items[0]["family"]
            g = c.get("glyphs") if isinstance(c.get("glyphs"), str) else self.t(
                "Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz 0123456789 &?!@",
                "Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Ññ Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz 0123456789 ¿?¡!@")
            glyphs = f'<div class="glyphs" style="font-family:\'{e(fam)}\',var(--sans)">{e(g)}</div>'
        return self.label(c) + glyphs + f'<div class="fonts bottom" style="--n:{len(items)}">{out}</div>', ""

    def weights(self, i):
        names = {300: "Light", 400: "Regular", 500: "Medium", 600: "Semibold", 700: "Bold"}
        ws = i.get("weights") or []
        fam = f"font-family:'{e(i['family'])}',var(--sans)"
        return ('<div class="weights">' + "".join(f'<span style="{fam};font-weight:{w}">{names.get(w, w)} {w}</span>' for w in ws) + "</div>") if ws else ""

    def palette(self, c):
        sws = []
        for col in c.get("colors", []):
            light = lum(col["hex"]) > 0.6
            fg = "rgba(23,22,21,.72)" if lum(col["hex"]) > 0.25 else "rgba(255,255,255,.82)"
            tok = f'<div class="tok">{e(col["token"])}</div>' if col.get("token") else ""
            sws.append(f'<div class="sw{" light" if light else ""}" style="--w:{col.get("weight", 1)};background:{e(col["hex"])};color:{fg}">'
                       f'<div>{e(col["name"])}{tok}</div><div>{e(col["hex"].upper())}</div></div>')
        return self.label(c, c.get("brand", self.d.get("title", ""))) + f'<div class="swatches bottom">{"".join(sws)}</div>', ""

    def type_scale(self, c):
        rows = []
        for r in c.get("rows", []):
            size = min(r["size"], c.get("max", 68))
            fam = f"'{r['family']}'," if r.get("family") else ""
            rows.append(f'<div class="trow"><div class="meta"><b>{e(r["role"])}</b>{e(r["size"])}/{e(r.get("lh", ""))} · {e(r.get("weight", 400))}'
                        f'{"<br>" + e(r["token"]) if r.get("token") else ""}</div>'
                        f'<div class="sample" style="font-family:{fam}var(--sans);font-size:{size}px;line-height:1.15;font-weight:{r.get("weight", 400)}">'
                        f'{e(r.get("sample") or self.d.get("sample") or "Aa Bb Cc 123")}</div></div>')
        return self.label(c) + f'<div class="rows">{"".join(rows)}</div>', ""

    def spacing(self, c):
        its = "".join(f'<div class="it"><div class="bx" style="width:{min(v["px"], 89)}px;height:{min(v["px"], 89)}px"></div>'
                      f'<b>{e(v["px"])}</b>{e(v.get("name", ""))}</div>' for v in c.get("values", []))
        return self.label(c) + f'<div class="scale bottom">{its}</div>', ""

    def radius(self, c):
        """Radius per role, drawn on the kind of element it belongs to."""
        dims = {"small": (64, 24, "Tag", False), "chip": (64, 24, "Tag", False), "badge": (28, 20, "3", True),
                "control": (120, 40, "Button", True), "button": (120, 40, "Button", True),
                "input": (160, 40, "Input", False), "inner": (90, 60, "", False),
                "container": (170, 110, "Card", False), "card": (170, 110, "Card", False),
                "overlay": (200, 130, "Dialog", False), "dialog": (200, 130, "Dialog", False),
                "pill": (48, 48, "", False), "avatar": (48, 48, "", False)}
        out = []
        for v in c.get("values", []):
            shape = v.get("shape", v.get("role", "container"))
            w, h, txt, solid = dims.get(shape, (90, 60, "", False))
            r = min(v["px"], h / 2)
            inner = ""
            if v.get("nested"):  # concentric demo: {padding}
                pad = v["nested"].get("padding", 8)
                ir = max(v["px"] - pad, 2)
                inner = (f'<div class="in" style="inset:{pad}px;border-radius:{ir}px"></div>')
                txt = ""
                note = f' · inner {ir} = {v["px"]} − {pad}'
            else:
                note = ""
            px = "full" if v["px"] >= 999 else v["px"]
            out.append(f'<div class="shp"><div class="f{" solid" if solid else ""}" style="width:{w}px;height:{h}px;border-radius:{r}px">{e(txt)}{inner}</div>'
                       f'<div><b>{e(v.get("role", ""))}</b> {e(px)}{e(note)}<br>{e(v.get("token", ""))}</div>'
                       f'<div>{e(v.get("use", ""))}</div></div>')
        return self.label(c, c.get("family", "")) + f'<div class="shapes">{"".join(out)}</div>', ""

    def space_example(self, c):
        """A real component with its spacing annotated (redlines)."""
        k = c.get("scale", 1.7)
        z = lambda v: v * k
        pad, rad, w = c.get("padding", 16), c.get("radius", 13), c.get("width", 300)
        ctl = c.get("control_radius", 8)
        lead = 22
        parts = []
        for b in c.get("blocks", []):
            if "gap" in b and "kind" not in b:
                parts.append(f'<div class="gap" style="height:{z(b["gap"])}px"><div class="a" style="left:calc(100% + {z(pad)}px);--lead:{lead}px">'
                             f'{e(b.get("token", ""))} · {e(b["gap"])}<span style="color:var(--label)">{(" " + e(b["what"])) if b.get("what") else ""}</span></div></div>')
                continue
            kind, txt = b.get("kind", "text"), b.get("text", "")
            if kind == "eyebrow":
                parts.append(f'<div class="t" style="font-size:{z(11)}px;letter-spacing:.06em;text-transform:uppercase;color:var(--label)">{e(txt)}</div>')
            elif kind == "title":
                parts.append(f'<div class="t" style="font-size:{z(b.get("size", 17))}px;font-weight:{b.get("weight", 500)}">{e(txt)}</div>')
            elif kind == "text":
                parts.append(f'<div class="t" style="font-size:{z(b.get("size", 13))}px;color:var(--label);line-height:1.5">{e(txt)}</div>')
            elif kind in ("chips", "buttons"):
                g = b.get("gap", 8)
                cells = []
                for i, it in enumerate(b.get("items", [])):
                    if i:
                        cells.append(f'<div class="ig" style="width:{z(g)}px"></div>')
                    if kind == "chips":
                        cells.append(f'<div class="chip" style="font-size:{z(12)}px">{e(it)}</div>')
                    else:
                        primary = i == len(b["items"]) - 1
                        cells.append(f'<div class="btn {"p" if primary else "s"}" style="height:{z(34)}px;font-size:{z(13)}px;border-radius:{z(ctl)}px">{e(it)}</div>')
                just = "flex-end" if kind == "buttons" else "flex-start"
                what = b.get("what", self.t("item ↔ item", "elemento ↔ elemento"))
                ann = (f'<div class="ra" style="left:calc(100% + {z(pad)}px)">↔ {e(b.get("gap_token", ""))} · {g}'
                       f'<span style="color:var(--label)">{e(what)}</span></div>') if len(b.get("items", [])) > 1 else ""
                parts.append(f'<div class="row" style="justify-content:{just};position:relative">{"".join(cells)}{ann}</div>')
            elif kind == "input":
                parts.append(f'<div class="fld" style="height:{z(40)}px;border-radius:{z(ctl)}px;font-size:{z(13)}px">{e(txt)}</div>')
            elif kind == "image":
                parts.append(f'<div class="img" style="height:{z(b.get("height", 120))}px;border-radius:{z(max(rad - pad, 3))}px"></div>')
            elif kind == "divider":
                parts.append('<div style="border-top:1px solid var(--line)"></div>')
        p = z(pad)
        pt = e(c.get("padding_token", ""))
        pads = (f'<div class="pad" style="top:0;left:0;right:0;height:{p}px"></div>'
                f'<div class="pad" style="bottom:0;left:0;right:0;height:{p}px"></div>'
                f'<div class="pad" style="top:{p}px;bottom:{p}px;left:0;width:{p}px"><div class="a" style="right:calc(100% + 8px)">{pt} · {pad} padding</div></div>'
                f'<div class="pad" style="top:{p}px;bottom:{p}px;right:0;width:{p}px"></div>')
        card = (f'<div class="sx" style="width:{z(w)}px;padding:{p}px;border-radius:{z(rad)}px;margin-left:120px;margin-right:170px">'
                f'{pads}<div style="position:relative">{"".join(parts)}</div></div>')
        return self.label(c, c.get("note", "")) + f'<div class="stage">{card}</div>', ""

    def icons(self, c):
        """Icon inventory grouped by library; glyph/system icons by name; sizes paired with text."""
        items = c.get("items")
        if items is None and c.get("source"):
            with open(os.path.join(self.base, c["source"]), encoding="utf-8") as f:
                items = json.load(f)["items"]
        items = items or []
        if c.get("library"):
            items = [i for i in items if c["library"] in i.get("library", "")]
        items = items[c.get("offset", 0):c.get("offset", 0) + c.get("limit", 80)]
        size = c.get("size", 24)
        groups = {}
        for i in items:
            groups.setdefault(i.get("library", ""), []).append(i)
        body = ""
        for lib, its in sorted(groups.items(), key=lambda g: -sum(1 for i in g[1] if i.get("src"))):
            drawn = [i for i in its if i.get("src")]
            named = [i for i in its if not i.get("src")]
            body += f'<div class="igroup">{e(lib)}<span>{len(its)}</span></div>'
            if drawn:
                body += '<div class="icons">' + "".join(
                    f'<div class="ic"><img src="{self.src(i["src"])}" width="{size}" height="{size}" alt="">'
                    f'<div class="n">{e(i["name"])}{uses_tag(i)}</div></div>'
                    for i in drawn) + "</div>"
            if named:
                body += '<div class="inames">' + "".join(
                    f'<span>{e(i["name"])}{uses_tag(i)}</span>' for i in named) + "</div>"
        sizes = ""
        lib_icons = [i for i in items if i.get("src") and i.get("library") != "local SVG"] or [i for i in items if i.get("src")]
        if c.get("sizes") and lib_icons:
            src = self.src(lib_icons[0]["src"])
            cells = []
            for z in c["sizes"]:
                px, txt = (z["px"], z.get("text", "")) if isinstance(z, dict) else (z, "")
                fs = z.get("font", 0) if isinstance(z, dict) else 0
                label = f'<span style="font-size:{fs}px">{e(txt)}</span>' if txt else ""
                cells.append(f'<div><img src="{src}" width="{px}" height="{px}" alt="">{label}<small>{px}</small></div>')
            sizes = '<div class="isizes">' + "".join(cells) + "</div>"
        note = f'<div class="cap" style="margin-top:auto">{e(c["note"])}</div>' if c.get("note") else ""
        return self.label(c, c.get("family", "")) + sizes + body + note, ""

    def layout_devices(self, c):
        """Mini device frames with margins (blue) and columns + gutters (pink), to scale."""
        hh = c.get("height", 140)
        frames = {"mobile": (round(hh * 0.5), hh, 390), "tablet": (round(hh * 0.78), hh, 834), "desktop": (round(hh * 1.6), hh, 1440)}
        out = []
        for d in c.get("devices", []):
            fw, fh, real = frames.get(d.get("kind", "mobile"), frames["mobile"])
            real = d.get("width", real)
            k = fw / real
            m = max(d.get("margin", 16) * k, 3)
            g = max(d.get("gutter", 16) * k, 2)
            cols = d.get("cols", 4)
            colw = (fw - 2 * m - (cols - 1) * g) / cols
            colhtml = "".join(f'<i style="width:{colw:.1f}px;margin-left:{0 if j == 0 else g:.1f}px"></i>' for j in range(cols))
            out.append(f'<div class="dev"><div class="frame" style="width:{fw}px;height:{fh}px">'
                       f'<div class="m" style="left:0;width:{m:.1f}px"></div><div class="m" style="right:0;width:{m:.1f}px"></div>'
                       f'<div class="cols" style="left:{m:.1f}px">{colhtml}</div></div>'
                       f'<div><div class="t">{e(d.get("name", ""))}</div><div class="s">{self.t("margin", "margen")} {e(d.get("margin", ""))} · '
                       f'gutter {e(d.get("gutter", ""))} · {cols} col<br>{self.t("section", "sección")} {e(d.get("section", ""))}</div></div></div>')
        return self.label(c, c.get("note", "")) + f'<div class="devs">{"".join(out)}</div>', ""

    def references(self, c):
        """Moodboard: each reference with what the user likes, analysis and palette."""
        refs = c.get("items")
        rbase = self.base
        if refs is None and c.get("source"):
            path = os.path.join(self.base, c["source"])
            rbase = os.path.dirname(path)
            with open(path, encoding="utf-8") as f:
                refs = json.load(f)["references"]
        refs = refs or []
        if c.get("aspect"):
            refs = [r for r in refs if c["aspect"] in r.get("aspects", [])]
        refs = refs[c.get("offset", 0):c.get("offset", 0) + c.get("limit", 8)]
        cols = c.get("cols", 4)
        out = []
        for r in refs:
            img = ""
            if r.get("file"):
                rel = os.path.relpath(os.path.join(rbase, r["file"]), self.base)
                img = f'<img src="{self.src(rel)}" alt="">'
            badge = f'<span class="badge">{self.t("avoid", "evitar")}</span>' if r.get("avoid") else ""
            tags = "".join(f"<span>{e(a)}</span>" for a in r.get("aspects", []))
            pal = "".join(f'<i style="flex:{p["share"]};background:{e(p["hex"])}"></i>' for p in r.get("palette", []) if p.get("share", 0) >= 0.5)
            out.append(f'<div class="ref{" avoid" if r.get("avoid") else ""}"><div class="im">{img}{badge}</div>'
                       f'<div class="tags"><span>#{r.get("id", ""):02}</span>{tags}</div>'
                       f'<div class="nt">{e(r.get("note", ""))}</div>'
                       f'{f"<div class=pal>{pal}</div>" if pal else ""}'
                       f'<div class="an">{e(r.get("analysis", ""))}</div></div>')
        one_row = len(refs) <= cols
        h = c.get("height", 230 if one_row else 150)
        lines = c.get("lines", 12 if one_row else 3)
        return self.label(c, c.get("note", "")) + f'<div class="refs" style="--cols:{cols};--h:{h}px;--lines:{lines}">{"".join(out)}</div>', ""

    def space_context(self, c):
        """Each relationship with its real gap drawn between two blocks."""
        rows = []
        for r in c.get("rows", []):
            g = min(r["px"], 55)
            rows.append(f'<div class="crow"><div class="c">{e(r["context"])}</div>'
                        f'<div class="v"><i></i><em style="height:{g}px"></em><i></i></div>'
                        f'<div class="tk">{e(r.get("token", ""))}<b>{e(r["px"])}</b></div></div>')
        return self.label(c, c.get("note", "")) + f'<div class="ctx">{"".join(rows)}</div>', ""

    def space_ladder(self, c):
        """Proximity ladder: each level outward is the next step."""
        levels = c.get("levels", [])
        parts = []
        for i, l in enumerate(levels):
            if i:
                parts.append(f'<div class="x">×{l["px"] / levels[i - 1]["px"]:.1f}</div>')
            parts.append(f'<div class="lv"><em style="height:{min(l["px"] * 1.6, 170):.0f}px"></em><b>{e(l["px"])}</b>{e(l["name"])}<br>{e(l.get("example", ""))}</div>')
        lv = "".join(parts)
        return self.label(c, c.get("note", "")) + f'<div class="ladder">{lv}</div>', ""

    CURVES = {"ease-out": [0.23, 1, 0.32, 1], "ease-enter": [0.23, 1, 0.32, 1], "ease-in": [0.55, 0, 1, 0.45],
              "ease-exit": [0.55, 0, 1, 0.45], "ease-in-out": [0.77, 0, 0.175, 1], "ease-move": [0.77, 0, 0.175, 1],
              "linear": [0, 0, 1, 1], "emphasized": [0.2, 0, 0, 1]}

    def curve(self, easing, pts=None):
        if pts is None:
            m = re.search(r"cubic-bezier\(([^)]*)\)", str(easing))
            pts = [float(x) for x in m.group(1).split(",")] if m else self.CURVES.get(str(easing).strip())
        if not pts:
            return ""
        w, h = 46, 26
        x1, y1, x2, y2 = pts
        return (f'<svg class="curve" width="{w}" height="{h + 8}" viewBox="0 -4 {w} {h + 8}"><path d="M0 {h} L{w} 0" stroke="#E7E5E0" fill="none"/>'
                f'<path d="M0 {h} C{x1 * w:.1f} {h - y1 * h:.1f} {x2 * w:.1f} {h - y2 * h:.1f} {w} 0" stroke="#171615" stroke-width="1.6" fill="none"/></svg>')

    def motion(self, c):
        mx = max([r.get("duration", 0) for r in c.get("rows", [])] + [1])
        head = f'<tr><th>{self.t("Recipe", "Receta")}</th><th>{self.t("Motion", "Movimiento")}</th><th>ms</th><th style="width:22%"></th><th>{self.t("Easing", "Curva")}</th></tr>'
        body = "".join(f'<tr><td>{e(r["recipe"])}</td><td>{e(r.get("motion", ""))}</td><td>{e(r.get("duration", ""))}</td>'
                       f'<td><div class="bar" style="width:{100 * r.get("duration", 0) / mx:.0f}%"></div></td><td style="display:flex;gap:10px;align-items:center">{self.curve(r.get("easing", ""), r.get("curve"))}{e(r.get("easing", ""))}</td></tr>'
                       for r in c.get("rows", []))
        return self.label(c, c.get("preset", "")) + f'<table style="margin-top:14px">{head}{body}</table>', ""

    def table(self, c):
        head = "".join(f"<th>{e(h)}</th>" for h in c.get("columns", []))
        body = "".join("<tr>" + "".join(f"<td>{e(x)}</td>" for x in r) + "</tr>" for r in c.get("rows", []))
        return self.label(c) + f'<table style="margin-top:14px"><tr>{head}</tr>{body}</table>', ""

    def contrast(self, c):
        out = []
        for p in c.get("pairs", []):
            r = contrast(p["fg"], p["bg"])
            lvl = "AAA" if r >= 7 else "AA" if r >= 4.5 else self.t("AA large", "AA grande") if r >= 3 else self.t("fails", "no pasa")
            out.append(f'<div class="pair" style="background:{e(p["bg"])};color:{e(p["fg"])}"><div class="aa">Aa</div>'
                       f'<div class="r">{e(p.get("name", ""))}<br>{r:.2f}:1 · {lvl}</div></div>')
        return self.label(c) + f'<div class="pairs bottom">{"".join(out)}</div>', ""

    def text(self, c):
        h = f'<h2>{e(c["title"])}</h2>' if c.get("title") else ""
        ps = "".join(f"<p>{e(p)}</p>" for p in c.get("body", []))
        ul = ("<ul>" + "".join(f"<li>{e(b)}</li>" for b in c["bullets"]) + "</ul>") if c.get("bullets") else ""
        dd = ""
        if c.get("do") or c.get("dont"):
            dd = (f'<div class="dd"><div style="--c:#3B7A57"><h3>{self.t("Do", "Sí")}</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in c.get("do", []))
                  + f'</ul></div><div style="--c:#B5483B"><h3>{self.t("Avoid", "No")}</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in c.get("dont", []))
                  + "</ul></div></div>")
        return self.label(c) + f'<div class="text">{h}{ps}{ul}{dd}</div>', ""

    def image(self, c):
        cap = f'<div class="cap">{e(c["caption"])}</div>' if c.get("caption") else ""
        return self.label(c) + f'<div class="img"><img src="{self.src(c["src"])}" alt=""></div>{cap}', ""

    # pages ---------------------------------------------------------------
    def cover(self):
        d = self.d
        logo = self.mark(d["logo"], d.get("logo_height", 55), 360) if d.get("logo") else "<span></span>"
        meta = "".join(f"<span>{e(x)}</span>" for x in (d.get("version", ""), d.get("date", ""), d.get("owner", "")) if x)
        return (f'<section class="page cover">{logo}<div><h1>{e(d.get("title", ""))}</h1>'
                f'<p>{e(d.get("subtitle", self.t("Design system", "Sistema de diseño")))}</p></div>'
                f'<div class="meta">{meta}</div></section>')

    def page(self, p, num=0, total=0):
        cards = []
        for c in p.get("cards", []):
            fn = getattr(self, c["type"].replace("-", "_"), None)
            if not fn:
                sys.exit(f"unknown card type: {c['type']}")
            inner, extra = fn(c)
            span = SPAN.get(c.get("span", "full"), 6)
            rows = c.get("rows_span", 1) if isinstance(c.get("rows_span", 1), int) else 1
            cards.append(f'<div class="card {extra}" style="grid-column:span {span};grid-row:span {rows}">{inner}</div>')
        head = (f'<div class="head"><b><span>{num:02d}</span>{e(p.get("title", ""))}</b>'
                f'<span>{e(" · ".join(x for x in (self.d.get("title", ""), self.d.get("version", "")) if x))}</span></div>')
        intro = f'<div class="intro">{e(p["intro"])}</div>' if p.get("intro") else ""
        foot = f'<div class="foot"><span>{e(self.d.get("subtitle", ""))}</span><span>{num + 1} / {total}</span></div>'
        flow = all(c["type"] == "text" for c in p.get("cards", []))
        gs = ' style="grid-auto-rows:auto;align-content:start"' if flow else ""
        return f'<section class="page">{head}{intro}<div class="grid"{gs}>{"".join(cards)}</div>{foot}</section>'

    def render(self):
        f = self.d.get("fonts", {})
        imp = f.get("import", "")
        imp_tag = f'<link rel="stylesheet" href="{e(imp)}">' if imp.startswith("http") else (f"<style>{imp}</style>" if imp else "")
        root = (f":root{{--sans:'{f.get('sans') or 'Inter'}',ui-sans-serif,system-ui,-apple-system,sans-serif;"
                f"--mono:'{f.get('mono') or 'ui-monospace'}',ui-monospace,SFMono-Regular,monospace}}")
        ps = self.d.get("pages", [])
        total = len(ps) + 2
        toc = "".join(f'<div><span>{i:02d}</span>{e(p.get("title", ""))}<em>{i + 2}</em></div>' for i, p in enumerate(ps, 1))
        toc_page = (f'<section class="page"><div class="head"><b>{self.t("Contents", "Índice")}</b><span>{e(self.d.get("title", ""))}</span></div>'
                    f'<div class="toc">{toc}</div><div class="foot" style="margin-top:auto"><span></span><span>2 / {total}</span></div></section>')
        pages = [self.cover(), toc_page] + [self.page(p, i, total) for i, p in enumerate(ps, 1)]
        return (f'<!DOCTYPE html><html lang="{e(self.lang)}"><head><meta charset="utf-8"><title>{e(self.d.get("title", ""))}</title>'
                f"{imp_tag}<style>{root}{CSS}</style></head><body>{''.join(pages)}{TRIM_JS}{FIT_JS}</body></html>")


def find_chrome():
    for c in CHROME:
        if os.path.isabs(c) and os.path.exists(c):
            return c
        if not os.path.isabs(c) and shutil.which(c):
            return shutil.which(c)
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("content")
    ap.add_argument("--out", required=True, help="PDF path; HTML is written next to it")
    ap.add_argument("--html-only", action="store_true")
    a = ap.parse_args()
    with open(a.content, encoding="utf-8") as f:
        data = json.load(f)
    doc = Doc(data, os.path.dirname(os.path.abspath(a.content)))
    html_path = os.path.splitext(a.out)[0] + ".html"
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc.render())
    print(f"wrote {html_path}")
    if a.html_only:
        return
    chrome = find_chrome()
    if not chrome:
        sys.exit("No Chrome/Chromium found: open the HTML and print to PDF (A4 landscape, no margins, background graphics on).")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={os.path.abspath(a.out)}", "file://" + os.path.abspath(html_path)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
