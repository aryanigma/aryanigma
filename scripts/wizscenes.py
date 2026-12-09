"""Wizarding profile, passes 2 and 3: classrooms, the wand shop, hourglasses, the train, the duel, the great hall."""

import math
import random

from build_profile import BRONZE, BRONZE_HI, EMBER, MUTED, NIGHT, NIGHT2, PALE, gradients, sparkle, svg, text
from pixel import MATS, OUTLINE, Canvas, rects, swap
from sprites import WARM_FIRE, flame
from wizarding import LAMP, STATS, WAND_TIP, crisp, stars, wizard

MATS.update({
    "G": ("#3fae5f", "#7be08f", "#267a3f"),  # potion
    "z": ("#241c2e", "#352a44", "#17111f"),  # the bug's cloak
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
BOX = (("#6b1f29", "#8a2a36"), ("#2f3a5c", "#435080"), ("#2f5a3c", "#3f7a52"), ("#5a3a22", "#7a5230"))


def wand_shop():
    rng = random.Random(9)
    w, h = 1200, 430
    bw, bh, gap, x0 = 150, 46, 16, 39
    per = len(STACK) // 2
    step = 2.0
    cycle = step * len(STACK)
    boxes, lit = [], []
    for i, name in enumerate(STACK):
        row, col = divmod(i, per)
        x, y = x0 + col * (bw + gap), 116 + row * 150
        body, edge = BOX[(i + row) % len(BOX)]
        label, lw = text(name, x + bw / 2 + 12, y + bh / 2 + 6, 15 if len(name) < 9 else 12, "#2a1d18", "middle", 1.6 if len(name) < 9 else .8)
        boxes.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" fill="{body}"/>'
                     f'<rect x="{x}" y="{y}" width="{bw}" height="4" fill="{edge}"/><rect x="{x}" y="{y + bh - 4}" width="{bw}" height="4" fill="#00000055"/>'
                     f'<rect x="{x + 22}" y="{y + 8}" width="{bw - 30}" height="{bh - 16}" fill="#e6d9bb"/>'
                     f'<rect x="{x + 6}" y="{y + 8}" width="10" height="{bh - 16}" fill="{BRONZE}"/>{label}'
                     f'<rect x="{x - .5}" y="{y - .5}" width="{bw + 1}" height="{bh + 1}" fill="none" stroke="{OUTLINE}" stroke-width="2"/>')
        sparks = "".join(sparkle(round(x + bw / 2 + rng.uniform(-60, 60)), round(y - 30 + rng.uniform(-24, 14)), rng.choice((4, 5, 7)), "#ffe39a")
                         for _ in range(5))
        a = i * step / cycle * 100
        lit.append(f'<g opacity="0" style="animation:pick {cycle}s step-end {-cycle + i * step:.1f}s infinite">'
                   f'<ellipse cx="{x + bw / 2}" cy="{y + bh / 2}" rx="{bw * .75}" ry="{bh * 1.6}" fill="url(#glow)"/>'
                   f'<rect x="{x + bw / 2 - 2}" y="{y - 52}" width="4" height="58" fill="#7a5230" transform="rotate(14 {x + bw / 2} {y})"/>'
                   f'<rect x="{x + bw / 2 - 2}" y="{y - 52}" width="4" height="6" fill="#fff3c4" transform="rotate(14 {x + bw / 2} {y})"/>{sparks}</g>')
    shelves = "".join(f'<rect x="20" y="{116 + r * 150 + bh}" width="{w - 40}" height="14" fill="#5a3a22"/>'
                      f'<rect x="20" y="{116 + r * 150 + bh}" width="{w - 40}" height="3" fill="#7a5230"/>' for r in (0, 1))
    planks = "".join(f'<rect x="{x}" y="0" width="2" height="{h}" fill="#140f0c"/>' for x in range(0, w, 60))
    dust = "".join(f'<rect x="{rng.randrange(20, w - 20)}" y="{rng.randrange(20, h - 20)}" width="2" height="2" fill="#e8d9a8" '
                   f'style="animation:drift {rng.uniform(6, 12):.1f}s ease-in-out {-rng.uniform(0, 12):.1f}s infinite alternate"/>' for _ in range(36))
    out = (f"<defs>{gradients()}"
           f'<radialGradient id="glow"><stop stop-color="{LAMP}" stop-opacity=".55"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient>'
           f'<linearGradient id="wall" x2="0" y2="1"><stop stop-color="#1e1611"/><stop offset="1" stop-color="#120d0a"/></linearGradient></defs>'
           f'<rect width="{w}" height="{h}" fill="url(#wall)"/>{planks}{shelves}{"".join(lit)}{"".join(boxes)}{dust}'
           + text("EACH WAND CHOSEN FOR THE WORK", w / 2, 400, 13, MUTED, "middle", 3)[0] + frame(w, h))
    css = ("@keyframes pick{0%{opacity:1}" + f"{100 / len(STACK):.2f}" + "%,100%{opacity:0}}"
           "@keyframes drift{to{transform:translate(18px,-22px)}}")
    return svg(w, h, out, css, "The wand shop", "Shelves of wand boxes, each labelled with a tool: " + ", ".join(s.title() for s in STACK)
               + ". One box at a time glows and its wand rises with sparks.")


# ------------------------------------------------------------------ hourglasses (runs and recent work)

GEMS = (("#d6304a", "#ff6d82"), ("#3fbf7f", "#86f0b6"), ("#4aa3ff", "#9fd0ff"), ("#e2b54a", "#ffe39a"))


def glass(fill, gem):
    """A tall hourglass, `fill` (0-1) of its gems already fallen."""
    c = Canvas(18, 38, 1, 1)
    c.poly([(2, 3), (14, 3), (8.6, 17.5), (7.4, 17.5)], "i").poly([(7.4, 18.5), (8.6, 18.5), (14, 33), (2, 33)], "i")
    c.ellipse(8, 2, 8, 1.6, "d").ellipse(8, 34, 8, 1.6, "d").line((0.5, 2), (0.5, 34), .8, "d").line((15.5, 2), (15.5, 34), .8, "d")
    col = c.colours()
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
        out.append(f'<ellipse cx="{cx}" cy="{y + 36 * s}" rx="70" ry="8" fill="#07090f" opacity=".7"/>' + crisp(x, y, s, rects(glass(min(n / top, 1), gem))))
        out.append(f'<rect x="{cx - 2}" y="{y + 18.5 * s}" width="4" height="{15 * s * (1 - min(n / top, 1)) + 4:.0f}" fill="{gem[1]}" opacity=".8" '
                   f'style="animation:pour {1 + i * .13:.2f}s linear infinite"/>')
        out.append(text(str(n), cx, 290, 44, "url(#bronze)", "middle", 2, "bold")[0])
        out.append(text(unit, cx, 316, 13, MUTED, "middle", 3, "italic")[0])
        out.append(text(label, cx, 352, 13, PALE, "middle", 3.5)[0])
    defs, bg = sky(w, h)
    body = f"<defs>{gradients()}{defs}</defs>{bg}{''.join(out)}{frame(w, h)}"
    css = "@keyframes pour{50%{opacity:.35}}"
    desc = ", ".join(f"{label.lower()}: {n} {unit.lower()}" for n, unit, label in facts)
    return svg(w, h, body, css, "Hourglasses", desc[0].upper() + desc[1:] + ".")


# ------------------------------------------------------------------ the train (a timeline)

MILESTONES = (("2022", "JOINED GITHUB"), ("2024", "FAST · COMPUTER SCIENCE"), ("2026", "TRINITY BYTE"), ("2026", "FIRST IN PAKISTAN · ESSAY"))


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
    ex = 40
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

def bug(f):
    """A hooded figure whose face is broken red pixels: every bug, met halfway."""
    rng = random.Random(f)
    c = Canvas(28, 46, 1, 1)
    c.poly([(9, 14), (21, 14), (24, 42), (5, 42)], "z").ellipse(15, 9, 6.2, 7, "z").poly([(9, 3), (15, 0), (20, 4)], "z")
    c.line((9, 17), (5, 23), 1.4, "z").ellipse(4.6, 23.6, 1.1, 1.1, "z").line((4.4, 23), (2, 16), .45, "s")
    col = c.colours()
    for y in range(7, 13):
        for x in range(12, 19):
            col[(x, y)] = "#0b0508"
    for _ in range(9):
        col[(rng.randint(12, 18), rng.randint(7, 12))] = rng.choice(("#ff3048", "#ff6d82", "#a3142a"))
    return col


def duel():
    w, h = 1200, 400
    ground = 340
    s = 5
    ax, bx = 120, w - 120 - 28 * s
    me = crisp(ax, ground - 44 * s, s, rects(wizard()))
    foe, foe_css = swap([rects(bug(f)) for f in range(3)], [0, 1, 2, 1], .4, "bg")
    tip_a = (ax + (WAND_TIP[0] + .5) * s, ground - 44 * s + (WAND_TIP[1] + .5) * s)
    tip_b = (bx + 2.5 * s, ground - 44 * s + 16.5 * s)
    yb = (tip_a[1] + tip_b[1]) / 2
    meet = "560;650;600;700;590;540;560"
    left = ";".join(str(float(m) - tip_a[0]) for m in meet.split(";"))
    right = ";".join(str(tip_b[0] - float(m)) for m in meet.split(";"))
    an = lambda attr, vals: f'<animate attributeName="{attr}" values="{vals}" dur="7s" repeatCount="indefinite" calcMode="spline" keySplines="{";".join([".4 0 .6 1"] * 6)}"/>'
    beams = (f'<rect x="{tip_a[0]}" y="{yb - 4}" height="8" fill="#ffd05a">{an("width", left)}</rect>'
             f'<rect x="{tip_a[0]}" y="{yb - 1}" height="2" fill="#fff6d0">{an("width", left)}</rect>'
             f'<rect y="{yb - 4}" height="8" fill="#e0304a">{an("x", meet)}{an("width", right)}</rect>'
             f'<rect y="{yb - 1}" height="2" fill="#ffc2ca">{an("x", meet)}{an("width", right)}</rect>'
             f'<circle cy="{yb}" r="40" fill="url(#clash)">{an("cx", meet)}</circle>'
             f'<circle cy="{yb}" r="9" fill="#ffffff">{an("cx", meet)}</circle>')
    flagstones = "".join(f'<rect x="{x}" y="{ground + (k % 2) * 30}" width="118" height="28" fill="#1b1f2c"/>'
                         for k, x in enumerate(range(-40, w, 60)))
    defs, bg = sky(w, h, "#0b0e1a", "#141826")
    label, _ = text("ARYAN  ·  VERSUS  ·  THE BUG", w / 2, 386, 13, MUTED, "middle", 4)
    body = (f"<defs>{gradients()}{defs}"
            f'<radialGradient id="clash"><stop stop-color="#fff3c4" stop-opacity=".9"/><stop offset=".4" stop-color="{EMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient></defs>'
            f'{bg}{stars(random.Random(2), w, 10, 200, 30)}<rect y="{ground}" width="{w}" height="{h - ground}" fill="#11141d"/>{flagstones}'
            + beams + me + crisp(bx, ground - 44 * s, s, foe) + label + frame(w, h))
    return svg(w, h, body, foe_css + "@keyframes tw{50%{opacity:.15}}", "The duel",
               "Aryan duels a hooded figure whose face is broken red pixels, the bug. Their spell beams lock and push back and forth.")


# ------------------------------------------------------------------ the great hall (footer)

def great_hall():
    rng = random.Random(17)
    w, h = 1200, 320
    candles = []
    for _ in range(26):
        x, y = rng.randrange(40, w - 40), rng.randrange(30, 190)
        candles.append(f'<g style="animation:float {rng.uniform(3, 5):.1f}s ease-in-out {-rng.uniform(0, 5):.1f}s infinite alternate">'
                       f'<circle cx="{x + 3}" cy="{y - 4}" r="14" fill="url(#candle)"/>'
                       f'<rect x="{x}" y="{y}" width="6" height="18" fill="#e8e4dc"/><rect x="{x}" y="{y}" width="2" height="18" fill="#ffffff"/>'
                       f'<rect x="{x + 2}" y="{y - 6}" width="3" height="5" fill="#ffd05a" style="animation:flick {rng.uniform(.3, .7):.2f}s step-end infinite alternate"/></g>')
    banners = "".join(
        f'<path d="M{x} 0h56v96l-28 -16l-28 16z" fill="{c}"/>' + sparkle(x + 28, 40, 12, "#e2b54a")
        for x, c in ((110, "#6b1f29"), (330, "#2f5a3c"), (814, "#2f3a5c"), (1034, "#5a3a22")))
    tables = "".join(f'<rect x="{x}" y="250" width="{tw}" height="10" fill="#3a2a1c"/><rect x="{x}" y="250" width="{tw}" height="3" fill="#5a3a22"/>'
                     for x, tw in ((60, 440), (700, 440)))
    sig, sw = text("aryanigma", w / 2, 160, 46, PALE, "middle", 1, "italic")
    defs, bg = sky(w, h, "#0a0d1a", "#191d2c")
    body = (f"<defs>{gradients()}{defs}"
            f'<radialGradient id="candle"><stop stop-color="{LAMP}" stop-opacity=".35"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></radialGradient></defs>'
            f'{bg}{stars(rng, w, 8, 240, 70)}{banners}{tables}<rect y="262" width="{w}" height="{h - 262}" fill="#11131c"/>'
            + "".join(candles) + sig + f'<rect x="{w / 2 - sw / 2:.0f}" y="180" width="{sw:.0f}" height="1.5" fill="url(#bronze)"/>'
            + sparkle(w // 2, 181, 5, BRONZE_HI) + frame(w, h))
    css = "@keyframes float{to{transform:translateY(-10px)}}@keyframes flick{50%{opacity:.6}}@keyframes tw{50%{opacity:.15}}"
    return svg(w, h, body, css, "aryanigma", "Signed aryanigma in a great hall under an enchanted night ceiling, with floating candles and banners.")


def build():
    files = {f"class-{c[0]}.svg": classroom(*c) for c in CLASSES}
    files.update({"wand-shop.svg": wand_shop(), "hourglasses.svg": hourglasses(), "train.svg": train(),
                  "duel.svg": duel(), "great-hall.svg": great_hall()})
    return files
