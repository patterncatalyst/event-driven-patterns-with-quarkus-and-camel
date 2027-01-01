#!/usr/bin/env python3
"""Tiny diagram compiler for a chaptered documentation site.

Each diagram is a spec of bands (background lanes), nodes (rounded boxes with a
bold title line + smaller grey detail lines), edges (arrows with optional
labels), and free notes. emit() writes a clean themed SVG (what the site embeds)
and a valid Excalidraw source (editable companion) into diagrams/.

Vendored from lgtm-diagram-generator. The C4 section and emit() match
upstream; the shared part above the C4 section deliberately keeps the older
layer order (EIP icons after edges in the SVG, notes before icons in the
Excalidraw file), which upstream later changed. Keeping it is what makes
every existing spec rebuild byte-identical; re-vendoring the shared part from
upstream reorders the layers of every EIP figure.
"""
import html
import itertools
import json
import random
import xml.dom.minidom
from pathlib import Path

OUT: str | Path = "."  # output dir; callers set: generate_diagram.OUT = "diagrams"

# ---- palette --------------------------------------------------------------
STYLES = {
    "box":    ("#ffffff", "#111111"),
    "sub":    ("#ffffff", "#999999"),
    "accent": ("#fff8ef", "#e8870c"),
    "kernel": ("#f4f4f4", "#888888"),
    "user":   ("#eef4fb", "#2f6db5"),
    "ghost":  ("#ffffff", "#999999"),  # dashed
    "ink":    ("#f1f5f9", "#64748b"),  # light slate fill, slate border, dark text
}
INK = "#111111"
GREY = "#555555"
AMBER = "#b8650a"

# Seeded per figure in emit(), so a spec regenerates byte-identical files.
_RNG = random.Random()
def _seed(): return _RNG.randint(1, 2_000_000_000)
def esc(s): return html.escape(str(s), quote=True)

# ---- EIP stencil (Hohpe & Woolf integration icons) ------------------------
# A small, house-themed approximation of the Enterprise Integration Patterns
# visual vocabulary: a message, a channel (pipe), an endpoint, and the pattern
# glyphs a Camel/event book leans on (router, translator, filter, splitter,
# aggregator, enricher). Each icon draws a pictogram in the cell (x, y, w, h)
# with an optional grey label centred underneath, in the same palette as the
# rest of the generator. Kinds are the EIP pattern names.
EIP_KINDS = ("message", "channel", "pipe", "endpoint", "router", "translator",
             "filter", "splitter", "aggregator", "enricher")


def _eip_icon(kind, x, y, w, h, label=None):
    LINE, ACC, WASH = "#555555", "#e8870c", "#fff8ef"
    o = []
    lab_h = 18 if label else 0
    gw, gh = w, h - lab_h
    cx, cy = x + gw / 2, y + gh / 2

    def box(bx, by, bw, bh, fill="#ffffff", stroke=LINE, sw=2, rx=4):
        o.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
                 f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def pipe(px, py, pw, ph, fill=WASH):
        r = ph / 2
        o.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
                 f'rx="{r:.1f}" fill="{fill}" stroke="{LINE}" stroke-width="2"/>')
        o.append(f'<ellipse cx="{px+pw-r:.1f}" cy="{py+r:.1f}" rx="{r*0.42:.1f}" ry="{r*0.78:.1f}" '
                 f'fill="none" stroke="{LINE}" stroke-width="1.3" opacity="0.6"/>')

    def arrow(x1, y1, x2, y2, col=LINE):
        o.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" fill="none" '
                 f'stroke="{col}" stroke-width="1.8" marker-end="url(#a)"/>')

    def dot(dx, dy, r, fill=ACC):
        o.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{LINE}" stroke-width="1.3"/>')

    if kind == "message":
        mw, mh = min(gw * 0.62, 48), min(gh * 0.66, 40)
        mx, my = cx - mw / 2, cy - mh / 2
        box(mx, my, mw, mh, fill="#ffffff", rx=3)
        o.append(f'<path d="M{mx:.1f},{my+9:.1f} h{mw:.1f}" stroke="{LINE}" stroke-width="1"/>')
        o.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="{mw:.1f}" height="9" rx="3" fill="{ACC}"/>')
        for i in range(2):
            o.append(f'<path d="M{mx+6:.1f},{my+20+i*8:.1f} h{mw-12:.1f}" stroke="{LINE}" '
                     f'stroke-width="1.4" opacity="0.6"/>')
    elif kind in ("channel", "pipe"):
        ph = min(gh * 0.5, 30)
        pipe(cx - gw * 0.4, cy - ph / 2, gw * 0.8, ph)
    elif kind == "endpoint":
        ph = min(gh * 0.5, 30)
        pipe(cx - gw * 0.42, cy - ph / 2, gw * 0.7, ph)
        dot(cx + gw * 0.30, cy, ph * 0.46)
    elif kind == "router":
        ph = min(gh * 0.42, 26)
        pipe(cx - gw * 0.42, cy - ph / 2, gw * 0.5, ph)
        hub = cx + gw * 0.06
        arrow(hub, cy, cx + gw * 0.40, cy - gh * 0.30)
        arrow(hub, cy, cx + gw * 0.40, cy + gh * 0.30)
    elif kind == "translator":
        bw, bh = min(gw * 0.74, 70), min(gh * 0.6, 40)
        bx, by = cx - bw / 2, cy - bh / 2
        box(bx, by, bw, bh, fill=WASH)
        dot(bx + bh * 0.5, cy, bh * 0.28, fill=LINE)
        arrow(bx + bh * 0.9, cy, bx + bw - bh * 0.9, cy)
        tx = bx + bw - bh * 0.5
        o.append(f'<path d="M{tx:.1f},{cy-bh*0.28:.1f} L{tx+bh*0.26:.1f},{cy+bh*0.24:.1f} '
                 f'L{tx-bh*0.26:.1f},{cy+bh*0.24:.1f} Z" fill="{ACC}" stroke="{LINE}" stroke-width="1.2"/>')
    elif kind == "filter":
        ph = min(gh * 0.46, 28)
        pipe(cx - gw * 0.4, cy - ph / 2, gw * 0.8, ph)
        fw = ph * 1.2
        o.append(f'<path d="M{cx-fw/2:.1f},{cy-ph*0.6:.1f} L{cx+fw/2:.1f},{cy-ph*0.6:.1f} '
                 f'L{cx+fw*0.18:.1f},{cy+ph*0.1:.1f} L{cx+fw*0.18:.1f},{cy+ph*0.6:.1f} '
                 f'L{cx-fw*0.18:.1f},{cy+ph*0.6:.1f} L{cx-fw*0.18:.1f},{cy+ph*0.1:.1f} Z" '
                 f'fill="{ACC}" stroke="{LINE}" stroke-width="1.3"/>')
    elif kind in ("splitter", "aggregator"):
        s = min(gh * 0.2, 13)
        many_x = x + gw * (0.12 if kind == "splitter" else 0.0)
        one_x = x + gw * (0.74 if kind == "splitter" else 0.80)
        if kind == "aggregator":
            many_x, one_x = x + gw * 0.08, x + gw * 0.70
        ys = [cy - gh * 0.26, cy, cy + gh * 0.26]
        if kind == "splitter":
            box(many_x, cy - s / 2, s, s, fill=WASH)
            for yy in ys:
                box(one_x, yy - s / 2, s, s)
                arrow(many_x + s, cy, one_x, yy)
        else:
            for yy in ys:
                box(many_x, yy - s / 2, s, s)
                arrow(many_x + s, yy, one_x, cy)
            box(one_x, cy - s / 2, s, s, fill=WASH)
    elif kind == "enricher":
        ph = min(gh * 0.46, 28)
        pipe(cx - gw * 0.4, cy - ph / 2, gw * 0.8, ph)
        r = ph * 0.52
        dot(cx, cy, r, fill="#ffffff")
        o.append(f'<path d="M{cx-r*0.55:.1f},{cy:.1f} h{r*1.1:.1f} M{cx:.1f},{cy-r*0.55:.1f} '
                 f'v{r*1.1:.1f}" stroke="{ACC}" stroke-width="2.2"/>')
    else:
        box(x, y, gw, gh)  # unknown kind: plain box, keeps the build valid

    if label:
        o.append(f'<text x="{cx:.1f}" y="{y+h-4:.1f}" font-size="11" fill="#555555" '
                 f'text-anchor="middle">{esc(label)}</text>')
    return o


# ---- SVG ------------------------------------------------------------------
def _svg(width, height, bands, nodes, edges, notes, icons):
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
             f'font-family="\'Red Hat Text\', system-ui, sans-serif" role="img">')
    o.append('<defs>'
             '<marker id="a" viewBox="0 0 10 10" refX="8.5" refY="5" '
             'markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
             '<path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker>'
             '<marker id="am" viewBox="0 0 10 10" refX="8.5" refY="5" '
             'markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
             '<path d="M0,0 L10,5 L0,10 z" fill="#b8650a"/></marker>'
             '</defs>')
    for b in bands:
        x, y, w, h = b["x"], b["y"], b["w"], b["h"]
        label, fill = b.get("label", ""), b.get("fill", "#fafafa")
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" '
                 f'stroke="#ddd"/>')
        if label:
            o.append(f'<text x="{x+12}" y="{y+20}" font-size="12" font-weight="700" '
                     f'fill="#888">{esc(label)}</text>')
    # Nodes are drawn BEFORE edges so arrowheads render on top of the boxes
    # (otherwise a box painted afterwards hides the head and the arrow looks
    # like it stops short or disappears behind the box).
    for n in nodes:
        fill, stroke = STYLES[n.get("style","box")]
        dash = ' stroke-dasharray="6 4"' if n.get("style")=="ghost" else ""
        sw = 2 if n.get("style") in ("box","accent","user","ink") else 1.5
        x,y,w,h = n["x"],n["y"],n["w"],n["h"]
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        lines = n["lines"]
        cx = x+w/2
        tcol = INK
        scol = GREY
        n_extra = len(lines)-1
        block_h = 17 + n_extra*15
        ty = y + (h-block_h)/2 + 14
        o.append(f'<text x="{cx}" y="{ty}" font-size="13.5" font-weight="700" fill="{tcol}" '
                 f'text-anchor="middle">{esc(lines[0])}</text>')
        for i,ln in enumerate(lines[1:]):
            o.append(f'<text x="{cx}" y="{ty+17+i*15}" font-size="11.5" fill="{scol}" '
                     f'text-anchor="middle">{esc(ln)}</text>')
    for e in edges:
        col = "#b8650a" if e.get("amber") else "#555"
        mk = "am" if e.get("amber") else "a"
        dash = ' stroke-dasharray="5 4"' if e.get("dashed") else ""
        ms = f' marker-start="url(#{mk})"' if e.get("bidir") else ""
        o.append(f'<path d="M{e["x1"]},{e["y1"]} L{e["x2"]},{e["y2"]}" fill="none" '
                 f'stroke="{col}" stroke-width="2"{dash}{ms} marker-end="url(#{mk})"/>')
        if e.get("label"):
            mx,my = (e["x1"]+e["x2"])/2, (e["y1"]+e["y2"])/2
            lx,ly = mx+e.get("lx",6), my+e.get("ly",-6)
            # white halo under the label so it stays legible over a line/box
            o.append(f'<text x="{lx}" y="{ly}" font-size="11" fill="#ffffff" stroke="#ffffff" '
                     f'stroke-width="3" paint-order="stroke" text-anchor="middle">'
                     f'{esc(e["label"])}</text>')
            o.append(f'<text x="{lx}" y="{ly}" font-size="11" fill="{col}" '
                     f'text-anchor="middle">{esc(e["label"])}</text>')
    for t in notes:
        anchor = t.get("anchor","start")
        bold = ' font-weight="700"' if t.get("bold") else ''
        o.append(f'<text x="{t["x"]}" y="{t["y"]}" font-size="{t.get("size",11)}" '
                 f'fill="{t.get("color","#888")}" text-anchor="{anchor}"{bold}>'
                 f'{esc(t["text"])}</text>')
    for ic in icons:
        o.extend(_eip_icon(ic["kind"], ic["x"], ic["y"], ic["w"], ic["h"], ic.get("label")))
    o.append('</svg>')
    return "\n".join(o)

# ---- Excalidraw -----------------------------------------------------------
def _exc(bands, nodes, edges, notes, icons):
    els = []
    def rect(x,y,w,h,stroke,bg,dashed=False):
        els.append({"id":f"r{_seed()}","type":"rectangle","x":x,"y":y,"width":w,"height":h,"angle":0,
            "strokeColor":stroke,"backgroundColor":bg,"fillStyle":"solid","strokeWidth":2,
            "strokeStyle":"dashed" if dashed else "solid","roughness":1,"opacity":100,"groupIds":[],
            "frameId":None,"roundness":{"type":3},"seed":_seed(),"versionNonce":_seed(),"isDeleted":False,
            "boundElements":[],"updated":1,"link":None,"locked":False})
    def text(x,y,s,size=14,color="#111111"):
        els.append({"id":f"t{_seed()}","type":"text","x":x,"y":y,"width":max(40,len(s)*size*0.55),
            "height":size*1.25,"angle":0,"strokeColor":color,"backgroundColor":"transparent","fillStyle":"solid",
            "strokeWidth":1,"strokeStyle":"solid","roughness":1,"opacity":100,"groupIds":[],
            "frameId":None,"roundness":None,"seed":_seed(),"versionNonce":_seed(),
            "isDeleted":False,"boundElements":[],"updated":1,"link":None,"locked":False,
            "text":s,"fontSize":size,"fontFamily":1,"textAlign":"left",
            "verticalAlign":"top","containerId":None,"originalText":s,"lineHeight":1.25,
            "baseline":size})
    def arrow(x1,y1,x2,y2,color="#555555",dashed=False):
        els.append({"id":f"a{_seed()}","type":"arrow","x":x1,"y":y1,"width":abs(x2-x1),"height":abs(y2-y1),
            "angle":0,"strokeColor":color,"backgroundColor":"transparent","fillStyle":"solid","strokeWidth":2,
            "strokeStyle":"dashed" if dashed else "solid","roughness":1,"opacity":100,"groupIds":[],
            "frameId":None,"roundness":{"type":2},"seed":_seed(),"versionNonce":_seed(),
            "isDeleted":False,"boundElements":[],"updated":1,"link":None,"locked":False,
            "points":[[0,0],[x2-x1,y2-y1]],"lastCommittedPoint":None,
            "startBinding":None,"endBinding":None,"startArrowhead":None,
            "endArrowhead":"arrow"})
    for b in bands:
        rect(b["x"],b["y"],b["w"],b["h"],"#dddddd",b.get("fill","#fafafa"))
        if b.get("label"):
            text(b["x"]+12,b["y"]+6,b["label"],12,"#888888")
    for n in nodes:
        fill,stroke = STYLES[n.get("style","box")]
        rect(n["x"],n["y"],n["w"],n["h"],stroke,fill,dashed=(n.get("style")=="ghost"))
        text(n["x"]+10,n["y"]+8,n["lines"][0],14,"#111111")
        for i,ln in enumerate(n["lines"][1:]):
            text(n["x"]+10,n["y"]+28+i*15,ln,11,"#555555")
    for e in edges:
        col = "#b8650a" if e.get("amber") else "#555555"
        arrow(e["x1"],e["y1"],e["x2"],e["y2"],col,dashed=e.get("dashed",False))
        if e.get("label"):
            text((e["x1"]+e["x2"])/2,(e["y1"]+e["y2"])/2-14,e["label"],11,col)
    for t in notes:
        text(t["x"],t["y"]-10,t["text"],t.get("size",11),t.get("color","#888888"))
    # EIP icons: the SVG carries the true pictogram; the editable companion gets
    # a labelled accent box so the source stays valid and adjustable.
    for ic in icons:
        lab_h = 18 if ic.get("label") else 0
        rect(ic["x"], ic["y"], ic["w"], ic["h"]-lab_h, "#e8870c", "#fff8ef")
        text(ic["x"]+6, ic["y"]+ic["h"]-lab_h-22, ic["kind"], 11, "#b8650a")
        if ic.get("label"):
            text(ic["x"]+6, ic["y"]+ic["h"]-16, ic["label"], 11, "#555555")
    return {"type":"excalidraw","version":2,"source":"https://excalidraw.com","elements":els,
            "appState":{"viewBackgroundColor":"#ffffff","gridSize":None},"files":{}}


# ---- C4 model (Simon Brown, c4model.com) ----------------------------------
# Architecture views: System Context, Container, Component, Dynamic and
# Deployment. Elements carry name / [type: technology] / description; rels are
# one-way arrows labelled with a verb and a [technology]; boundaries frame a
# software system, container or deployment node; key() draws the legend.
# Text wraps to the element width, rel endpoints are clipped to element edges,
# and _c4_check() warns about text overflow, off-canvas elements and labels
# that land on a box or on another label, so layout defects surface at build.
C4_KINDS = {
    #  kind               fill       stroke     type label
    "person":          ("#e7effa", "#1f4e8c", "Person"),
    "person_ext":      ("#f4f4f4", "#888888", "External Person"),
    "system":          ("#eef4fb", "#2f6db5", "Software System"),
    "system_ext":      ("#f4f4f4", "#888888", "External System"),
    "container":       ("#fff8ef", "#e8870c", "Container"),
    "container_db":    ("#fff8ef", "#e8870c", "Container"),
    "container_queue": ("#fff8ef", "#e8870c", "Container"),
    "container_ext":   ("#f4f4f4", "#888888", "External Container"),
    "component":       ("#ffffff", "#e8870c", "Component"),
}
C4_BOUNDARY = {  # kind -> (type label, dashed)
    "enterprise": ("Enterprise", True),
    "system":     ("Software System", True),
    "container":  ("Container", True),
    "deployment": ("Deployment Node", False),
    "group":      (None, True),
}
C4_KEY_NAMES = {
    "person": "person", "person_ext": "external person", "system": "software system",
    "system_ext": "external system", "container": "container",
    "container_db": "container: data store", "container_queue": "container: queue / topic",
    "container_ext": "external container", "component": "component",
}
_NAME_PX, _TYPE_PX, _DESC_PX = 13.5, 10.5, 11.0


def _tw(text, px, bold=False):
    """Approximate rendered width of text in Red Hat Text at px size."""
    return len(str(text)) * px * (0.6 if bold else 0.54)


def _split_long(word, px, width, bold):
    """Break a token wider than the box after '.', '/', '-' or ':' (hostnames, paths)."""
    if _tw(word, px, bold) <= width:
        return [word]
    parts, cur = [], ""
    for ch in word:
        cur += ch
        if ch in "./-:":
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)
    out, line = [], ""
    for part in parts:
        if line and _tw(line + part, px, bold) > width:
            out.append(line)
            line = part
        else:
            line += part
    out += [line] if line else []
    return out[:1] + ["\0" + piece for piece in out[1:]]  # \0 marks "no space before"


def _wrap(text, px, width, bold=False):
    words = [w for tok in str(text).split() for w in _split_long(tok, px, width, bold)]
    lines, cur = [], ""
    for w in words:
        glue = w.startswith("\0")
        w = w.lstrip("\0")
        cand = f"{cur}{w}" if glue else f"{cur} {w}".strip()
        if cur and _tw(cand, px, bold) > width:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines or [""]


def _c4_type(el):
    base = C4_KINDS[el["kind"]][2]
    tech = el.get("tech")
    return f"[{base}: {tech}]" if tech else f"[{base}]"


def _c4_body(el):
    """The rectangle text sits in (persons reserve a head above the body)."""
    x, y, w, h = el["x"], el["y"], el["w"], el["h"]
    if el["kind"].startswith("person"):
        head = min(h * 0.32, 34)
        return x, y + head * 0.72, w, h - head * 0.72
    if el["kind"] == "container_db":
        return x, y + 10, w, h - 18
    if el["kind"] == "container_queue":
        return x + 8, y, w - 24, h
    return x, y, w, h


def _c4_text_block(el):
    bx, by, bw, bh = _c4_body(el)
    inner = bw - 16
    name = _wrap(el["name"], _NAME_PX, inner, bold=True)
    typ = _wrap(_c4_type(el), _TYPE_PX, inner)
    desc = _wrap(el["desc"], _DESC_PX, inner) if el.get("desc") else []
    rows = ([(t, _NAME_PX, "700", "#111111") for t in name]
            + [(t, _TYPE_PX, "400", "#555555") for t in typ]
            + [(t, _DESC_PX, "400", "#333333") for t in desc])
    height = sum(px * 1.3 for _, px, _, _ in rows) + (4 if desc else 0)
    return rows, height, (bx, by, bw, bh)


def _clip(cx, cy, tx, ty, box):
    """Point where the segment from box centre (cx,cy) toward (tx,ty) leaves box."""
    x, y, w, h = box
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    ts = []
    if dx:
        ts += [(x - cx) / dx, (x + w - cx) / dx]
    if dy:
        ts += [(y - cy) / dy, (y + h - cy) / dy]
    ahead = [v for v in ts if v >= 0]
    if not ahead:  # anchor already outside the box: start from the anchor itself
        return cx, cy
    t = min(ahead)
    return cx + dx * t, cy + dy * t


def _c4_points(r, idx):
    if "points" in r:  # explicit polyline, used as-is
        return [tuple(p) for p in r["points"]]
    a, b = idx[r["src"]], idx[r["dst"]]
    ab = (a["x"], a["y"], a["w"], a["h"])
    bb = (b["x"], b["y"], b["w"], b["h"])
    ac = (a["x"] + a["w"] / 2 + r.get("sdx", 0), a["y"] + a["h"] / 2 + r.get("sdy", 0))
    bc = (b["x"] + b["w"] / 2 + r.get("ddx", 0), b["y"] + b["h"] / 2 + r.get("ddy", 0))
    via = [tuple(p) for p in r.get("via", [])]
    first = via[0] if via else bc
    last = via[-1] if via else ac
    p0 = _clip(*ac, *first, ab)
    p1 = _clip(*bc, *last, bb)
    return [p0, *via, p1]


def _c4_label_rows(r):
    verb = f'{r["step"]}. {r["label"]}' if r.get("step") is not None else r["label"]
    rows = [(verb, 11.0, "#111111")]
    if r.get("tech"):
        rows.append((f'[{r["tech"]}]', 10.0, "#555555"))
    return rows


def _c4_label_box(r, pts):
    segs = list(itertools.pairwise(pts))
    (x1, y1), (x2, y2) = max(segs, key=lambda s: (s[1][0] - s[0][0]) ** 2 + (s[1][1] - s[0][1]) ** 2)
    pos = r.get("pos", 0.5)
    mx, my = x1 + (x2 - x1) * pos + r.get("lx", 0), y1 + (y2 - y1) * pos + r.get("ly", 0)
    rows = _c4_label_rows(r)
    w = max(_tw(t, px) for t, px, _ in rows)
    h = sum(px * 1.25 for _, px, _ in rows)
    return mx, my, (mx - w / 2, my - h / 2, w, h), rows


def _overlap(a, b, pad=0):
    return not (a[0] + a[2] <= b[0] + pad or b[0] + b[2] <= a[0] + pad
                or a[1] + a[3] <= b[1] + pad or b[1] + b[3] <= a[1] + pad)


def _c4_check(width, height, c4, boundaries, label_boxes):
    warns = []
    for el in c4:
        if el["x"] < 0 or el["y"] < 0 or el["x"] + el["w"] > width - 2 or el["y"] + el["h"] > height - 2:
            warns.append(f'{el["id"]}: extends past the canvas')
        rows, th, (_, _, bw, bh) = _c4_text_block(el)
        wide = [t for t, px, wt, _ in rows if _tw(t, px, wt == "700") > bw - 8]
        if wide:
            warns.append(f'{el["id"]}: text wider than the box: {wide[0]!r}')
        if th > bh - 6:
            warns.append(f'{el["id"]}: text needs {th:.0f}px, box body has {bh:.0f}px')
    titles = [(b["name"], (b["x"] + 8, b["y"] + 4, max(_tw(b["name"], 12.5, True), 130), 34))
              for b in boundaries]
    for b in boundaries:
        if b["x"] < 0 or b["y"] < 0 or b["x"] + b["w"] > width - 1 or b["y"] + b["h"] > height - 1:
            warns.append(f'boundary {b["name"]}: extends past the canvas')
    for i, (rid, lb) in enumerate(label_boxes):
        for el in c4:
            if _overlap(lb, (el["x"], el["y"], el["w"], el["h"]), pad=1):
                warns.append(f'rel label {rid}: overlaps element {el["id"]}')
        for bname, tb in titles:
            if _overlap(lb, tb):
                warns.append(f'rel label {rid}: overlaps the title of boundary {bname}')
        for rid2, lb2 in label_boxes[i + 1:]:
            if _overlap(lb, lb2):
                warns.append(f'rel label {rid}: overlaps rel label {rid2}')
    return warns


def _x_base(kind, x, y, w, h, stroke, bg, dashed=False, **extra):
    d = {"id": f"{kind[0]}{_seed()}", "type": kind, "x": x, "y": y, "width": w, "height": h,
         "angle": 0, "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid",
         "strokeWidth": 2, "strokeStyle": "dashed" if dashed else "solid", "roughness": 0,
         "opacity": 100, "groupIds": [], "frameId": None, "roundness": None, "seed": _seed(),
         "versionNonce": _seed(), "isDeleted": False, "boundElements": [], "updated": 1,
         "link": None, "locked": False}
    d.update(extra)
    return d


def _x_text(x, y, s, size, color, align="left"):
    w = max(20, _tw(s, size))
    if align == "center":
        x -= w / 2
    return _x_base("text", x, y, w, size * 1.25, color, "transparent", text=s, fontSize=size,
                   fontFamily=2, textAlign=align, verticalAlign="top", containerId=None,
                   originalText=s, lineHeight=1.25, baseline=size)


def _c4_validate(c4, boundaries, rels, key):
    """Fail fast with a message that names the bad element, boundary or rel."""
    idx = {}
    for el in c4:
        if el.get("kind") not in C4_KINDS:
            raise ValueError(f'element {el.get("id")!r}: unknown C4 kind {el.get("kind")!r}; '
                             f"known: {sorted(C4_KINDS)}")
        if el.get("id") in idx:
            raise ValueError(f'duplicate id {el.get("id")!r}')
        idx[el["id"]] = el
    for b in boundaries:
        if b.get("kind", "system") not in C4_BOUNDARY:
            raise ValueError(f'boundary {b.get("name")!r}: unknown kind {b.get("kind")!r}; '
                             f"known: {sorted(C4_BOUNDARY)}")
        if "id" in b:  # rels may start or end on a boundary
            if b["id"] in idx:
                raise ValueError(f'duplicate id {b["id"]!r}')
            idx[b["id"]] = b
    for i, r in enumerate(rels):
        where = f'rel {i} ({r.get("label")!r})'
        if "points" in r:
            if len(r["points"]) < 2:
                raise ValueError(f"{where}: points needs at least two [x, y] pairs")
            continue
        for side in ("src", "dst"):
            if r.get(side) not in idx:
                raise ValueError(f"{where}: unknown {side} id {r.get(side)!r}; known: {sorted(idx)}")
    if key and key.get("cols", 1) < 1:
        raise ValueError("key: cols must be at least 1")
    return idx


def _c4_render(width, height, title, subtitle, c4, boundaries, rels, key):
    if not (title or subtitle or c4 or boundaries or rels or key):
        return [], [], []
    o, x = [], []
    idx = _c4_validate(c4, boundaries, rels, key)
    if title:
        o.append(f'<text x="{width/2}" y="32" font-size="20" font-weight="700" fill="#111111" '
                 f'text-anchor="middle">{esc(title)}</text>')
        x.append(_x_text(width / 2, 14, title, 20, "#111111", "center"))
    if subtitle:
        o.append(f'<text x="{width/2}" y="54" font-size="12.5" font-style="italic" fill="#555555" '
                 f'text-anchor="middle">{esc(subtitle)}</text>')
        x.append(_x_text(width / 2, 42, subtitle, 12.5, "#555555", "center"))
    for b in boundaries:  # outermost first: pass them in nesting order
        typ, dashed = C4_BOUNDARY[b.get("kind", "system")]
        bx, by, bw, bh = b["x"], b["y"], b["w"], b["h"]
        fill = b.get("fill", "#fcfcfc" if b.get("kind") == "deployment" else "none")
        da = ' stroke-dasharray="7 5"' if dashed else ""
        o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="{fill}" '
                 f'stroke="#8a8a8a" stroke-width="1.4"{da}/>')
        o.append(f'<text x="{bx+12}" y="{by+19}" font-size="12.5" font-weight="700" '
                 f'fill="#333333">{esc(b["name"])}</text>')
        x.append(_x_base("rectangle", bx, by, bw, bh, "#8a8a8a",
                         fill if fill != "none" else "transparent", dashed, roundness={"type": 3}))
        x.append(_x_text(bx + 12, by + 6, b["name"], 12.5, "#333333"))
        if typ:
            t = f'[{typ}: {b["tech"]}]' if b.get("tech") else f"[{typ}]"
            o.append(f'<text x="{bx+12}" y="{by+34}" font-size="10.5" fill="#666666">{esc(t)}</text>')
            x.append(_x_text(bx + 12, by + 22, t, 10.5, "#666666"))
    for el in c4:
        fill, stroke, _ = C4_KINDS[el["kind"]]
        ex, ey, ew, eh = el["x"], el["y"], el["w"], el["h"]
        k = el["kind"]
        if k.startswith("person"):
            head = min(eh * 0.32, 34)
            r = head / 2
            bx, by, bw, bh = _c4_body(el)
            o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="18" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="2"/>')
            o.append(f'<circle cx="{ex+ew/2}" cy="{ey+r}" r="{r}" fill="{fill}" stroke="{stroke}" '
                     f'stroke-width="2"/>')
            x.append(_x_base("rectangle", bx, by, bw, bh, stroke, fill, roundness={"type": 3}))
            x.append(_x_base("ellipse", ex + ew / 2 - r, ey, head, head, stroke, fill))
        elif k == "container_db":
            ry = 9
            o.append(f'<path d="M{ex},{ey+ry} L{ex},{ey+eh-ry} A{ew/2},{ry} 0 0 0 {ex+ew},{ey+eh-ry} '
                     f'L{ex+ew},{ey+ry} A{ew/2},{ry} 0 0 0 {ex},{ey+ry} Z" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="2"/>')
            o.append(f'<path d="M{ex},{ey+ry} A{ew/2},{ry} 0 0 0 {ex+ew},{ey+ry}" fill="none" '
                     f'stroke="{stroke}" stroke-width="2"/>')
            x.append(_x_base("rectangle", ex, ey + ry, ew, eh - 2 * ry, stroke, fill))
            x.append(_x_base("ellipse", ex, ey, ew, 2 * ry, stroke, fill))
            x.append(_x_base("ellipse", ex, ey + eh - 2 * ry, ew, 2 * ry, stroke, fill))
        elif k == "container_queue":
            rx = 10
            o.append(f'<path d="M{ex+rx},{ey} L{ex+ew-rx},{ey} A{rx},{eh/2} 0 0 1 {ex+ew-rx},{ey+eh} '
                     f'L{ex+rx},{ey+eh} A{rx},{eh/2} 0 0 1 {ex+rx},{ey} Z" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="2"/>')
            o.append(f'<path d="M{ex+ew-rx},{ey} A{rx},{eh/2} 0 0 0 {ex+ew-rx},{ey+eh}" fill="none" '
                     f'stroke="{stroke}" stroke-width="2"/>')
            x.append(_x_base("rectangle", ex, ey, ew, eh, stroke, fill, roundness={"type": 3}))
        else:
            da = ' stroke-dasharray="6 4"' if el.get("dashed") else ""
            o.append(f'<rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="9" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="2"{da}/>')
            x.append(_x_base("rectangle", ex, ey, ew, eh, stroke, fill, el.get("dashed", False),
                             roundness={"type": 3}))
        rows, th, (bx, by, bw, bh) = _c4_text_block(el)
        cx, ty = bx + bw / 2, by + (bh - th) / 2
        for i, (t, px, wt, col) in enumerate(rows):
            if i and rows[i - 1][1] == _TYPE_PX and px == _DESC_PX:
                ty += 4  # breathing room between the type line and the description
            o.append(f'<text x="{cx}" y="{ty + px:.1f}" font-size="{px}" font-weight="{wt}" '
                     f'fill="{col}" text-anchor="middle">{esc(t)}</text>')
            x.append(_x_text(cx, ty, t, px, col, "center"))
            ty += px * 1.3
    label_boxes = []
    for i, r in enumerate(rels):
        pts = _c4_points(r, idx)
        col = r.get("color", "#555555")
        mk = "am" if col == AMBER else "a"
        da = ' stroke-dasharray="6 5"' if r.get("dashed") else ""
        d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.8"{da} '
                 f'marker-end="url(#{mk})"/>')
        x0, y0 = pts[0]
        x.append(_x_base("arrow", x0, y0, abs(pts[-1][0] - x0), abs(pts[-1][1] - y0), col,
                         "transparent", r.get("dashed", False),
                         points=[[px - x0, py - y0] for px, py in pts], lastCommittedPoint=None,
                         startBinding=None, endBinding=None, startArrowhead=None,
                         endArrowhead="arrow"))
        if not r.get("label"):
            continue
        mx, _my, lb, rows = _c4_label_box(r, pts)
        label_boxes.append((r.get("id", f'{r.get("src","?")}->{r.get("dst","?")}#{i}'), lb))
        ty = lb[1]
        for t, px, tcol in rows:
            for fillc, extra in (("#ffffff", ' stroke="#ffffff" stroke-width="4" paint-order="stroke"'),
                                 (tcol, "")):
                o.append(f'<text x="{mx:.1f}" y="{ty + px:.1f}" font-size="{px}" fill="{fillc}"'
                         f'{extra} text-anchor="middle">{esc(t)}</text>')
            x.append(_x_text(mx, ty, t, px, tcol, "center"))
            ty += px * 1.25
    if key:
        o_k, x_k = _c4_key(key, c4, boundaries, rels)
        o += o_k
        x += x_k
    warns = _c4_check(width, height, c4, boundaries, label_boxes)
    for w in warns:
        print("  warn:", w)
    return o, x, warns


def _c4_key(key, c4, boundaries, rels):
    """Legend listing only the element kinds, boundaries and line styles in use."""
    o, x = [], []
    kx, ky = key["x"], key["y"]
    kinds = list(dict.fromkeys(el["kind"] for el in c4))
    rows = [("el", k, C4_KEY_NAMES[k]) for k in kinds]
    for bk in dict.fromkeys(b.get("kind", "system") for b in boundaries):
        rows.append(("bd", bk, f'{C4_BOUNDARY[bk][0] or "group"} boundary'.lower()))
    rows.append(("ln", False, key.get("solid", "relationship (synchronous)")))
    if any(r.get("dashed") for r in rels):
        rows.append(("ln", True, key.get("dashed", "relationship (asynchronous)")))
    cols = key.get("cols", 1)
    per = -(-len(rows) // cols)
    colw = key.get("colw", 200)
    kw, kh = cols * colw + 16, 30 + per * 20
    o.append(f'<rect x="{kx}" y="{ky}" width="{kw}" height="{kh}" rx="6" fill="#ffffff" '
             f'stroke="#cccccc"/>')
    o.append(f'<text x="{kx+10}" y="{ky+17}" font-size="11" font-weight="700" fill="#555555">Key</text>')
    x.append(_x_base("rectangle", kx, ky, kw, kh, "#cccccc", "#ffffff"))
    x.append(_x_text(kx + 10, ky + 5, "Key", 11, "#555555"))
    for i, (typ, k, label) in enumerate(rows):
        cx = kx + 10 + (i // per) * colw
        cy = ky + 26 + (i % per) * 20
        if typ == "el":
            fill, stroke, _ = C4_KINDS[k]
            o.append(f'<rect x="{cx}" y="{cy}" width="26" height="13" rx="3" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="1.5"/>')
            x.append(_x_base("rectangle", cx, cy, 26, 13, stroke, fill))
        elif typ == "bd":
            da = ' stroke-dasharray="4 3"' if C4_BOUNDARY[k][1] else ""
            o.append(f'<rect x="{cx}" y="{cy}" width="26" height="13" rx="3" fill="none" '
                     f'stroke="#8a8a8a" stroke-width="1.3"{da}/>')
            x.append(_x_base("rectangle", cx, cy, 26, 13, "#8a8a8a", "transparent", C4_BOUNDARY[k][1]))
        else:
            da = ' stroke-dasharray="5 4"' if k else ""
            o.append(f'<path d="M{cx},{cy+7} L{cx+24},{cy+7}" stroke="#555555" stroke-width="1.6"'
                     f'{da} marker-end="url(#a)"/>')
            x.append(_x_base("arrow", cx, cy + 7, 24, 0, "#555555", "transparent", k,
                             points=[[0, 0], [24, 0]], lastCommittedPoint=None, startBinding=None,
                             endBinding=None, startArrowhead=None, endArrowhead="arrow"))
        o.append(f'<text x="{cx+34}" y="{cy+11}" font-size="11" fill="#333333">{esc(label)}</text>')
        x.append(_x_text(cx + 34, cy, label, 11, "#333333"))
    return o, x


def emit(name, width, height, bands=None, nodes=None, edges=None, notes=None, icons=None,
         title=None, subtitle=None, c4=None, boundaries=None, rels=None, key=None):
    bands = bands or []
    nodes = nodes or []
    edges = edges or []
    notes = notes or []
    icons = icons or []
    _RNG.seed(name)
    svg = Path(OUT) / f"{name}.svg"
    exc = Path(OUT) / f"{name}.excalidraw"
    c4svg, c4exc, warns = _c4_render(width, height, title, subtitle, c4 or [], boundaries or [],
                              rels or [], key)
    body = _svg(width, height, bands, nodes, edges, notes, icons)
    if c4svg:  # C4 layers go after the plain layers, before the closing tag
        body = body[: body.rindex("</svg>")] + "\n".join(c4svg) + "\n</svg>"
    svg.write_text(body, encoding="utf-8")
    doc = _exc(bands, nodes, edges, notes, icons)
    doc["elements"].extend(c4exc)
    exc.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    # validate
    xml.dom.minidom.parseString(svg.read_text(encoding="utf-8"))
    json.loads(exc.read_text(encoding="utf-8"))
    print("emit", name)
    return warns  # C4 layout warnings (empty list when clean or when C4 is unused)
