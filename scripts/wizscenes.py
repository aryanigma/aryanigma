"""Wizarding profile, passes 2 and 3: classrooms, the wand shop, hourglasses, the train, the duel, the great hall."""

import base64
import json
import math
import random
from pathlib import Path

from build_profile import BRONZE, BRONZE_HI, EMBER, MUTED, NIGHT, NIGHT2, PALE, gradients, sparkle, svg, text
from pixel import MATS, OUTLINE, Canvas, rects, swap
from sprites import WARM_FIRE, flame
from wizarding import LAMP, STATS, crisp, pose, stars, tip_at

MATS.update({
    "G": ("#3fae5f", "#7be08f", "#267a3f"),  # potion
    "z": ("#15121a", "#27222f", "#0b090e"),  # the dark lord's robes
    "X": ("#d6dbd4", "#f0f2ec", "#a7b0a8"),  # his pale skin
    "B": ("#2f3a5c", "#435080", "#1f2740"),  # navy paint
    "M": ("#2f5a3c", "#3f7a52", "#1f3d29"),  # green paint
})
FRAME = f'<rect x=".5" y=".5" width="{{w}}" height="{{h}}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>'


def frame(w, h):
    return FRAME.format(w=w - 1, h=h - 1)


def sky(w, h, top=NIGHT, bottom=NIGHT2):
    return (f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>',
            f'<rect width="{w}" height="{h}" fill="url(#sky)"/>')


def fire(seed, height, cls, ox=6):
    frames = [rects({(x + ox, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], seed + k, height).items()}) for k in (1, 2, 3)]
    return swap(frames, [0, 1, 2, 1], .5, cls)


# ------------------------------------------------------------------ classrooms (project cards)

def clocks(f):
    """Three clocks that may only move in turn: after frame f, clock i has moved once per turn it has had."""
    c = Canvas(40, 30)
    for x in (7, 20, 33):
        c.ellipse(x, 15, 6.5, 6.5, "g").ellipse(x, 15, 5.2, 5.2, "P")
    col = c.colours()
    for i, x in enumerate((7, 20, 33)):
        cx, cy = x - .5, 14.5
        for k in range(4):  # ticks at 12, 3, 6, 9
            a = k * math.pi / 2
            col[(round(cx + 4.4 * math.cos(a)), round(cy + 4.4 * math.sin(a)))] = "#8a6a24"
        turns = len([j for j in range(f + 1) if j % 3 == i])
        a = math.radians(turns * 90 - 90)
        for r in (0, 1, 2, 3):
            col[(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)))] = "#2a1d18"
        if f % 3 == i:  # whose turn it is: the rim lights up
            for (px, py), v in list(col.items()):
                if abs(math.hypot(px + .5 - x, py + .5 - 15) - 6) < .8 and v not in (OUTLINE,):
                    col[(px, py)] = "#8ff3ff"
    return col


def cauldron(f):
    """Ingredients dissolve into the brew; one vial waits apart, glowing, for a person to decide."""
    rng = random.Random(f)
    c = Canvas(40, 30)
    c.line((14, 26), (13, 29), .8, "s").line((26, 26), (27, 29), .8, "s")
    c.ellipse(20, 20, 10, 7.5, "s").ellipse(20, 13, 10.5, 2.4, "s").ellipse(20, 13, 8.8, 1.5, "G")
    for x, fill in ((3.5, "G"), (36.5, "c")):
        c.poly([(x - 2, 18), (x + 2, 18), (x + 2.5, 26), (x - 2.5, 26)], "i").poly([(x - 2, 21), (x + 2, 21), (x + 2.5, 26), (x - 2.5, 26)], fill)
        c.line((x, 15), (x, 18), .9, "i")
    col = c.colours()
    for _ in range(3):
        bx, by = rng.randint(14, 26), rng.randint(5, 11)
        col[(bx, by)] = "#7be08f"
    if f % 2:
        for p in ((36, 13), (35, 14), (38, 14), (37, 12)):
            col[p] = "#ffe39a"
    return col


ROUTE = [(3, 23), (8, 23), (13, 23), (18, 23), (20, 19), (20, 15), (25, 15), (30, 15), (30, 11), (30, 7), (35, 7)]


def enchanted_map(f):
    """Footprints walk a route; a corridor closes ahead of them and they turn down another."""
    c = Canvas(40, 30)
    c.poly([(1, 3), (39, 2), (38, 28), (2, 27)], "P")
    col = c.colours()
    for y in (7, 15, 23):
        for x in range(4, 37):
            col[(x, y)] = "#c4b48d"
    for x in (10, 20, 30):
        for y in range(7, 24):
            col[(x, y)] = "#c4b48d"
    for p in ((19, 10), (21, 10), (20, 11), (19, 12), (21, 12)):  # the closed corridor
        col[p] = "#c4384a"
    for k in range(max(0, f - 3), f + 1):
        x, y = ROUTE[k]
        col[(x, y - (k % 2))] = "#2a1d18"
        col[(x + 1, y - (k % 2))] = "#2a1d18"
    return col


CLASSES = (
    ("chronorift", "CHRONORIFT", "THE CLASS OF TIME", ["A turn-based RPG run as", "three processes that share", "memory and wait their turn."],
     "C++  ·  LINUX  ·  IPC", [clocks(f) for f in range(12)], 6.0),
    ("aval", "AVAL SYSTEMS", "THE CLASS OF POTIONS", ["Reconciliation that matches", "the sure things, weighs the", "rest, and asks a person."],
     "JAVA  ·  PGVECTOR  ·  OLLAMA", [cauldron(f) for f in range(6)], 2.4),
    ("citymind", "CITYMIND", "THE CLASS OF MAPS", ["A city that plans its routes", "and plans them again when", "a street closes."],
     "PYTHON  ·  D* LITE  ·  PIXIJS", [enchanted_map(f) for f in range(len(ROUTE))], 5.5),
)


def classroom(key, name, subject, lines, tags, frames, dur):
    w, h = 400, 540
    icon, css = swap([rects(f) for f in frames], list(range(len(frames))), dur, key[:2])
    sub, _ = text(subject, w / 2, 300, 12, BRONZE, "middle", 3)
    title, tw = text(name, w / 2, 340, 24, PALE, "middle", 5)
    body = "".join(text(l, w / 2, 392 + i * 27, 18, MUTED, "middle", 0, "italic")[0] for i, l in enumerate(lines))
    tag, _ = text(tags, w / 2, 500, 12, BRONZE, "middle", 2.5)
    defs, bg = sky(w, h)
    out = (f"<defs>{gradients()}{defs}"
           f'<radialGradient id="lamp"><stop stop-color="{LAMP}" stop-opacity=".18"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient></defs>'
           f'{bg}<circle cx="{w / 2}" cy="150" r="170" fill="url(#lamp)"/>'
           f'<ellipse cx="{w / 2}" cy="262" rx="130" ry="10" fill="#07090f" opacity=".6"/>'
           + crisp(40, 30, 8, icon) + sub + title
           + f'<rect x="{w / 2 - tw / 2:.0f}" y="354" width="{tw:.0f}" height="1.5" fill="url(#bronze)" opacity=".7"/>'
           + body + tag + frame(w, h))
    return svg(w, h, out, css, name.title(), f"{name.title()}, {subject.lower()}: {' '.join(lines)} Built with {tags.title()}.")


# ------------------------------------------------------------------ the wand shop (the stack)

STACK = ("C++", "PYTHON", "JAVA", "LINUX", "REACT", "VITE", "PIXIJS",
         "FASTAPI", "FLASK", "SOCKET.IO", "POSTGRESQL", "PGVECTOR", "SUPABASE", "OLLAMA")
DULL = ("#3a2a1c", "#46321f", "#2f2418", "#4a2a26", "#2a2f2a", "#2c2a36", "#52402a", "#3d2a2a")


def wand_shop():
    """Floor-to-ceiling walls of narrow wand boxes, a ladder, a lamp, a counter; the labelled boxes are the tools."""
    rng = random.Random(9)
    w, h = 1200, 470
    bw, bh = 54, 20
    wall = []
    for row, y in enumerate(range(18, 352, bh + 2)):
        x = -(row % 2) * bw // 2
        while x < w:
            width = bw + rng.choice((-6, 0, 0, 6))
            depth = rng.random()
            c = rng.choice(DULL)
            wall.append(f'<rect x="{x}" y="{y}" width="{width - 2}" height="{bh}" fill="{c}"/>'
                        f'<rect x="{x}" y="{y}" width="{width - 2}" height="2" fill="#ffffff" opacity=".06"/>'
                        f'<rect x="{x + 4}" y="{y + 6}" width="{max(width - 14, 6)}" height="8" fill="#cbbf9f" opacity="{.25 + .25 * depth:.2f}"/>')
            x += width
    slots = [(1, 2), (3, 9), (5, 4), (7, 12), (9, 1), (11, 7), (13, 14), (2, 16), (4, 20), (6, 17), (8, 6), (10, 18), (12, 10), (14, 3)]
    picked, lit = [], []
    step, n = 1.8, len(STACK)
    cycle = step * n
    for i, (name, (row, col)) in enumerate(zip(STACK, slots)):
        x, y = 30 + col * 54, 18 + row * (bh + 2) - 3
        lw = 120
        label, _ = text(name, x + lw / 2 + 4, y + 18, 13 if len(name) < 9 else 11, "#2a1d18", "middle", 1.2)
        box = (f'<rect x="{x - 3}" y="{y + 3}" width="{lw + 6}" height="{bh + 6}" fill="#000" opacity=".45"/>'
               f'<rect x="{x}" y="{y}" width="{lw}" height="{bh + 6}" fill="{BOX_TONE[i % 4]}"/>'
               f'<rect x="{x}" y="{y}" width="{lw}" height="3" fill="#ffffff" opacity=".12"/>'
               f'<rect x="{x + 8}" y="{y + 5}" width="{lw - 16}" height="{bh - 4}" fill="#e9dcbc"/>{label}'
               f'<rect x="{x}" y="{y}" width="{lw}" height="{bh + 6}" fill="none" stroke="{OUTLINE}" stroke-width="2"/>')
        delay = -cycle + i * step
        picked.append(f'<g style="animation:slide {cycle}s ease-in-out {delay:.1f}s infinite">{box}</g>')
        sparks = "".join(sparkle(round(x + lw / 2 + rng.uniform(-50, 50)), round(y - 24 + rng.uniform(-22, 12)), rng.choice((4, 6, 8)), "#ffe39a")
                         for _ in range(6))
        lit.append(f'<g opacity="0" style="animation:pick {cycle}s ease-in-out {delay:.1f}s infinite">'
                   f'<ellipse cx="{x + lw / 2}" cy="{y + bh / 2}" rx="110" ry="46" fill="url(#glow)"/>'
                   f'<g transform="rotate(-18 {x + lw / 2} {y})"><rect x="{x + lw / 2 - 30}" y="{y - 14}" width="62" height="5" fill="#7a5230"/>'
                   f'<rect x="{x + lw / 2 + 26}" y="{y - 14}" width="6" height="5" fill="#fff3c4"/></g>{sparks}</g>')
    ladder = (f'<g transform="rotate(12 1080 360)"><rect x="1040" y="40" width="8" height="330" fill="#6e4a2a"/>'
              f'<rect x="1100" y="40" width="8" height="330" fill="#6e4a2a"/>'
              + "".join(f'<rect x="1040" y="{y}" width="68" height="6" fill="#8a5e36"/>' for y in range(60, 370, 34)) + "</g>")
    counter = (f'<rect y="356" width="{w}" height="{h - 356}" fill="#2a1c12"/><rect y="356" width="{w}" height="10" fill="#5a3a22"/>'
               f'<rect y="356" width="{w}" height="3" fill="#8a5e36"/>'
               f'<rect x="470" y="372" width="260" height="44" fill="#6b1f29"/><rect x="480" y="380" width="240" height="28" fill="#3a0f16"/>'
               f'<rect x="500" y="390" width="200" height="6" fill="#7a5230"/><rect x="690" y="390" width="10" height="6" fill="#fff3c4"/>'
               f'<rect x="740" y="380" width="150" height="34" fill="#46321f"/><rect x="748" y="386" width="134" height="22" fill="#e9dcbc"/>'
               + text("EST. 2022", 815, 402, 12, "#2a1d18", "middle", 2)[0])
    dust = "".join(f'<rect x="{rng.randrange(20, w - 20)}" y="{rng.randrange(20, 350)}" width="2" height="2" fill="#f3e3b0" '
                   f'style="animation:drift {rng.uniform(6, 12):.1f}s ease-in-out {-rng.uniform(0, 12):.1f}s infinite alternate"/>' for _ in range(50))
    out = (f"<defs>{gradients()}"
           f'<radialGradient id="glow"><stop stop-color="{LAMP}" stop-opacity=".6"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>'
           f'<radialGradient id="lampshade" cx=".2" cy="0" r="1"><stop stop-color="#ffcf7a" stop-opacity=".28"/><stop offset=".6" stop-color="#ffcf7a" stop-opacity=".05"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="shade" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".55"/><stop offset=".25" stop-color="#000" stop-opacity="0"/><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient></defs>'
           f'<rect width="{w}" height="{h}" fill="#140e0a"/>{"".join(wall)}'
           f'<rect width="{w}" height="352" fill="url(#shade)"/>'
           + "".join(lit) + "".join(picked) + ladder + counter
           + f'<rect width="{w}" height="{h}" fill="url(#lampshade)"/>'
           + f'<rect x="230" y="0" width="3" height="40" fill="#2a2a2a"/><path d="M212 40h40l-8 14h-24z" fill="#6d6a72"/><rect x="226" y="54" width="12" height="6" fill="#ffd05a"/>'
           + dust + frame(w, h))
    css = ("@keyframes pick{0%,1%{opacity:0}2.5%,6%{opacity:1}7.5%,100%{opacity:0}}"
           "@keyframes slide{0%,1%{transform:translate(0,0)}2.5%,6%{transform:translate(-10px,4px)}7.5%,100%{transform:translate(0,0)}}"
           "@keyframes drift{to{transform:translate(18px,-22px)}}")
    return svg(w, h, out, css, "The wand shop", "A dusty shop with walls of narrow wand boxes, a ladder and a lamp. The labelled boxes are tools: "
               + ", ".join(s.title() for s in STACK) + ". One at a time slides out and its wand rises with sparks.")


BOX_TONE = ("#6b1f29", "#2f3a5c", "#2f5a3c", "#5a3a22")


# ------------------------------------------------------------------ hourglasses (runs and recent work)

GEMS = (("#d6304a", "#ff6d82"), ("#3fbf7f", "#86f0b6"), ("#4aa3ff", "#9fd0ff"), ("#e2b54a", "#ffe39a"))


def empty_glass():
    c = Canvas(18, 38, 1, 1)
    c.poly([(2, 3), (14, 3), (8.6, 17.5), (7.4, 17.5)], "i").poly([(7.4, 18.5), (8.6, 18.5), (14, 33), (2, 33)], "i")
    c.ellipse(8, 2, 8, 1.6, "d").ellipse(8, 34, 8, 1.6, "d").line((0.5, 2), (0.5, 34), .8, "d").line((15.5, 2), (15.5, 34), .8, "d")
    return c.colours()


def glass(fill, gem):
    """A tall hourglass, `fill` (0-1) of its gems already fallen."""
    col = empty_glass()
    base, hi = gem
    top_rows, bottom_rows = range(5, 17), range(19, 34)
    keep_top = round(len(top_rows) * (1 - fill))
    fill_bottom = round(len(bottom_rows) * fill)
    for k, y in enumerate(top_rows):
        if k >= len(top_rows) - keep_top:
            for x in range(17):
                if col.get((x + 1, y + 1)) == MATS["i"][0]:
                    col[(x + 1, y + 1)] = base if (x + y) % 4 else hi
    for k, y in enumerate(reversed(bottom_rows)):
        if k < fill_bottom:
            for x in range(17):
                if col.get((x + 1, y + 1)) in (MATS["i"][0], MATS["i"][2]):
                    col[(x + 1, y + 1)] = base if (x + y) % 4 else hi
    return col


def hourglasses():
    w, h = 1200, 380
    facts = ((STATS["longest"], "DAYS", "LONGEST RUN"), (STATS["current"], "DAYS", "CURRENT RUN"),
             (STATS["month"], "COMMITS", "THIS MONTH"), (STATS["week"], "COMMITS", "THIS WEEK"))
    tops = (30, 30, max(STATS["month"], 1), max(STATS["month"], 1))
    out, css = [], ""
    for i, ((n, unit, label), top, gem) in enumerate(zip(facts, tops, GEMS)):
        cx = 150 + i * 300
        x, y, s = cx - 9 * 5, 24, 5
        level = min(n / top, 1)
        dur = 9 + i * .7  # each glass on its own clock, so they never move in step
        # pour (8 slots), hold (8), rewind like a time-turner (4), rest (2): 22 equal slots
        order = list(range(8)) + [7] * 8 + [7, 5, 3, 1] + [0, 0]
        empty = empty_glass()
        gems = [{p: c for p, c in glass(level * k / 7, gem).items() if empty.get(p) != c} for k in range(8)]
        frames, frames_css = swap([rects(g) for g in gems], order, dur, f"hg{i}")
        frames = rects(empty) + frames  # the glass drawn once; only the gems change
        css += frames_css + (f"@keyframes stream{i}{{0%{{opacity:.85}}{8 / 22 * 100:.1f}%,100%{{opacity:0}}}}"
                             f"@keyframes rewind{i}{{0%,{16 / 22 * 100:.1f}%{{opacity:0}}{17 / 22 * 100:.1f}%{{opacity:1}}{20 / 22 * 100:.1f}%,100%{{opacity:0}}}}")
        out.append(f'<ellipse cx="{cx}" cy="{y + 36 * s}" rx="70" ry="8" fill="#07090f" opacity=".7"/>' + crisp(x, y, s, frames))
        out.append(f'<rect x="{cx - 2}" y="{y + 18.5 * s}" width="4" height="{15 * s * (1 - level) + 4:.0f}" fill="{gem[1]}" opacity="0" '
                   f'style="animation:stream{i} {dur}s step-end infinite"/>')
        out.append(f'<g opacity="0" style="animation:rewind{i} {dur}s linear infinite">'
                   f'<circle cx="{cx}" cy="{y + 18 * s}" r="70" fill="url(#turn)"/>'
                   + sparkle(cx - 30, y + 8 * s, 6, BRONZE_HI) + sparkle(cx + 28, y + 26 * s, 5, BRONZE_HI) + sparkle(cx + 4, y + 2 * s, 4, PALE) + '</g>')
        out.append(text(str(n), cx, 290, 44, "url(#bronze)", "middle", 2, "bold")[0])
        out.append(text(unit, cx, 316, 13, MUTED, "middle", 3, "italic")[0])
        out.append(text(label, cx, 352, 13, PALE, "middle", 3.5)[0])
    defs, bg = sky(w, h)
    defs += '<radialGradient id="turn"><stop stop-color="#ffe27a" stop-opacity=".35"/><stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
    body = f"<defs>{gradients()}{defs}</defs>{bg}{''.join(out)}{frame(w, h)}"
    desc = ", ".join(f"{label.lower()}: {n} {unit.lower()}" for n, unit, label in facts)
    return svg(w, h, body, css, "Hourglasses", desc[0].upper() + desc[1:] + ".")


# ------------------------------------------------------------------ the train (a timeline)

MILESTONES = (("2022", "JOINED GITHUB"), ("2024", "FAST · COMPUTER SCIENCE"), ("2026", "TRINITY BYTE"))


def engine(f):
    c = Canvas(48, 30, 1, 1)
    c.poly([(2, 8), (16, 8), (16, 24), (2, 24)], "c").poly([(0, 5), (18, 5), (18, 8), (0, 8)], "K")
    c.ellipse(30, 16, 15, 7, "c").poly([(16, 12), (44, 12), (44, 24), (16, 24)], "c")
    c.poly([(36, 1), (42, 1), (41, 9), (37, 9)], "K").poly([(44, 18), (47, 24), (44, 24)], "s")
    for x in (8, 22, 36):
        c.ellipse(x, 25, 4.4, 4.4, "K")
    col = c.colours()
    for x in range(4, 15):
        for y in (11, 12, 13):
            col[(x, y)] = LAMP
    for x in range(16, 45):
        col[(x, 21)] = "#e2b54a"
    for x in (8, 22, 36):  # spokes turn between frames
        a = f * math.pi / 4
        for r in (1, 2, 3):
            col[(round(x + r * math.cos(a)), round(25 + r * math.sin(a)))] = "#8f8c95"
            col[(round(x - r * math.cos(a)), round(25 - r * math.sin(a)))] = "#8f8c95"
    return col


def carriage(f):
    c = Canvas(52, 26, 1, 1)
    c.poly([(0, 1), (50, 1), (50, 4), (0, 4)], "K").poly([(1, 4), (49, 4), (49, 21), (1, 21)], "c")
    for x in (10, 40):
        c.ellipse(x, 22, 3.4, 3.4, "K")
    col = c.colours()
    for wx in range(4, 47, 9):
        for x in range(wx, wx + 6):
            for y in (6, 7, 8):
                col[(x, y)] = LAMP
    for x in range(1, 50):
        col[(x, 10)] = "#e2b54a"
    for x in (10, 40):
        a = f * math.pi / 4
        for r in (1, 2):
            col[(round(x + r * math.cos(a)), round(22 + r * math.sin(a)))] = "#8f8c95"
    return col


def train():
    rng = random.Random(13)
    w, h = 1200, 400
    rail = 300
    s = 4
    eng, eng_css = swap([rects(engine(f)) for f in range(2)], [0, 1], .3, "en")
    car, car_css = swap([rects(carriage(f)) for f in range(2)], [0, 1], .3, "ca")
    ex = (w - (48 * s + len(MILESTONES) * (52 * s + 8))) / 2  # engine plus carriages, centred
    parts = [f'<g transform="translate({ex + 48 * s} {rail - 29 * s}) scale({-s} {s})" shape-rendering="crispEdges">{eng}</g>']
    plates = []
    for i, (year, label) in enumerate(MILESTONES):
        x = ex + 48 * s + 8 + i * (52 * s + 8)
        parts.append(crisp(x, rail - 25 * s, s, car))
        plates.append(f'<rect x="{x + 14}" y="{rail - 25 * s + 13 * s}" width="{50 * s - 22}" height="{7 * s}" fill="#e6d9bb"/>'
                      + text(year, x + 26 * s, rail - 25 * s + 13 * s + 22, 20, "#6a1520", "middle", 3, "bold")[0])
        plates.append(text(label, x + 26 * s, rail + 44, 12, PALE, "middle", 2.4)[0])
        plates.append(f'<rect x="{x + 26 * s - 1}" y="{rail + 16}" width="2" height="12" fill="{BRONZE}"/>')
    puffs = "".join(f'<circle cx="{ex + 9 * s}" cy="{rail - 30 * s}" r="{rng.randint(10, 18)}" fill="#cfd6e2" opacity="0" '
                    f'style="animation:steam 3s ease-out {-k * .6:.1f}s infinite"/>' for k in range(5))
    hills = "".join(f'<rect x="{x}" y="{rail - 60 - hgt}" width="40" height="{hgt + 60}" fill="#161a2a"/>'
                    for x, hgt in ((x, int(50 + 40 * math.sin(x / 90) + rng.uniform(0, 20))) for x in range(0, 2400, 40)))
    arches = "".join(f'<path d="M{x} {rail + 10}h80v90h-12a28 28 0 0 0 -56 0h-12z" fill="#2a2e3e"/>' for x in range(0, 2400, 80))
    defs, bg = sky(w, h, "#0b0e1a", NIGHT2)
    body = (f"<defs>{gradients()}{defs}</defs>{bg}{stars(rng, w, 10, 160, 40)}"
            f'<g transform="translate(-1200 0)"><g style="animation:pass 40s linear infinite">{hills}</g></g>'
            f'<g transform="translate(-1200 0)"><g style="animation:pass 8s linear infinite">{arches}</g></g>'
            f'<rect y="{rail + 2}" width="{w}" height="6" fill="#6d6a72"/><rect y="{rail + 2}" width="{w}" height="2" fill="#8f8c95"/>'
            + puffs + "".join(parts) + "".join(plates) + frame(w, h))
    css = (eng_css + car_css + "@keyframes tw{50%{opacity:.15}}"
           "@keyframes pass{to{transform:translateX(1200px)}}"
           "@keyframes steam{0%{opacity:.7;transform:translate(0,0)}100%{opacity:0;transform:translate(160px,-70px) scale(2.2)}}")
    return svg(w, h, body, css, "The journey", "A steam train crosses a viaduct at night. Its carriages, in order: "
               + "; ".join(f"{y}, {l.title()}" for y, l in MILESTONES) + ".")


# ------------------------------------------------------------------ the duel

LORD_TIP = (1, 20)  # his wand tip, in cells


def dark_lord(f):
    """A tall, bald, pale wizard with red slit eyes and no nose, in black robes torn by the wind; facing left."""
    c = Canvas(72, 90, 6, 1)
    tatter = ((44, 46, 62, 62, 66, 84), (44, 46, 64, 60, 70, 80), (44, 46, 60, 64, 64, 86))[f]
    c.poly([(tatter[0], tatter[1]), (tatter[2], tatter[3]), (tatter[4], tatter[5]), (44, 86)], "z")
    c.poly([(25, 24), (39, 24), (43, 52), (50, 86), (15, 86), (21, 52)], "z")
    c.poly([(21, 24), (43, 24), (40, 17), (24, 17)], "z")
    c.line((24, 28), (10, 21), 2.6, "z")  # wand arm, raised
    c.ellipse(32, 10, 6, 7.8, "X").ellipse(32, 4.5, 5.4, 4, "X")
    c.ellipse(7.6, 20.6, 1.8, 1.6, "X")
    c.line((6.5, 20.2), (-4, 19.6), .55, "w")  # a long pale wand
    col = c.colours()
    o = lambda x, y: (x + 6, y + 1)
    for x in (28, 29, 34, 35):
        col[o(x, 9)] = "#8b928b"  # sunken sockets
        col[o(x, 10)] = "#ff2a3a" if (x in (29, 34)) else "#7a1018"
    for p in ((31, 13), (33, 13)):
        col[o(*p)] = "#2b2f2b"  # slits where a nose should be
    for x in range(30, 35):
        col[o(x, 16)] = "#6d736d"
    for x0 in (26, 32, 38):  # long folds falling from the shoulders
        for y in range(30, 85):
            x = round(x0 + (x0 - 32) * (y - 30) / 60)
            if col.get(o(x, y)) in (MATS["z"][0], MATS["z"][1]):
                col[o(x, y)] = MATS["z"][2]
            if col.get(o(x - 1, y)) == MATS["z"][0] and y % 3:
                col[o(x - 1, y)] = MATS["z"][1]
    return col


def bolt(rng, length, spread):
    pts, x = [], 0
    while x < length:
        pts.append(f"{x:.0f},{rng.uniform(-spread, spread):.0f}")
        x += rng.uniform(10, 22)
    return " ".join(pts)


def duel():
    w, h = 1200, 480
    ground = 430
    D = 12
    me_x, me_y = 40, ground - 326 + 20  # feet set onto the flagstones, not their edge
    ax, ay = tip_at("point", me_x, me_y, 2)
    s = 4
    lx = w - 40 - 78 * s
    ly = ay - (LORD_TIP[1] + 1 + .5) * s
    bx = lx + (LORD_TIP[0] + 6 + .5) * s
    lord, lord_css = swap([rects(dark_lord(f)) for f in range(3)], [0, 1, 2, 1], .5, "lf")
    mid = (ax + bx) / 2
    kt = [0, .12, .16, .30, .44, .56, .68, .78, .85, .875, .9, 1]
    m = [mid, mid, mid, mid - 110, mid + 90, mid - 60, mid + 60, mid - 20, bx - 40, bx, bx, bx]
    L = [0, 0] + [v - ax for v in m[2:10]] + [0, 0]
    R = [0, 0] + [bx - v for v in m[2:9]] + [0, 0, 0]
    RX = [bx, bx] + m[2:]
    j = lambda vals: ";".join(f"{v:.0f}" for v in vals)
    spline = ";".join([".45 0 .55 1"] * (len(kt) - 1))
    an = lambda attr, vals: (f'<animate attributeName="{attr}" values="{j(vals)}" keyTimes="{";".join(map(str, kt))}" dur="{D}s" '
                             f'repeatCount="indefinite" calcMode="spline" keySplines="{spline}"/>')
    move = (f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{v:.0f} 0" for v in m)}" '
            f'keyTimes="{";".join(map(str, kt))}" dur="{D}s" repeatCount="indefinite" calcMode="spline" keySplines="{spline}"/>')
    beams = (f'<rect x="{ax}" y="{ay - 9}" height="18" fill="#ffb42a" opacity=".35">{an("width", L)}</rect>'
             f'<rect x="{ax}" y="{ay - 5}" height="10" fill="#ffd05a">{an("width", L)}</rect>'
             f'<rect x="{ax}" y="{ay - 2}" height="4" fill="#fffbe6">{an("width", L)}</rect>'
             f'<rect y="{ay - 9}" height="18" fill="#21d15a" opacity=".35">{an("x", RX)}{an("width", R)}</rect>'
             f'<rect y="{ay - 5}" height="10" fill="#3dff7a">{an("x", RX)}{an("width", R)}</rect>'
             f'<rect y="{ay - 2}" height="4" fill="#e8fff0">{an("x", RX)}{an("width", R)}</rect>')
    rng = random.Random(8)
    crackle = [f'<polyline points="{bolt(rng, 90, 16)}" fill="none" stroke="#fff6d0" stroke-width="3" transform="translate(-90 0)"/>'
               f'<polyline points="{bolt(rng, 90, 16)}" fill="none" stroke="#c9ffd8" stroke-width="3"/>'
               + "".join(f'<rect x="{rng.uniform(-60, 60):.0f}" y="{rng.uniform(-50, 50):.0f}" width="4" height="4" fill="{rng.choice(("#fff3c4", "#7dffa6", "#ffffff"))}"/>'
                         for _ in range(10)) for _ in range(4)]
    cr, cr_css = swap(crackle, [0, 1, 2, 3], .36, "cr")
    clash = (f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.15;.16;.87;.89;1" dur="{D}s" repeatCount="indefinite"/>'
             f'<g>{move}<g transform="translate(0 {ay})">'
             f'<circle r="90" fill="url(#clash)" style="animation:throb .3s ease-in-out infinite alternate"/>{cr}'
             f'<circle r="13" fill="#ffffff"/></g></g></g>')
    tips = "".join(f'<circle cx="{x}" cy="{ay}" r="26" fill="url(#{g})" style="animation:charge {D}s linear infinite"/>' for x, g in ((ax, "goldtip"), (bx, "greentip")))
    smoke = "".join(f'<circle cx="{lx + 140 + rng.uniform(-60, 60):.0f}" cy="{ay + rng.uniform(-40, 160):.0f}" r="{rng.randint(24, 44)}" fill="#3b3f4c" opacity="0" '
                    f'style="animation:smoke {D}s ease-out infinite"/>' for _ in range(9))
    win = "".join(sparkle(round(me_x + 140 + rng.uniform(-120, 120)), round(me_y + rng.uniform(0, 300)), rng.choice((5, 7, 9)), "#ffe39a",
                          'opacity="0" style="animation:win %ss ease-in-out infinite"' % D) for _ in range(14))
    embers = "".join(f'<rect x="{rng.randrange(0, w)}" y="{rng.randrange(0, h)}" width="3" height="3" fill="{rng.choice(("#ffb42a", "#3dff7a"))}" opacity=".7" '
                     f'style="animation:rise {rng.uniform(4, 8):.1f}s linear {-rng.uniform(0, 8):.1f}s infinite"/>' for _ in range(40))
    shake = "".join(f"{p}%{{transform:translate({rng.choice((-1, 1)) * rng.uniform(1, a):.1f}px,{rng.choice((-1, 1)) * rng.uniform(1, a):.1f}px)}}"
                    for p, a in [(p, 2.5 if p < 70 else 5) for p in range(17, 88)])
    flagstones = "".join(f'<rect x="{x}" y="{ground + (k % 2) * 24}" width="118" height="22" fill="#1b1f2c"/>' for k, x in enumerate(range(-40, w, 60)))
    defs, bg = sky(w, h, "#07090f", "#151a29")
    label, _ = text("ARYAN  ·  VERSUS  ·  YOU-KNOW-WHO", w / 2, 468, 14, MUTED, "middle", 4)
    scene = (bg + stars(random.Random(2), w, 10, 260, 40)
             + f'<rect y="{ground}" width="{w}" height="{h - ground}" fill="#10131c"/>{flagstones}'
             + f'<g style="animation:fade {D}s linear infinite">{crisp(lx, ly, s, lord)}</g>' + smoke
             + pose("point", me_x, me_y, 2) + tips + beams + clash + win + embers)
    body = (f"<defs>{gradients()}{defs}"
            f'<radialGradient id="clash"><stop stop-color="#ffffff" stop-opacity=".95"/><stop offset=".3" stop-color="#ffe39a" stop-opacity=".5"/><stop offset="1" stop-color="#3dff7a" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="goldtip"><stop stop-color="#fff6d0"/><stop offset="1" stop-color="#ffb42a" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="greentip"><stop stop-color="#e8fff0"/><stop offset="1" stop-color="#21d15a" stop-opacity="0"/></radialGradient></defs>'
            f'<g style="animation:shake {D}s linear infinite">{scene}</g>'
            f'<rect width="{w}" height="{h}" fill="#ffffff" opacity="0" style="animation:flash {D}s linear infinite"/>'
            + label + frame(w, h))
    css = (lord_css + cr_css + "@keyframes tw{50%{opacity:.15}}"
           f"@keyframes shake{{0%,16%{{transform:none}}{shake}88%,100%{{transform:none}}}}"
           "@keyframes flash{0%,86.5%{opacity:0}87.5%{opacity:.75}92%,100%{opacity:0}}"
           "@keyframes fade{0%,87%{opacity:1}88.5%,95%{opacity:0}100%{opacity:1}}"
           "@keyframes smoke{0%,87%{opacity:0;transform:none}89%{opacity:.8}99%{opacity:0;transform:translateY(-60px) scale(1.6)}100%{opacity:0}}"
           "@keyframes win{0%,88%{opacity:0}91%,95%{opacity:1}99%,100%{opacity:0}}"
           "@keyframes charge{0%{opacity:.2;transform:scale(.4)}12%{opacity:1}16%,100%{opacity:0}}"
           "@keyframes throb{to{transform:scale(1.25)}}"
           "@keyframes rise{to{transform:translateY(-140px);opacity:0}}")
    return svg(w, h, body, css, "The duel",
               "Aryan and a pale, noseless dark wizard in black robes duel. Gold and green spell beams lock in a crackling knot that "
               "lurches back and forth while the ground shakes, until Aryan's gold drives it home in a white flash and the dark wizard vanishes in smoke.")


# ------------------------------------------------------------------ the great hall (footer)

FLIGHT = [(0, 150, 330, 2.4), (18, 560, 292, 2.4), (35, 950, 314, 2.4),
          (42, 1020, 262, 1.9), (50, 900, 196, 1.3), (66, 600, 154, 1.15), (82, 300, 172, 1.2),
          (92, 175, 290, 2.1), (100, 150, 330, 2.4)]


def flight_at(t):
    """Aryan's (x, y, scale) at t% of the loop, interpolated the way CSS does between FLIGHT keyframes."""
    t %= 100
    for (t0, *a), (t1, *b) in zip(FLIGHT, FLIGHT[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            return tuple(p + (q - p) * k for p, q in zip(a, b))


def house_banners(w):
    """Four house banners, one per top language, each as long as that language's share of the commits."""
    langs = STATS.get("languages", {})
    total = sum(langs.values()) or 1
    top = list(langs.items())[:4]
    out = ""
    for (name, n), x, col in zip(top, (92, 262, 938, 1108), ("#6b1f29", "#2f5a3c", "#2f3a5c", "#7a5a1f")):
        share = n / total
        bw, top_y, ln = 116, 70, 120 + share * 220
        sway = f"animation:sway {3.2 + x % 7 / 10:.1f}s ease-in-out infinite alternate;transform-origin:{x}px {top_y}px"
        label, _ = text(name.upper(), x, top_y + 30, 18 if len(name) <= 4 else 12, PALE, "middle", 1.6)
        pctl, _ = text(f"{share:.0%}", x, top_y + ln - 42, 30, BRONZE_HI, "middle", 1)
        out += (f'<g style="{sway}">'
                f'<path d="M{x - bw / 2} {top_y}h{bw}v{ln}l{-bw / 2} -26l{-bw / 2} 26z" fill="{col}"/>'
                f'<path d="M{x - bw / 2 + 6} {top_y}v{ln - 8}M{x + bw / 2 - 6} {top_y}v{ln - 8}" stroke="{BRONZE}" stroke-width="2" opacity=".7"/>'
                f'<path d="M{x - bw / 2} {top_y}h{bw}v{ln}l{-bw / 2} -26l{-bw / 2} 26z" fill="url(#cloth)"/>'
                + label + f'<rect x="{x - 26}" y="{top_y + 40}" width="52" height="2" fill="{BRONZE}"/>' + pctl
                + f'</g><rect x="{x - bw / 2 - 10}" y="{top_y - 6}" width="{bw + 20}" height="8" fill="{BRONZE}"/>'
                f'<rect x="{x - bw / 2 - 14}" y="{top_y - 8}" width="8" height="12" fill="{BRONZE_HI}"/><rect x="{x + bw / 2 + 6}" y="{top_y - 8}" width="8" height="12" fill="{BRONZE_HI}"/>')
    return out


def golden_chase(D=16, catch=27):
    """A winged golden ball darts ahead of Aryan; he closes in, catches it at catch% in a burst of gold, lets it go."""
    def ahead(t):  # how far ahead along his path the ball flies, in % of the loop
        u = (t - catch) % 100
        if u < 4:
            return 0  # in his hand
        return min(9, (u - 4) * .5) if u < 50 else 9 * (100 - u) / 50
    keys = ""
    for t in range(101):
        lead = ahead(t)
        x, y, s = flight_at(t + lead)
        x2, _, _ = flight_at(t + lead + 1)
        face = 1 if x2 >= x else -1
        jit = min(1, lead / 3)
        x += face * 34 * s + math.sin(t * 1.7) * 14 * jit
        y += -6 * s + math.sin(t * 2.9 + 1) * 20 * jit
        keys += f"{t}%{{transform:translate({x:.0f}px,{y:.0f}px) scale({s * .55:.2f})}}"
    cx, cy, cs = flight_at(catch)
    cx += 34 * cs
    cy -= 6 * cs
    a, b = catch - .3, catch + 6
    css = (f"@keyframes ball{{{keys}}}"
           "@keyframes wingL{to{transform:rotate(-60deg)}}@keyframes wingR{to{transform:rotate(60deg)}}"
           f"@keyframes burst{{0%,{a}%{{opacity:0;transform:scale(.2)}}{catch}%{{opacity:1;transform:scale(.4)}}{b}%{{opacity:0;transform:scale(1.6)}}{b + .1}%,100%{{opacity:0}}}}"
           f"@keyframes flare{{0%,{a}%{{opacity:0}}{catch + .5}%{{opacity:.22}}{catch + 8}%,100%{{opacity:0}}}}")
    wing = lambda side: (f'<path d="M0 -1C{side * 6} -10 {side * 16} -9 {side * 18} -5C{side * 12} -4 {side * 6} -2 0 0z" fill="#f4efe2" '
                         f'style="animation:wing{"L" if side < 0 else "R"} .09s linear infinite alternate"/>')
    ball = (f'<g style="animation:ball {D}s linear infinite">'
            f'<circle r="16" fill="url(#ballglow)"/>{wing(-1)}{wing(1)}'
            f'<circle r="5" fill="#d9a520"/><circle r="5" fill="none" stroke="#7a5a1f" stroke-width="1"/>'
            f'<circle cx="-1.6" cy="-1.6" r="1.8" fill="#fff6c8"/></g>')
    rays = "".join(f'<rect x="-2" y="-58" width="4" height="22" fill="{BRONZE_HI}" transform="rotate({k * 30})"/>' for k in range(12))
    burst = (f'<g transform="translate({cx:.0f} {cy:.0f})"><g style="animation:burst {D}s linear infinite">'
             f'<circle r="70" fill="url(#ballglow)"/><circle r="40" fill="none" stroke="{BRONZE_HI}" stroke-width="3"/>{rays}</g></g>')
    defs = ('<radialGradient id="ballglow"><stop stop-color="#ffe27a" stop-opacity=".7"/><stop offset="1" stop-color="#ffe27a" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="cloth"><stop stop-color="#000" stop-opacity=".25"/><stop offset=".3" stop-color="#fff" stop-opacity=".08"/>'
            '<stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>')
    flare = f'<rect width="1200" height="470" fill="#ffd36a" style="animation:flare {D}s linear infinite;mix-blend-mode:screen" opacity="0"/>'
    return ball + burst, flare, css, defs


BROOM = Path(__file__).resolve().parent.parent / "art" / "broom"


def broom_flight(D=16):
    """Aryan loops the hall on his broom: a big pass across the front, a turn away into the depths,
    a small pass along the far end, a turn back toward us. Returns (markup, css)."""
    meta = json.loads((BROOM / "strips.json").read_text())
    pct = lambda t: f"{t:.3f}%"

    def strip(name, anim):
        cw, ch, n = meta[name]
        data = base64.b64encode((BROOM / f"{name}.png").read_bytes()).decode()
        return (f'<clipPath id="cell-{name}"><rect x="{-cw / 2}" y="{-ch / 2}" width="{cw}" height="{ch}"/></clipPath>'
                f'<g clip-path="url(#cell-{name})"><g style="animation:{anim}">'
                f'<image x="{-cw / 2}" y="{-ch / 2}" width="{cw * n}" height="{ch}" href="data:image/png;base64,{data}" style="image-rendering:pixelated"/></g></g>')

    def shown(name, spans):  # visible only during the given spans of the loop
        ks = "".join(f"{pct(a)}{{opacity:1}}{pct(b)}{{opacity:0}}" for a, b in spans)
        return f"@keyframes v-{name}{{0%{{opacity:0}}{ks}}}"

    def turn(name, *segs):  # each seg (frames, a, b): one pass through those frames between a% and b% of the loop
        cw = meta[name][0]
        ks = "".join(f"{pct(a + (b - a) * i / len(seq))}{{transform:translateX({-k * cw}px)}}"
                     for seq, a, b in segs for i, k in enumerate(seq))
        return f"@keyframes f-{name}{{0%{{transform:translateX({-segs[0][0][0] * cw}px)}}{ks}}}"

    # where he is (x, y, scale) through the loop
    move = "".join(f"{pct(t)}{{transform:translate({x}px,{y}px) scale({s})}}" for t, x, y, s in FLIGHT)
    css = (f"@keyframes fly{{{move}}}"
           + shown("fr", [(0, 35), (92, 100.1)]) + shown("tr", [(35, 44)]) + shown("fl", [(50, 82)]) + shown("tl", [(44, 50), (82, 92)])
           + f"@keyframes fr{{to{{transform:translateX({-meta['fly-right'][0] * 8}px)}}}}"
           + f"@keyframes fl{{to{{transform:translateX({-meta['fly-left'][0] * 8}px)}}}}"
           + turn("turn-right", ([4, 2, 1, 0], 35, 44))  # right wall: from facing right, round to his back...
           + turn("turn-left", ([4, 3], 44, 50),         # ...and on round to facing left, then the far pass
                  ([3, 2, 1, 0], 82, 92)))               # left wall: from facing left, toward us, to facing right
    loop = f"{D}s linear infinite"
    steps = f"{D}s step-end infinite"
    markup = (f'<g style="animation:fly {loop}">'
              f'<ellipse cx="0" cy="44" rx="26" ry="5" fill="#000" opacity=".18"/>'
              f'<g style="animation:v-fr {steps}">{strip("fly-right", "fr .8s steps(8) infinite")}</g>'
              f'<g style="animation:v-tr {steps}">{strip("turn-right", f"f-turn-right {steps}")}</g>'
              f'<g style="animation:v-fl {steps}">{strip("fly-left", "fl .8s steps(8) infinite")}</g>'
              f'<g style="animation:v-tl {steps}">{strip("turn-left", f"f-turn-left {steps}")}</g></g>')
    return markup, css


def great_hall():
    """A great hall in one-point perspective: enchanted sky, moonlit windows, torches, four long tables, floating candles."""
    rng = random.Random(17)
    w, h = 1200, 470
    vx, vy = 600, 160
    bl, br, bt, bb = 430, 770, 70, 236  # back wall
    lerp = lambda a, b, t: a + (b - a) * t
    # ceiling, walls, floor
    shell = (f'<path d="M0 0H{w}V60L{br} {bt}H{bl}L0 60Z" fill="url(#sky)"/>'
             f'<path d="M0 60L{bl} {bt}V{bb}L0 {h}Z" fill="url(#wallL)"/><path d="M{w} 60L{br} {bt}V{bb}L{w} {h}Z" fill="url(#wallR)"/>'
             f'<rect x="{bl}" y="{bt}" width="{br - bl}" height="{bb - bt}" fill="#221f2e"/>'
             f'<path d="M{bl} {bb}H{br}L{w} {h}H0Z" fill="#1a1820"/>')
    tiles = "".join(f'<path d="M{lerp(bl, br, k / 12):.0f} {bb}L{lerp(-300, w + 300, k / 12):.0f} {h}" stroke="#25222d" stroke-width="2"/>' for k in range(13))
    tiles += "".join(f'<rect x="0" y="{lerp(bb, h, (k / 8) ** 1.8):.0f}" width="{w}" height="2" fill="#25222d"/>' for k in range(1, 8))
    blocks = "".join(f'<rect x="{x}" y="{y}" width="26" height="12" fill="#2a2638"/>' for y in range(bt + 4, bb - 10, 16) for x in range(bl + 4 + (y // 16) % 2 * 13, br - 26, 30))
    big_window = (f'<path d="M{vx - 70} {bb - 30}V{bt + 70}Q{vx} {bt - 10} {vx + 70} {bt + 70}V{bb - 30}Z" fill="url(#moon)"/>'
                  + "".join(f'<rect x="{vx - 70 + k * 35 - 2}" y="{bt + 40}" width="4" height="{bb - bt - 70}" fill="#14121c"/>' for k in (1, 2, 3))
                  + f'<rect x="{vx - 70}" y="{bt + 110}" width="140" height="4" fill="#14121c"/>')
    head_table = (f'<rect x="{bl + 30}" y="{bb - 26}" width="{br - bl - 60}" height="12" fill="#4a321f"/><rect x="{bl + 30}" y="{bb - 26}" width="{br - bl - 60}" height="3" fill="#7a5230"/>'
                  + "".join(f'<rect x="{x}" y="{bb - 31}" width="4" height="5" fill="#e2b54a"/>' for x in range(bl + 44, br - 40, 22)))
    side = ""
    for sgn in (-1, 1):
        for k in range(4):  # pointed windows receding along each wall
            t0, t1 = .1 + k * .22, .22 + k * .22
            xa, xb = (lerp(0, bl, t0), lerp(0, bl, t1)) if sgn < 0 else (lerp(w, br, t0), lerp(w, br, t1))
            ya_top, yb_top = lerp(110, bt + 30, t0), lerp(110, bt + 30, t1)
            ya_bot, yb_bot = lerp(380, bb - 40, t0), lerp(380, bb - 40, t1)
            xm, ym = (xa + xb) / 2, (ya_top + yb_top) / 2 - lerp(60, 14, t0)
            side += f'<path d="M{xa:.0f} {ya_bot:.0f}L{xa:.0f} {ya_top:.0f}L{xm:.0f} {ym:.0f}L{xb:.0f} {yb_top:.0f}L{xb:.0f} {yb_bot:.0f}Z" fill="url(#moon)" opacity=".85"/>'
            side += f'<path d="M{xm:.0f} {ym + 6:.0f}L{xm:.0f} {(ya_bot + yb_bot) / 2:.0f}" stroke="#14121c" stroke-width="{lerp(5, 2, t0):.0f}"/>'
            for f_ in (.35, .7):  # transoms
                side += f'<path d="M{xa:.0f} {lerp(ya_top, ya_bot, f_):.0f}L{xb:.0f} {lerp(yb_top, yb_bot, f_):.0f}" stroke="#14121c" stroke-width="{lerp(4, 2, t0):.0f}"/>'
            tx, ty = (xb + (lerp(0, bl, t1 + .08) if sgn < 0 else lerp(w, br, t1 + .08))) / 2, lerp(250, bb - 60, t1)
            side += (f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="{lerp(46, 18, t1):.0f}" fill="url(#torch)" style="animation:pulse {1.4 + k * .2:.1f}s ease-in-out infinite"/>'
                     f'<rect x="{tx - 2:.0f}" y="{ty:.0f}" width="4" height="{lerp(20, 8, t1):.0f}" fill="#4a321f"/>'
                     f'<rect x="{tx - 3:.0f}" y="{ty - lerp(10, 5, t1):.0f}" width="6" height="{lerp(10, 5, t1):.0f}" fill="#ffb42a" style="animation:flick .4s step-end infinite alternate"/>')
    tables = ""
    for xn in (150, 420, 780, 1050):  # near-end centre of each table
        xf = lerp(vx, xn, .3)
        tw_n, tw_f = 70, 14
        tables += (f'<path d="M{xf - tw_f - 10:.0f} {bb + 4}L{xf - tw_f - 4:.0f} {bb + 4}L{xn - tw_n - 14:.0f} {h}L{xn - tw_n - 40:.0f} {h}Z" fill="#2e2016"/>'
                   f'<path d="M{xf + tw_f + 4:.0f} {bb + 4}L{xf + tw_f + 10:.0f} {bb + 4}L{xn + tw_n + 40:.0f} {h}L{xn + tw_n + 14:.0f} {h}Z" fill="#2e2016"/>'
                   f'<path d="M{xf - tw_f:.0f} {bb + 2}L{xf + tw_f:.0f} {bb + 2}L{xn + tw_n:.0f} {h}L{xn - tw_n:.0f} {h}Z" fill="#5a3a22"/>'
                   f'<path d="M{xf - tw_f:.0f} {bb + 2}L{xf - tw_f + 3:.0f} {bb + 2}L{xn - tw_n + 12:.0f} {h}L{xn - tw_n:.0f} {h}Z" fill="#7a5230"/>')
        for k in range(1, 10):
            t = (k / 10) ** 1.4
            y = lerp(bb + 6, h - 6, t)
            for side_ in (-.5, .5):
                x = lerp(xf, xn, t) + side_ * lerp(tw_f, tw_n, t)
                sz = lerp(3, 12, t)
                tables += f'<rect x="{x - sz / 2:.0f}" y="{y - sz / 3:.0f}" width="{sz:.0f}" height="{max(sz / 3, 2):.0f}" fill="#e2b54a"/>'
            tables += f'<rect x="{lerp(xf, xn, t) - lerp(1, 4, t):.0f}" y="{y - lerp(4, 16, t):.0f}" width="{lerp(2, 8, t):.0f}" height="{lerp(4, 16, t):.0f}" fill="#c9a24a"/>'
    candles = []
    for d in range(7):
        t = d / 6
        y0, sc = lerp(bt + 6, 26, t), lerp(.5, 1.9, t)
        n = 9 + d * 2
        for i in range(n):
            x = lerp(lerp(bl - 20, -40, t), lerp(br + 20, w + 40, t), (i + .5 + rng.uniform(-.3, .3)) / n)
            y = y0 + rng.uniform(-6, 6) * sc
            if abs(x - vx) < 190 and y < 84:
                continue  # leave the motto clear
            cw, ch = 3 * sc, 12 * sc
            candles.append(f'<g style="animation:float {rng.uniform(3, 5):.1f}s ease-in-out {-rng.uniform(0, 5):.1f}s infinite alternate">'
                           f'<circle cx="{x:.0f}" cy="{y - 2 * sc:.0f}" r="{10 * sc:.0f}" fill="url(#candle)"/>'
                           f'<rect x="{x - cw / 2:.1f}" y="{y:.0f}" width="{cw:.1f}" height="{ch:.0f}" fill="#efe9dc"/>'
                           f'<rect x="{x - cw / 2:.1f}" y="{y:.0f}" width="{max(cw / 3, 1):.1f}" height="{ch:.0f}" fill="#ffffff"/>'
                           f'<rect x="{x - cw / 4:.1f}" y="{y - 4 * sc:.0f}" width="{max(cw / 2, 1):.1f}" height="{3.4 * sc:.1f}" fill="#ffd05a" '
                           f'style="animation:flick {rng.uniform(.3, .7):.2f}s step-end infinite alternate"/></g>')
    clouds = "".join(f'<ellipse cx="{rng.randrange(0, w)}" cy="{rng.randrange(10, 60)}" rx="{rng.randrange(80, 160)}" ry="{rng.randrange(8, 16)}" fill="#8a9ac0" opacity=".08" '
                     f'style="animation:cloud {rng.uniform(30, 50):.0f}s linear {-rng.uniform(0, 40):.0f}s infinite alternate"/>' for _ in range(7))
    flight, flight_css = broom_flight()
    chase, flare, chase_css, chase_defs = golden_chase()
    motto, mw = text("Mischief managed.", vx, 50, 30, PALE, "middle", 1, "italic")
    defs = (f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="#060812"/><stop offset="1" stop-color="#151a2e"/></linearGradient>'
            f'<linearGradient id="wallL"><stop stop-color="#16141d"/><stop offset="1" stop-color="#262234"/></linearGradient>'
            f'<linearGradient id="wallR" x1="1" x2="0"><stop stop-color="#16141d"/><stop offset="1" stop-color="#262234"/></linearGradient>'
            f'<linearGradient id="moon" x2="0" y2="1"><stop stop-color="#7d9bd0"/><stop offset="1" stop-color="#2a3756"/></linearGradient>'
            f'<radialGradient id="candle"><stop stop-color="{LAMP}" stop-opacity=".5"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="torch"><stop stop-color="{EMBER}" stop-opacity=".45"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="warm" cy=".35"><stop stop-color="#ffcf7a" stop-opacity=".16"/><stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>')
    body = (f"<defs>{gradients()}{defs}{chase_defs}</defs>" + shell + stars(rng, w, 4, 64, 60) + clouds + blocks + big_window + head_table + tiles + side
            + tables + f'<rect width="{w}" height="{h}" fill="url(#warm)"/>' + "".join(candles)
            + house_banners(w) + flight + chase + flare
            + motto + f'<rect x="{vx - mw / 2:.0f}" y="62" width="{mw:.0f}" height="1.5" fill="url(#bronze)"/>' + sparkle(vx, 63, 5, BRONZE_HI)
            + frame(w, h))
    css = ("@keyframes float{to{transform:translateY(-8px)}}@keyframes flick{50%{opacity:.55}}@keyframes tw{50%{opacity:.15}}"
           "@keyframes pulse{50%{opacity:.6}}@keyframes cloud{to{transform:translateX(160px)}}@keyframes sway{to{transform:rotate(1.6deg)}}" + flight_css + chase_css)
    return svg(w, h, body, css, "The great hall", "Aryan flies laps of a great hall on his broom, under an enchanted night sky: floating candles in rows, "
               "moonlit pointed windows, torches, banners, and four long tables set with gold. Mischief managed.")


def build():
    files = {f"class-{c[0]}.svg": classroom(*c) for c in CLASSES}
    files.update({"wand-shop.svg": wand_shop(), "hourglasses.svg": hourglasses(), "train.svg": train(),
                  "duel.svg": duel(), "great-hall.svg": great_hall()})
    return files
