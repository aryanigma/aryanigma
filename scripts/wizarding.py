"""Wizarding profile, pass 1: the arrival at the castle, the letter, and the vault.

Original pixel art only: no names, crests or likenesses from any film or book.
Run: python scripts/wizarding.py   (writes assets/wiz/*.svg)
"""

import base64
import io
import json
from pathlib import Path
import random

from PIL import Image

from build_profile import (ASSETS, BRONZE, BRONZE_HI, EMBER, MUTED, NIGHT, NIGHT2, PALE, gradients, plate, snow,
                           sparkle, svg, text)
from pixel import MATS, OUTLINE, Canvas, rects, swap
from sprites import BLUE_FIRE, MOUTH, WARM_FIRE, body, breath, flame, tail, wing

OUT = ASSETS / "wiz"

MATS.update({
    "p": ("#c99470", "#dfb08c", "#a2704f"),  # skin
    "h": ("#1d1715", "#2f2622", "#120e0d"),  # dark hair
    "o": ("#2d2b30", "#3e3b42", "#1e1c21"),  # charcoal overcoat
    "v": ("#7c2c3a", "#9a3a4b", "#5a1f2a"),  # maroon sweater
    "W": ("#e8e4dc", "#ffffff", "#b9b3a8"),  # shirt collar
    "t": ("#4a4c52", "#5d6066", "#36383d"),  # grey trousers
    "K": ("#141416", "#26262a", "#0c0c0e"),  # shoes, tie
    "q": ("#262a40", "#343a56", "#1a1d2e"),  # slate roofs
    "x": ("#1f2230", "#2c3043", "#151722"),  # cliff rock
    "u": ("#e3e8ef", "#ffffff", "#b4bfcc"),  # moon
    "O": ("#8a6a4a", "#b08a62", "#5e4630"),  # owl feathers
    "Q": ("#6e533a", "#8e6c4c", "#4b3826"),  # owl wings
    "Y": ("#d9c8a8", "#efe2c6", "#b09f80"),  # owl face
    "P": ("#e6d9bb", "#f5ecd5", "#c4b48d"),  # parchment
    "R": ("#9b2230", "#c4384a", "#6a1520"),  # wax
})
LAMP = "#ffd05a"
INK = "#3b2a1c"


def crisp(x, y, s, inner):
    return f'<g transform="translate({x} {y}) scale({s})" shape-rendering="crispEdges">{inner}</g>'


# ------------------------------------------------------------------ sprites

STATS = json.loads((ASSETS / "stats.json").read_text())
ART = Path(__file__).resolve().parents[1] / "art"
POSES = {"raise": (128, 14), "point": (128, 37), "front": (76, 17)}  # wand tip, in art pixels
PIXELATED = "image-rendering:crisp-edges;image-rendering:pixelated"


def pose(name, x, y, scale, crop=None, flip=False):
    """Aryan's own character art (art/aryan-*.png, native pixels), embedded so the SVG stays one file."""
    im = Image.open(ART / f"aryan-{name}.png")
    if crop:
        im = im.crop(crop)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    w, h = im.width * scale, im.height * scale
    tf = f' transform="translate({2 * x + w} 0) scale(-1 1)"' if flip else ""
    return f'<image href="data:image/png;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" style="{PIXELATED}"{tf}/>'


def tip_at(name, x, y, scale):
    tx, ty = POSES[name]
    return x + (tx + .5) * scale, y + (ty + .5) * scale
WAND_TIP = (24, 16)


def wizard(wand=True):
    """Placeholder for Aryan until his own character art arrives: a back-lit figure in a long coat."""
    c = Canvas(28, 46, 1, 1)
    c.line((10, 36), (10, 42), 1.1, "o").line((15, 36), (15, 42), 1.1, "o")
    c.poly([(6, 15), (18, 15), (20.5, 38), (3.5, 38)], "o")
    c.line((7, 16), (5.5, 27), 1.4, "o")
    if wand:
        c.line((17.5, 16), (21, 22.5), 1.4, "o").ellipse(21.6, 23, 1.1, 1.1, "o").line((21.8, 22.4), (24.4, 15), .45, "d")
    else:
        c.line((17.5, 16), (19, 27), 1.4, "o")
    c.line((12.5, 11), (12.5, 15), 1.1, "o").ellipse(12.5, 7.2, 4.6, 5, "h")
    col = c.colours()
    for (x, y), v in list(col.items()):  # moonlight rims the left edge
        if v != OUTLINE and (x - 1, y) not in col:
            col[(x, y)] = "#5a6684"
    return col


def owl(up):
    """Side view in flight, facing right: round head with ear tufts and a pale facial disc, barred body."""
    c = Canvas(32, 24, 1, 1)
    if up:
        c.poly([(11, 10), (19, 9), (16, 1), (11, -1), (6, 2)], "Q")
    c.poly([(9, 11), (2, 12), (1, 15), (9, 15)], "Q")  # tail
    c.ellipse(14, 13, 6.5, 5, "O").ellipse(21, 9.5, 4.6, 4.4, "O")
    c.poly([(18.5, 6), (18.6, 2.6), (20.6, 5.4)], "O").poly([(22, 5.4), (23.6, 2.8), (24, 6)], "O")
    c.ellipse(22.6, 10, 2.9, 3.1, "Y")
    if not up:
        c.poly([(11, 12), (19, 12), (17, 22), (12, 23), (7, 19)], "Q")
    c.line((15, 17.5), (15, 19.5), .5, "w").line((18, 17.5), (18, 19.5), .5, "w")  # talons
    col = c.colours()
    col[(24, 10)] = "#ffb43a"
    col[(23, 10)] = col[(24, 11)] = "#140e0c"
    col[(26, 11)] = col[(26, 12)] = "#c79a3c"  # beak
    for x, y in ((12, 12), (14, 14), (16, 12), (11, 15), (15, 16), (13, 10)):
        if col.get((x, y)) == MATS["O"][0]:
            col[(x, y)] = MATS["O"][2]
    return col


def perched_owl(blink):
    """Front view: ear tufts, a heart of two pale discs, big amber eyes, barred chest, folded wings, talons."""
    c = Canvas(24, 30, 1, 1)
    c.ellipse(11, 18, 8, 9, "O").ellipse(11, 9, 7.6, 6.4, "O")
    c.poly([(4, 5), (3, -1), (7.5, 3.5)], "O").poly([(18, 5), (19, -1), (14.5, 3.5)], "O")
    c.ellipse(7.8, 9.2, 3.4, 3.4, "Y").ellipse(14.2, 9.2, 3.4, 3.4, "Y")
    c.ellipse(11, 19.5, 5, 6.2, "Y")
    c.poly([(2.6, 13), (6, 14), (6.5, 26), (3.6, 24)], "Q").poly([(19.4, 13), (16, 14), (15.5, 26), (18.4, 24)], "Q")
    for x in (8, 10, 12, 14):
        c.line((x, 26.5), (x, 28), .5, "w")
    col = c.colours()
    for cx in (8, 14):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                col[(cx + dx, 9 + dy)] = MATS["Y"][2] if blink else "#ffb43a"
        if not blink:
            col[(cx, 9)] = col[(cx, 10)] = "#140e0c"
            col[(cx - 1, 8)] = "#fff3c4"
    col[(11, 11)] = col[(11, 12)] = "#c79a3c"
    for y in range(16, 25, 3):  # chevron bars on the chest
        for x in range(8, 15):
            if (x + y) % 3 == 0 and col.get((x, y)) == MATS["Y"][0]:
                col[(x, y)] = "#a38b6a"
    return col


def boat():
    c = Canvas(18, 12, 1, 1)
    c.poly([(0, 8), (16, 8), (13.5, 11), (2.5, 11)], "d")
    c.line((12, 1.5), (12, 8), .4, "s").line((12, 1.5), (14, 1.5), .35, "s")
    c.ellipse(5, 6.4, 1.5, 1.8, "o").ellipse(8.5, 6.4, 1.5, 1.8, "v")  # two small passengers
    col = c.colours()
    col[(15, 3)] = LAMP
    col[(15, 4)] = "#ff9a2e"
    return col


def castle():
    """Original castle on a cliff: a great tower, three lesser ones, a long hall; cells are 4px."""
    c = Canvas(152, 84, 1, 1)
    c.poly([(0, 84), (6, 66), (30, 58), (110, 56), (138, 62), (152, 84)], "x")
    blocks = [(10, 46, 28, 60), (28, 24, 37, 60), (40, 34, 101, 58), (62, 12, 75, 58), (86, 26, 93, 40),
              (104, 20, 113, 58), (113, 42, 136, 62)]
    for x0, y0, x1, y1 in blocks:
        c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "l")
    for x0, y0, x1, top in ((26, 24, 39, 12), (60, 12, 77, -1), (84, 26, 95, 17), (102, 20, 115, 7)):
        c.poly([(x0, y0), (x1, y0), ((x0 + x1) / 2, top)], "q")
    for x0, x1, y in ((40, 62, 34), (75, 101, 34), (10, 28, 46), (113, 136, 42)):
        for x in range(x0, x1 - 1, 4):
            c.poly([(x, y - 2), (x + 2, y - 2), (x + 2, y), (x, y)], "l")
    col = c.colours()
    rng = random.Random(7)
    windows = [[], [], []]
    for x0, y0, x1, y1 in blocks:
        for y in range(y0 + 4, y1 - 3, 6):
            for x in range(x0 + 2, x1 - 1, 4):
                if rng.random() < .62:
                    windows[rng.randrange(3)].append((x + 1, y + 1))
    return col, windows


# ------------------------------------------------------------------ scenes

def stars(rng, w, top, bottom, n):
    out = []
    for _ in range(n):
        x, y, s = round(rng.uniform(10, w - 10)), round(rng.uniform(top, bottom)), rng.choice((2, 3, 3, 4))
        out.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="#e8dfc0" opacity="{rng.uniform(.3, .9):.2f}" '
                   f'style="animation:tw {rng.uniform(2.5, 6):.1f}s ease-in-out {-rng.uniform(0, 6):.1f}s infinite"/>')
    return "".join(out)


def mountains(rng, w, base, peak, mat, seed):
    rng = random.Random(seed)
    cw = w // 4 + 2
    c = Canvas(cw, (base - peak) // 4 + 2)
    h = c.h
    pts, x = [(0, h)], 0
    while x < cw:
        pts.append((x, rng.uniform(1, h * .7)))
        x += rng.uniform(8, 22)
    pts += [(cw, rng.uniform(1, h * .7)), (cw, h)]
    MATS.setdefault(mat[0], mat[1])
    c.poly(pts, mat[0])
    return crisp(0, peak, 4, rects(c.colours(outline=False)))


def arrival():
    rng = random.Random(11)
    w, h = 1200, 540
    lake = 418
    ca, windows = castle()
    cx, cy = 560, lake - 82 * 4
    lit = "".join(
        f'<g fill="{LAMP}" style="animation:flick{i} {3 + i * 1.3:.1f}s step-end infinite">'
        + "".join(f'<rect x="{x}" y="{y}" width="1" height="2"/>' for x, y in group) + "</g>"
        for i, group in enumerate(windows))
    castle_svg = rects(ca) + lit
    reflection = (f'<g opacity=".22" transform="translate({cx} {lake + 109}) scale(4 -1.2)" shape-rendering="crispEdges">'
                  f'{castle_svg}</g>')
    shimmer = "".join(
        f'<rect x="{rng.randrange(0, w)}" y="{rng.randrange(lake + 8, h - 20)}" width="{rng.choice((12, 20, 32))}" height="3" '
        f'fill="#9fb6d6" opacity="0" style="animation:shim {rng.uniform(3, 6):.1f}s ease-in-out {-rng.uniform(0, 6):.1f}s infinite"/>'
        for _ in range(46))
    moon = Canvas(18, 18, 1, 1).ellipse(8, 8, 8, 8, "u")
    mc = moon.colours()
    for x, y in ((5, 6), (6, 6), (10, 11), (11, 11), (11, 12), (7, 12)):
        mc[(x, y)] = "#c3ccd8"
    owls, owl_css = swap([rects(owl(True)), rects(owl(False))], [0, 1], .5, "ow")
    boats = "".join(
        f'<g style="animation:row{i} {d}s ease-in-out {-k}s infinite alternate">{crisp(x, lake + y, 4, rects(boat()))}'
        f'<circle cx="{x + 16.5 * 4}" cy="{lake + y + 4.5 * 4}" r="22" fill="url(#lamp)"/></g>'
        for i, (x, y, d, k) in enumerate(((380, 8, 18, 2), (500, 38, 22, 9), (360, 64, 20, 14))))
    mx, my, ms = 36, h - 326, 2
    me, me_css = (f'<g style="animation:breathe 3.2s steps(1) infinite">{pose("raise", mx, my, ms)}</g>',
                  "@keyframes breathe{50%{transform:translateY(2px)}}")
    tip_ = tip_at("raise", mx, my, ms)
    rng2 = random.Random(5)
    motes = (f'<g style="transform-box:fill-box;transform-origin:center;animation:orbit 4s linear infinite">'
             f'<ellipse cx="{tip_[0]}" cy="{tip_[1]}" rx="58" ry="16" fill="none" stroke="#ffe39a" stroke-width="3" stroke-dasharray="18 26" opacity=".8"/></g>'
             + "".join(sparkle(round(tip_[0] + rng2.uniform(-50, 50)), round(tip_[1] + rng2.uniform(-40, 30)), rng2.choice((4, 6, 8)), "#fff3c4",
                               f'opacity="0" style="animation:glint {rng2.uniform(1.4, 2.6):.1f}s ease-in-out {-rng2.uniform(0, 3):.1f}s infinite"')
                       for _ in range(9)))
    tip = tip_
    title, tw = text("ARYAN ALI KHAN", 64, 94, 50, PALE, tracking=7)
    sub, _ = text("COMPUTER SCIENCE AT FAST  ·  BUILDING AT TRINITY BYTE", 64, 150, 15, MUTED, tracking=3.2)
    shore = Canvas(110, 30)
    shore.poly([(0, 6), (40, 4), (70, 10), (94, 20), (110, 30), (0, 30)], "x")
    body_svg = f"""<defs>{gradients()}
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0b0e1a"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>
<linearGradient id="water" x2="0" y2="1"><stop stop-color="#141b2e"/><stop offset="1" stop-color="#0b0f1b"/></linearGradient>
<radialGradient id="lamp"><stop stop-color="{LAMP}" stop-opacity=".5"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#dfe8ff" stop-opacity=".25"/><stop offset="1" stop-color="#dfe8ff" stop-opacity="0"/></radialGradient>
<radialGradient id="wandglow"><stop stop-color="#fff3c4" stop-opacity=".8"/><stop offset=".35" stop-color="{LAMP}" stop-opacity=".25"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>
</defs>
<clipPath id="frame"><rect width="{w}" height="{h}"/></clipPath>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{stars(rng, w, 10, 300, 70)}
<circle cx="1084" cy="92" r="110" fill="url(#halo)"/>{crisp(1048, 56, 4, rects(mc))}
{mountains(rng, w, lake, 250, ("M", ("#161a2a", "#161a2a", "#161a2a")), 3)}
{mountains(rng, w, lake, 300, ("N", ("#1b2033", "#1b2033", "#1b2033")), 5)}
<rect y="{lake}" width="{w}" height="{h - lake}" fill="url(#water)"/>
<g clip-path="url(#frame)">{reflection}</g>{shimmer}
{crisp(cx, cy, 4, castle_svg)}
<g style="animation:fly 16s linear infinite">{crisp(0, 210, 3, owls)}</g>
{boats}
{crisp(0, h - 30 * 4, 4, rects(shore.colours(outline=False)))}
<circle cx="{tip[0]}" cy="{tip[1]}" r="70" fill="url(#wandglow)" style="animation:pulse 2.4s ease-in-out infinite"/>
{me}{motes}
{title}<rect x="64" y="116" width="{tw:.0f}" height="2" fill="url(#bronze)"/>{sparkle(round(64 + tw / 2), 117, 6, BRONZE_HI)}
{sub}
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>"""
    css = (owl_css + me_css + "@keyframes tw{50%{opacity:.15}}"
           "@keyframes shim{0%,100%{opacity:0}50%{opacity:.35}}"
           "@keyframes fly{from{transform:translateX(-80px)}to{transform:translateX(1280px)}}"
           "@keyframes pulse{50%{opacity:.55}}"
           "@keyframes orbit{to{transform:rotate(360deg)}}@keyframes glint{0%,60%,100%{opacity:0}75%{opacity:1}}"
           "@keyframes mote{from{transform:translateY(0);opacity:1}to{transform:translateY(-60px);opacity:0}}"
           "@keyframes flick0{0%{opacity:1}40%{opacity:.55}55%{opacity:1}}"
           "@keyframes flick1{0%{opacity:.7}30%{opacity:1}80%{opacity:.6}}"
           "@keyframes flick2{0%{opacity:1}65%{opacity:.4}75%{opacity:1}}"
           + "".join(f"@keyframes row{i}{{to{{transform:translateX({d}px)}}}}" for i, d in enumerate((120, -90, 150))))
    desc = ("Aryan Ali Khan: computer science at FAST, building at Trinity Byte. A pixel Aryan in a long coat stands on the shore "
            "of a night lake with a glowing wand, lantern boats cross toward a lit castle on a cliff, and an owl flies past the moon.")
    return svg(w, h, body_svg, css, "Aryan Ali Khan", desc)


LETTER = (  # text, face, size, x (from the parchment's left), y (from its top), anchor, tracking, starts writing at (s)
    ("ARYAN ALI KHAN", "label", 15, 354, 52, "middle", 7, 4.8),
    ("To whoever opens this,", "italic", 26, 60, 116, "start", 0, 5.5),
    ("I study computer science at FAST, since 2024,", "text", 20, 92, 166, "start", 0, 6.5),
    ("and build for clients at Trinity Byte, since 2026.", "text", 20, 60, 204, "start", 0, 7.5),
    ("Mostly, I write systems that keep running after dark.", "text", 20, 92, 256, "start", 0, 8.7),
    ("Yours,", "italic", 22, 470, 306, "start", 0, 10.0),
)


def letter():
    """An owl flies in with a rolled scroll, drops it and lands on a perch; the scroll unrolls, writes itself,
    stays open to be read, then rolls shut and fades before the owl comes round again."""
    w, h, D = 1200, 470, 27
    T = {"drop": 2.1, "big": 3.0, "open": 4.5, "sig": 10.8, "close": 23.0, "shut": 24.5, "gone": 25.3}
    f = {k: v / D for k, v in T.items()}
    pw, ph = 118, 66  # parchment, in 6px cells
    px, py = (w - pw * 6) / 2, 40
    cx, cy = w / 2, py + ph * 3
    paper = Canvas(pw + 2, ph + 2, 1, 1)
    rng = random.Random(4)
    edge = [(0, 0)] + [(x, rng.uniform(-.6, .6)) for x in range(8, pw, 8)] + [(pw, 0), (pw, ph)] + \
           [(x, ph + rng.uniform(-.6, .6)) for x in range(pw - 8, 0, -8)] + [(0, ph)]
    paper.poly(edge, "P")
    pc = paper.colours()
    for _ in range(60):
        x, y = rng.randrange(3, pw), rng.randrange(3, ph)
        if pc.get((x, y)) == MATS["P"][0]:
            pc[(x, y)] = "#d9caa6"

    def anim(attr, values, times, kind=None):
        tag = f'animateTransform attributeName="transform" type="{kind}"' if kind else f'animate attributeName="{attr}"'
        return f'<{tag} values="{values}" keyTimes="{times}" dur="{D}s" repeatCount="indefinite"/>'

    keys = lambda *ts: ";".join(f"{t:.4f}" for t in ts)
    lines, clips = [], []
    for i, (s_, face, size, lx, ly, anchor, track, t0) in enumerate(LETTER):
        d, lw = text(s_, px + lx, py + ly, size, INK, anchor, track, face)
        x0 = px + lx - (lw / 2 if anchor == "middle" else 0)
        a0, a1 = t0 / D, (t0 + .25 + len(s_) * .016) / D
        clips.append(f'<clipPath id="ink{i}"><rect x="{x0 - 10:.0f}" y="{py + ly - size - 8}" height="{size + 20}" width="0">'
                     + anim("width", f"0;0;{lw + 24:.0f};{lw + 24:.0f}", keys(0, a0, a1, 1)) + "</rect></clipPath>")
        lines.append(f'<g clip-path="url(#ink{i})">{d}</g>')
    rule = (f'<rect x="{cx - 150}" y="{py + 66}" width="300" height="1.5" fill="{BRONZE}" opacity=".8"/>'
            f'<rect x="{cx - 4}" y="{py + 62}" width="8" height="8" transform="rotate(45 {cx} {py + 66})" fill="{BRONZE}"/>')
    rule = f'<g opacity="0">{anim("opacity", "0;0;1;1", keys(0, 5.2 / D, 5.5 / D, 1))}{rule}</g>'
    unroll_t = keys(0, f["big"], f["open"], f["close"], f["shut"], 1)
    clips.append(f'<clipPath id="unroll"><rect x="{px - 10}" width="{pw * 6 + 20}">'
                 + anim("y", f"{cy};{cy};{py - 6};{py - 6};{cy};{cy}", unroll_t)
                 + anim("height", f"0;0;{ph * 6 + 12};{ph * 6 + 12};0;0", unroll_t) + "</rect></clipPath>")
    sig, _ = text("Aryan", px + 500, py + 356, 40, INK, face="italic")
    seal = Canvas(16, 16, 1, 1).ellipse(7, 7, 7, 7, "R").colours()
    mono, _ = text("A", 0, 0, 30, "#e8a3a8", "middle", face="bold")
    sx, sy = px + 70, py + 290
    rod = Canvas(128, 6, 1, 1).line((4, 2.5), (122, 2.5), 1.7, "d").ellipse(2.5, 2.5, 2.5, 2.5, "g").ellipse(123.5, 2.5, 2.5, 2.5, "g")
    rod_svg = crisp(cx - 64 * 6, cy - 18, 6, rects(rod.colours()))
    rods = "".join(f'<g>{anim("", f"0 0;0 0;0 {sgn * (ph * 3 + 4)};0 {sgn * (ph * 3 + 4)};0 0;0 0", unroll_t, "translate")}{rod_svg}</g>'
                   for sgn in (-1, 1))
    content = (f'<g clip-path="url(#unroll)">{crisp(px - 6, py - 6, 6, rects(pc))}{rule}{"".join(lines)}'
               f'<g opacity="0">{anim("opacity", "0;0;1;1", keys(0, f["sig"], f["sig"] + .4 / D, 1))}{sig}{crisp(sx, sy, 5, rects(seal))}'
               f'<g transform="translate({sx + 42} {sy + 52})">{mono}</g></g></g>{rods}')
    # carried under the owl at a quarter size, dropped, full size by T["big"]
    ox, oy, tx, ty = 68, 84, 1000, 128
    carry = [(-160 + ox - cx, 40 + oy - cy), (520 + ox - cx, 60 + oy - cy)]
    drop_t = keys(0, f["drop"], f["big"], 1)
    scroll = (f'<g>{anim("opacity", "1;1;0;0", keys(0, f["shut"], f["gone"], 1))}'
              f'<g>{anim("", f"{carry[0][0]:.0f} {carry[0][1]:.0f};{carry[1][0]:.0f} {carry[1][1]:.0f};0 0;0 0", drop_t, "translate")}'
              f'<g transform="translate({cx} {cy})"><g>{anim("", ".22;.22;1;1", drop_t, "scale")}'
              f'<g transform="translate({-cx} {-cy})">{content}</g></g></g></g></g>')
    flap, flap_css = swap([rects(owl(True)), rects(owl(False))], [0, 1], .45, "ow")
    landed = f["open"]
    flyer = (f'<g>{anim("opacity", "1;1;0;0", keys(0, landed - .002, landed, 1))}'
             f'<g>{anim("", f"-160 40;520 60;{tx} {ty};{tx} {ty}", keys(0, f["drop"], landed, 1), "translate")}{crisp(0, 0, 4, flap)}</g></g>')
    blinks, blink_css = swap([rects(perched_owl(False)), rects(perched_owl(True))], [0] * 12 + [1], 4.0, "po")
    perch = Canvas(40, 6, 1, 1).line((1, 2), (38, 3), 1.4, "d").colours()
    percher = f'<g opacity="0">{anim("opacity", "0;0;1;1;0;0", keys(0, landed - .002, landed, f["shut"], f["gone"], 1))}{crisp(tx + 4, ty + 6, 5, blinks)}</g>'
    candle_f, candle_css = swap([rects({(x + 6, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k, 6).items()}) for k in (1, 2, 3)], [0, 1, 2, 1], .6, "cf")
    candle = Canvas(12, 20, 1, 1).poly([(3, 2), (9, 2), (9, 16), (3, 16)], "W").ellipse(6, 17.5, 5, 1.6, "g")
    body_svg = (f"<defs>{gradients()}{''.join(clips)}"
                f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>'
                f'<radialGradient id="candle"><stop stop-color="{LAMP}" stop-opacity=".45"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient></defs>'
                f'<rect width="{w}" height="{h}" fill="url(#sky)"/>{stars(rng, w, 10, h - 40, 26)}'
                f'<circle cx="150" cy="280" r="120" fill="url(#candle)" style="animation:pulse 1.8s ease-in-out infinite"/>'
                + crisp(120, 260, 5, rects(candle.colours()) + candle_f)
                + crisp(tx - 40, ty + 6 + 29 * 5 - 6, 5, rects(perch))
                + scroll + percher + flyer
                + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>')
    css = flap_css + blink_css + candle_css + "@keyframes pulse{50%{opacity:.6}}@keyframes tw{50%{opacity:.15}}"
    desc = ("An owl flies in carrying a rolled scroll, drops it and lands on a branch; the scroll unrolls and writes itself: "
            + " ".join(s_ for s_, *_ in LETTER[1:]) + " Signed Aryan and sealed in red wax. After a while it rolls shut.")
    return svg(w, h, body_svg, css, "A letter", desc)


def vault():
    rng = random.Random(21)
    w, h = 1200, 460
    floor = 380
    rock = "".join(
        f'<rect x="{x}" y="{y}" width="16" height="16" fill="{rng.choice(("#171a25", "#1b1f2c", "#141721", "#1e2230"))}"/>'
        for y in range(0, floor, 16) for x in range(0, w, 16) if rng.random() < .55)
    # the door: iron with a gold rim and a wheel that turns before the door rolls aside
    dc = Canvas(60, 60, 1, 1).ellipse(29, 29, 29, 29, "g").ellipse(29, 29, 26, 26, "s")
    door = dc.colours()
    for k in range(0, 360, 30):  # rivets
        import math
        door[(round(30 + 23 * math.cos(math.radians(k))), round(30 + 23 * math.sin(math.radians(k))))] = "#e2b54a"
    wheel = Canvas(30, 30, 1, 1).ellipse(14, 14, 13, 13, "g").ellipse(14, 14, 10.5, 10.5, "s")
    for a, b in (((14, 2), (14, 26)), ((2, 14), (26, 14)), ((5.5, 5.5), (22.5, 22.5)), ((5.5, 22.5), (22.5, 5.5))):
        wheel.line(a, b, 1.1, "g")
    wheel.ellipse(14, 14, 3, 3, "g")
    dx, dy, ds = 760, 70, 5
    hole = Canvas(56, 56, 1, 1).ellipse(27, 27, 27, 27, "x")
    gold = Canvas(56, 30, 1, 1)
    for gx, gr in ((14, 12), (28, 17), (42, 13)):
        gold.poly([(gx - gr, 30)] + [(gx + d, 30 - gr * .9 * (1 - abs(d) / gr) ** 1.3) for d in range(-gr, gr + 1, 2)] + [(gx + gr, 30)], "g")
    gc = gold.colours()
    for (x, y), v in list(gc.items()):
        if v == MATS["g"][0] and rng.random() < .12:
            gc[(x, y)] = rng.choice(("#fff6d0", "#a77a22", "#d6304a", "#3fbf7f"))
    inside = (crisp(dx + 10, dy + 10, ds, rects(hole.colours()))
              + f'<circle cx="{dx + 150}" cy="{dy + 160}" r="110" fill="url(#goldglow)"/>'
              + f'<g clip-path="url(#vaulthole)">{crisp(dx + 15, dy + 125, ds, rects(gc))}</g>')
    door_svg = (f'<g style="animation:door 12s ease-in-out infinite">{crisp(dx, dy, ds, rects(door))}'
                f'<g style="transform-box:fill-box;transform-origin:center;animation:wheel 12s ease-in-out infinite">{crisp(dx + 80, dy + 80, ds, rects(wheel.colours()))}</g></g>')
    # rails and the cart, with a small Aryan riding in it
    rails = (f'<rect y="{floor - 6}" width="{w}" height="4" fill="#6d6a72"/><rect y="{floor - 6}" width="{w}" height="1" fill="#8f8c95"/>'
             + "".join(f'<rect x="{x}" y="{floor - 3}" width="22" height="7" fill="#3a2a1c"/>' for x in range(0, w, 40)))
    rider = pose("point", 0, 0, 1.5, crop=(20, 0, 146, 70))
    cart = Canvas(30, 16, 1, 1).poly([(0, 2), (28, 2), (25, 12), (3, 12)], "s")
    cart.ellipse(7, 13, 2.4, 2.4, "K").ellipse(21, 13, 2.4, 2.4, "K")
    cart_c = cart.colours()
    for x in range(1, 29):
        cart_c[(x, 3)] = "#e2b54a"
    ride = f'<g style="animation:ride 12s ease-in-out infinite"><g transform="translate(-6 {floor - 135})">{rider}</g>{crisp(0, floor - 76, 4, rects(cart_c))}</g>'
    # the chained dragon on a ledge, and two torches
    s = 4.2
    wings, wing_css = swap([rects(wing(i)) for i in range(3)], [0, 0, 1, 0, 2, 0], 3.2, "wg")
    tails, tail_css = swap([rects(tail(i)) for i in range(3)], [0, 1, 2, 1], 3.6, "tl")
    ledge_y = 250
    dragon = crisp(40, ledge_y - 45 * s, s, tails + rects(body()) + wings)
    frames = ["", breath(10, 1), breath(24, 2), breath(40, 3), breath(40, 4), breath(36, 5, fade=True)]
    fire, fire_css = swap([rects(f) if f else "" for f in frames], [0] * 20 + [1, 2] + [3, 4] * 6 + [5], 7.0, "br")
    mouth = (40 + (MOUTH[0] + 1) * s, ledge_y - 45 * s + MOUTH[1] * s)
    dragon += f'<g transform="translate({mouth[0]:.0f} {mouth[1]:.0f}) rotate(-8) scale({s})" shape-rendering="crispEdges">{fire}</g>'

    neck = (40 + 61 * s, ledge_y - 45 * s + 19 * s)
    chain = "".join(
        f'<rect x="{neck[0] + (380 - neck[0]) * t:.0f}" y="{neck[1] + (150 - neck[1]) * t + 22 * t * (1 - t):.0f}" '
        f'width="{8 if k % 2 else 4}" height="{4 if k % 2 else 8}" fill="#8f8c95" stroke="{OUTLINE}" stroke-width="1"/>'
        for k, t in enumerate(i / 18 for i in range(19)))
    ledge = f'<rect x="20" y="{ledge_y}" width="380" height="16" fill="#2a2e3e"/><rect x="20" y="{ledge_y}" width="330" height="3" fill="#3d4358"/>'
    torches = ""
    css = wing_css + tail_css + fire_css
    for i, tx in enumerate((620, 1110)):
        fl, fl_css = swap([rects({(x + 6, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k + i, 7).items()}) for k in (1, 2, 3)], [0, 1, 2, 1], .5, f"tf{i}")
        stick = Canvas(12, 14, 1, 1).line((6, 1), (6, 12), 1, "d").poly([(2.5, 0), (9.5, 0), (8, 3), (4, 3)], "s")
        torches += (f'<circle cx="{tx + 33}" cy="150" r="90" fill="url(#torch)" style="animation:pulse 1.6s ease-in-out infinite"/>'
                    + crisp(tx, 120, 5, fl + rects(stick.colours(), 0, 1)))
        css += fl_css
    ring = f'<circle cx="384" cy="150" r="9" fill="none" stroke="#8f8c95" stroke-width="4"/>'
    counts = {int(k): v for k, v in STATS["years"].items()}
    total = sum(counts.values())
    big, bw = text("THE INVENTORY OF COMMITS LIES BELOW", w / 2, 436, 17, "url(#bronze)", "middle", 4.5)
    arrow = "".join(f'<rect x="{w / 2 - 2 + dx_ * 4}" y="{444 + abs(dx_) * -4 + 8}" width="4" height="4" fill="{BRONZE_HI}"/>' for dx_ in (-2, -1, 0, 1, 2))
    label = (f'<rect x="{w / 2 - bw / 2 - 40:.0f}" y="406" width="{bw + 80:.0f}" height="48" fill="#0b0d14" stroke="{BRONZE}" stroke-opacity=".6"/>'
             + big + f'<g style="animation:nudge 1.6s ease-in-out infinite">{arrow}</g>')
    body_svg = (f"<defs>{gradients()}"
                f'<radialGradient id="torch"><stop stop-color="{EMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>'
                f'<clipPath id="vaulthole"><circle cx="{dx + 150}" cy="{dy + 150}" r="132"/></clipPath>'
                f'<radialGradient id="goldglow"><stop stop-color="#ffd05a" stop-opacity=".45"/><stop offset="1" stop-color="#ffd05a" stop-opacity="0"/></radialGradient></defs>'
                f'<rect width="{w}" height="{h}" fill="#10121b"/>{rock}'
                f'<rect y="{floor}" width="{w}" height="{h - floor}" fill="#0b0d14"/>'
                + inside + door_svg + torches + ledge + dragon + ring + chain + rails + ride + label
                + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>')
    css += ("@keyframes pulse{50%{opacity:.6}}@keyframes nudge{50%{transform:translateY(3px)}}"
            "@keyframes wheel{0%,8%{transform:rotate(0)}30%,82%{transform:rotate(360deg)}96%,100%{transform:rotate(0)}}"
            "@keyframes door{0%,30%{transform:translateX(0)}46%,80%{transform:translateX(300px)}94%,100%{transform:translateX(0)}}"
            "@keyframes ride{0%{transform:translateX(-220px)}22%,84%{transform:translateX(420px)}100%{transform:translateX(1300px)}}")
    desc = ("Deep underground, a mine cart carries a small Aryan along the rails to a round vault door; its wheel turns, "
            "the door rolls aside onto heaps of gold, and a chained pale dragon stirs on a ledge between torches.")
    return svg(w, h, body_svg, css, "The vault", desc)


def main():
    OUT.mkdir(exist_ok=True)
    files = {"arrival.svg": arrival(), "letter.svg": letter(), "vault.svg": vault(),
             "plate-vault.svg": plate("I", "THE VAULT"), "plate-classrooms.svg": plate("II", "THE CLASSROOMS"),
             "plate-wands.svg": plate("III", "THE WAND SHOP"), "plate-journey.svg": plate("IV", "THE JOURNEY"),
             "plate-duel.svg": plate("V", "THE DUEL")}
    from wizscenes import build
    files.update(build())
    for name, s in files.items():
        (OUT / name).write_text(s, encoding="utf-8", newline="\n")
        print(f"{name:22} {len(s) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
