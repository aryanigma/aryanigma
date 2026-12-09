"""Wizarding profile, pass 1: the arrival at the castle, the letter, and the vault.

Original pixel art only: no names, crests or likenesses from any film or book.
Run: python scripts/wizarding.py   (writes assets/wiz/*.svg)
"""

import random

from build_profile import (ASSETS, BRONZE, BRONZE_HI, EMBER, MUTED, NIGHT, NIGHT2, PALE, gradients, plate, snow,
                           sparkle, svg, text)
from pixel import MATS, OUTLINE, Canvas, rects, swap
from sprites import WARM_FIRE, body, flame, tail, wing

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
    "Y": ("#d9c8a8", "#efe2c6", "#b09f80"),  # owl face
    "P": ("#e6d9bb", "#f5ecd5", "#c4b48d"),  # parchment
    "R": ("#9b2230", "#c4384a", "#6a1520"),  # wax
})
LAMP = "#ffd05a"
INK = "#3b2a1c"


def crisp(x, y, s, inner):
    return f'<g transform="translate({x} {y}) scale({s})" shape-rendering="crispEdges">{inner}</g>'


# ------------------------------------------------------------------ sprites

def aryan(blink=False, wand=True):
    """Aryan from the photos: middle-parted dark hair to the jaw, moustache, white collar and dark tie under a
    maroon sweater, long charcoal overcoat, grey trousers; one hand in a pocket, the other raising a wand."""
    c = Canvas(26, 42, 1, 1)
    c.line((9, 33), (9, 38), 1.1, "t").line((13, 33), (13, 38), 1.1, "t")
    c.ellipse(8.6, 38.6, 1.9, .9, "K").ellipse(13.6, 38.6, 1.9, .9, "K")
    c.poly([(5.5, 14), (16.5, 14), (18, 34.5), (4, 34.5)], "o")  # coat
    c.poly([(9, 13.5), (13, 13.5), (12.4, 26), (9.6, 26)], "v")  # sweater in the open coat
    c.poly([(9.6, 26), (12.4, 26), (12.6, 34.5), (9.4, 34.5)], "t")
    c.line((6, 15), (4.8, 25), 1.3, "o")  # arm into the pocket
    if wand:
        c.line((16, 15), (19, 21), 1.3, "o").ellipse(19.6, 21.6, 1.1, 1.1, "p").line((19.8, 21), (22.4, 13.5), .45, "d")
    else:
        c.line((16, 15), (17.2, 25), 1.3, "o").ellipse(17.4, 25.6, 1, 1, "p")
    c.line((11, 10.5), (11, 13.5), 1, "p")  # neck
    c.ellipse(11, 6.6, 4.7, 4.9, "h")  # hair mass
    c.poly([(7.9, 6), (14.1, 6), (14.1, 9.6), (12.4, 11.7), (9.6, 11.7), (7.9, 9.6)], "p")  # face
    c.poly([(7.4, 5.2), (10.8, 4.3), (8.2, 8.2)], "h").poly([(11.2, 4.3), (14.6, 5.2), (13.8, 8.2)], "h")  # middle part
    c.line((7.2, 6), (7.4, 11), .9, "h").line((14.8, 6), (14.6, 11), .9, "h")
    col = c.colours()
    for x, y in ((10, 14), (11, 15), (13, 14), (12, 15)):
        col[(x, y)] = "#ece7dd"  # collar points
    for y in range(15, 20):
        col[(12, y)] = "#1a1a1e"  # tie
    for x in (10, 14):
        col[(x, 8)] = "#2a1d18"  # brows
        col[(x, 9)] = "#c99470" if blink else "#140e0c"
    for x in (11, 12, 13):
        col[(x, 11)] = "#2a1d18"  # moustache
    for y in (19, 23, 27):
        col[(17, y)] = "#0f0f12"  # coat buttons
    return col


WAND_TIP = (24, 15)  # cell of the wand's tip in aryan()


def owl(up):
    c = Canvas(20, 14, 1, 1)
    c.ellipse(9, 7, 4, 3.4, "O").ellipse(13.4, 5.4, 2.6, 2.4, "O")
    if up:
        c.poly([(6, 6), (9, 0), (11, 5)], "O").poly([(8, 6), (3, 1), (5, 6.5)], "O")
    else:
        c.poly([(6, 7), (10, 12), (11, 7)], "O").poly([(7, 7), (2, 11), (4, 7)], "O")
    c.poly([(5.5, 6), (1, 7.5), (5.5, 8.5)], "O")
    col = c.colours()
    col[(15, 6)] = "#ffd05a"
    col[(16, 6)] = OUTLINE
    return col


def perched_owl(blink):
    c = Canvas(14, 18, 1, 1)
    c.ellipse(6, 11, 4.6, 5.4, "O").ellipse(6, 5, 4.2, 3.8, "O")
    c.poly([(2.2, 2.6), (2.8, -.6), (4.6, 2)], "O").poly([(9.8, 2.6), (9.2, -.6), (7.4, 2)], "O")
    c.ellipse(6, 5.4, 3.2, 2.6, "Y").ellipse(6, 12, 2.8, 3.6, "Y")
    c.line((4.6, 16.2), (4.6, 17.2), .5, "w").line((7.4, 16.2), (7.4, 17.2), .5, "w")
    col = c.colours()
    for x in (5, 8):
        col[(x, 6)] = "#b09f80" if blink else "#ffb43a"
        col[(x, 7)] = "#b09f80" if blink else "#140e0c"
    col[(6, 7)] = col[(7, 7)] = "#c79a3c"
    for x, y in ((6, 11), (8, 12), (5, 13), (7, 14)):
        col[(x, y)] = "#8a6a4a"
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
        for i, (x, y, d, k) in enumerate(((360, 14, 18, 2), (470, 58, 22, 9), (330, 84, 20, 14))))
    me, me_css = swap([rects(aryan()), rects(aryan(blink=True))], [0] * 14 + [1], 5.0, "me")
    mx, my, ms = 96, h - 42 * 5 - 6, 5
    tip = (mx + (WAND_TIP[0] + .5) * ms, my + (WAND_TIP[1] + .5) * ms)
    motes = "".join(
        f'<rect x="{tip[0] + rng.uniform(-6, 6):.0f}" y="{tip[1]:.0f}" width="3" height="3" fill="#fff3c4" '
        f'style="animation:mote {rng.uniform(2.2, 3.6):.1f}s linear {-rng.uniform(0, 3):.1f}s infinite"/>'
        for _ in range(7))
    title, tw = text("ARYAN ALI KHAN", 64, 94, 50, PALE, tracking=7)
    sub, _ = text("SYSTEMS THAT KEEP RUNNING AFTER DARK", 64, 150, 15, MUTED, tracking=3.2)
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
<circle cx="{tip[0]}" cy="{tip[1]}" r="44" fill="url(#wandglow)" style="animation:pulse 2.4s ease-in-out infinite"/>
{crisp(mx, my, ms, me)}{motes}
{title}<rect x="64" y="116" width="{tw:.0f}" height="2" fill="url(#bronze)"/>{sparkle(round(64 + tw / 2), 117, 6, BRONZE_HI)}
{sub}
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>"""
    css = (owl_css + me_css + "@keyframes tw{50%{opacity:.15}}"
           "@keyframes shim{0%,100%{opacity:0}50%{opacity:.35}}"
           "@keyframes fly{from{transform:translateX(-80px)}to{transform:translateX(1280px)}}"
           "@keyframes pulse{50%{opacity:.55}}"
           "@keyframes mote{from{transform:translateY(0);opacity:1}to{transform:translateY(-60px);opacity:0}}"
           "@keyframes flick0{0%{opacity:1}40%{opacity:.55}55%{opacity:1}}"
           "@keyframes flick1{0%{opacity:.7}30%{opacity:1}80%{opacity:.6}}"
           "@keyframes flick2{0%{opacity:1}65%{opacity:.4}75%{opacity:1}}"
           + "".join(f"@keyframes row{i}{{to{{transform:translateX({d}px)}}}}" for i, d in enumerate((120, -90, 150))))
    desc = ("Aryan Ali Khan: systems that keep running after dark. A pixel Aryan in a long coat stands on the shore "
            "of a night lake with a glowing wand, lantern boats cross toward a lit castle on a cliff, and an owl flies past the moon.")
    return svg(w, h, body_svg, css, "Aryan Ali Khan", desc)


LETTER = (
    ("To whoever opens this,", "italic", 26),
    ("I study computer science at FAST, since 2024,", "text", 20),
    ("and build for clients at Trinity Byte, since 2025.", "text", 20),
    ("In 2026 I placed first in Pakistan in a national essay competition.", "text", 20),
    ("Mostly, I write systems that keep running after dark.", "text", 20),
)


def letter():
    w, h = 1200, 470
    pw, ph = 118, 66  # parchment, in 6px cells
    px, py = (w - pw * 6) / 2, 40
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
    lines, clips = [], []
    y = py + 74
    for i, (s, face, size) in enumerate(LETTER):
        d, lw = text(s, px + 60, y, size, INK, face=face)
        start, dur = .6 + i * 1.5, 1.4
        clips.append(f'<clipPath id="ink{i}"><rect x="{px + 50}" y="{y - size - 8}" height="{size + 20}" width="0">'
                     f'<animate attributeName="width" values="0;0;{lw + 24:.0f};{lw + 24:.0f};0" '
                     f'keyTimes="0;{start / 14:.3f};{(start + dur) / 14:.3f};.94;1" dur="14s" repeatCount="indefinite"/></rect></clipPath>')
        lines.append(f'<g clip-path="url(#ink{i})">{d}</g>')
        y += 56 if i == 0 else 44
    sig, sw = text("Aryan", px + pw * 6 - 330, py + ph * 6 - 52, 40, INK, face="italic")
    seal = Canvas(16, 16, 1, 1).ellipse(7, 7, 7, 7, "R")
    sc = seal.colours()
    mono, _ = text("A", 0, 0, 30, "#e8a3a8", "middle", face="bold")
    birds, bird_css = swap([rects(perched_owl(False)), rects(perched_owl(True))], [0] * 12 + [1], 4.0, "po")
    candle_f, candle_css = swap([rects({(x + 6, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k, 6).items()}) for k in (1, 2, 3)], [0, 1, 2, 1], .6, "cf")
    candle = Canvas(12, 20, 1, 1).poly([(3, 2), (9, 2), (9, 16), (3, 16)], "W").ellipse(6, 17.5, 5, 1.6, "g")
    sx, sy = px + pw * 6 - 120, py + ph * 6 - 140
    body_svg = (f"<defs>{gradients()}{''.join(clips)}"
                f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>'
                f'<radialGradient id="candle"><stop stop-color="{LAMP}" stop-opacity=".45"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient></defs>'
                f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
                f'<ellipse cx="{w / 2}" cy="{py + ph * 6 + 18}" rx="380" ry="14" fill="#07090f" opacity=".7"/>'
                + crisp(px - 6, py - 6, 6, rects(pc))
                + "".join(lines)
                + f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.53;.6;.94;1" dur="14s" repeatCount="indefinite"/>{sig}</g>'
                + crisp(sx, sy, 5, rects(sc))
                + f'<g transform="translate({sx + 42} {sy + 52})">{mono}</g>'
                + f'<circle cx="1050" cy="250" r="120" fill="url(#candle)" style="animation:pulse 1.8s ease-in-out infinite"/>'
                + crisp(1020, 230, 5, rects(candle.colours()) + candle_f)
                + crisp(70, 120, 8, birds)
                + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>')
    css = bird_css + candle_css + "@keyframes pulse{50%{opacity:.6}}"
    desc = " ".join(s for s, _, _ in LETTER) + " Signed Aryan, sealed in red wax, with an owl and a candle beside it."
    return svg(w, h, body_svg, css, "A letter", desc)


def vault():
    rng = random.Random(21)
    w, h = 1200, 460
    floor = 392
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
              + crisp(dx + 15, dy + 125, ds, rects(gc)))
    door_svg = (f'<g style="animation:door 12s ease-in-out infinite">{crisp(dx, dy, ds, rects(door))}'
                f'<g style="transform-box:fill-box;transform-origin:center;animation:wheel 12s ease-in-out infinite">{crisp(dx + 80, dy + 80, ds, rects(wheel.colours()))}</g></g>')
    # rails and the cart, with a small Aryan riding in it
    rails = (f'<rect y="{floor - 6}" width="{w}" height="4" fill="#6d6a72"/><rect y="{floor - 6}" width="{w}" height="1" fill="#8f8c95"/>'
             + "".join(f'<rect x="{x}" y="{floor - 3}" width="22" height="7" fill="#3a2a1c"/>' for x in range(0, w, 40)))
    rider = {k: v for k, v in aryan(wand=False).items() if k[1] <= 17}
    cart = Canvas(30, 16, 1, 1).poly([(0, 2), (28, 2), (25, 12), (3, 12)], "s")
    cart.ellipse(7, 13, 2.4, 2.4, "K").ellipse(21, 13, 2.4, 2.4, "K")
    cart_c = cart.colours()
    for x in range(1, 29):
        cart_c[(x, 3)] = "#e2b54a"
    ride = f'<g style="animation:ride 12s ease-in-out infinite">{crisp(0, floor - 98, 4, rects({(x + 3, y - 7): c for (x, y), c in rider.items()}) + rects(cart_c, 0, 9))}</g>'
    # the chained dragon on a ledge, and two torches
    s = 4.2
    wings, wing_css = swap([rects(wing(i)) for i in range(3)], [0, 0, 1, 0, 2, 0], 3.2, "wg")
    tails, tail_css = swap([rects(tail(i)) for i in range(3)], [0, 1, 2, 1], 3.6, "tl")
    ledge_y = 250
    dragon = crisp(40, ledge_y - 45 * s, s, tails + rects(body()) + wings)
    neck = (40 + 61 * s, ledge_y - 45 * s + 19 * s)
    chain = "".join(
        f'<rect x="{neck[0] + (380 - neck[0]) * t:.0f}" y="{neck[1] + (150 - neck[1]) * t + 22 * t * (1 - t):.0f}" '
        f'width="{8 if k % 2 else 4}" height="{4 if k % 2 else 8}" fill="#8f8c95" stroke="{OUTLINE}" stroke-width="1"/>'
        for k, t in enumerate(i / 18 for i in range(19)))
    ledge = f'<rect x="20" y="{ledge_y}" width="380" height="16" fill="#2a2e3e"/><rect x="20" y="{ledge_y}" width="330" height="3" fill="#3d4358"/>'
    torches = ""
    css = wing_css + tail_css
    for i, tx in enumerate((620, 1110)):
        fl, fl_css = swap([rects({(x + 6, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k + i, 7).items()}) for k in (1, 2, 3)], [0, 1, 2, 1], .5, f"tf{i}")
        stick = Canvas(12, 14, 1, 1).line((6, 1), (6, 12), 1, "d").poly([(2.5, 0), (9.5, 0), (8, 3), (4, 3)], "s")
        torches += (f'<circle cx="{tx + 33}" cy="150" r="90" fill="url(#torch)" style="animation:pulse 1.6s ease-in-out infinite"/>'
                    + crisp(tx, 120, 5, fl + rects(stick.colours(), 0, 1)))
        css += fl_css
    ring = f'<circle cx="384" cy="150" r="9" fill="none" stroke="#8f8c95" stroke-width="4"/>'
    label, lw = text("EVERY BRANCH  ·  EVERY REPOSITORY  ·  PUBLIC AND PRIVATE", w / 2 + 120, 440, 13, MUTED, "middle", 3)
    body_svg = (f"<defs>{gradients()}"
                f'<radialGradient id="torch"><stop stop-color="{EMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>'
                f'<radialGradient id="goldglow"><stop stop-color="#ffd05a" stop-opacity=".45"/><stop offset="1" stop-color="#ffd05a" stop-opacity="0"/></radialGradient></defs>'
                f'<rect width="{w}" height="{h}" fill="#10121b"/>{rock}'
                f'<rect y="{floor}" width="{w}" height="{h - floor}" fill="#0b0d14"/>'
                + inside + door_svg + torches + ledge + dragon + ring + chain + rails + ride + label
                + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>')
    css += ("@keyframes pulse{50%{opacity:.6}}"
            "@keyframes wheel{0%,8%{transform:rotate(0)}30%,82%{transform:rotate(360deg)}96%,100%{transform:rotate(0)}}"
            "@keyframes door{0%,30%{transform:translateX(0)}46%,80%{transform:translateX(300px)}94%,100%{transform:translateX(0)}}"
            "@keyframes ride{0%{transform:translateX(-160px)}28%,84%{transform:translateX(560px)}100%{transform:translateX(1260px)}}")
    desc = ("Deep underground, a mine cart carries a small Aryan along the rails to a round vault door; its wheel turns, "
            "the door rolls aside onto heaps of gold, and a chained pale dragon stirs on a ledge between torches.")
    return svg(w, h, body_svg, css, "The vault", desc)


def main():
    OUT.mkdir(exist_ok=True)
    files = {"arrival.svg": arrival(), "letter.svg": letter(), "vault.svg": vault(),
             "plate-vault.svg": plate("I", "THE VAULT"), "plate-classrooms.svg": plate("II", "THE CLASSROOMS"),
             "plate-wands.svg": plate("III", "THE WAND SHOP")}
    for name, s in files.items():
        (OUT / name).write_text(s, encoding="utf-8", newline="\n")
        print(f"{name:22} {len(s) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
