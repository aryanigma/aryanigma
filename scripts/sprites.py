"""Original pixel sprites: a frost dragon perched on a wall, its wing and tail poses, blue breath, a raven, a brazier."""

import math
import random

from pixel import OUTLINE, Canvas

W, H = 76, 48     # dragon sheet, in cells
OX, OY = 14, 6    # margin so the tail and raised wing fit
MOUTH = (57 + OX, 11 + OY)


def body():
    c = Canvas(W, H, OX, OY)
    # far legs first, in shadow
    c.line((17, 30), (15, 37), 1.6, "f").ellipse(16.5, 37.6, 3, 1.2, "f")
    c.line((39, 29), (41, 37), 1.4, "f").ellipse(42, 37.6, 2.6, 1.1, "f")
    # back spikes
    for x, y in ((18, 21), (23, 19.5), (28, 19), (33, 18.5), (37.5, 14), (41, 9.5)):
        c.poly([(x - 1.6, y + 1.5), (x - .5, y - 2.2), (x + 1.4, y + 1.5)], "f")
    c.ellipse(27, 27, 12, 7.5, "b").ellipse(19, 28, 6.5, 7, "b").ellipse(36, 25, 6, 6.5, "b")
    c.poly([(32, 22), (38, 13), (43, 8), (47, 9.5), (44, 17), (42, 28)], "b")
    c.ellipse(47, 9, 5, 4.2, "b").poly([(47, 6.2), (55, 8), (57.2, 10.6), (55.5, 12.8), (48, 13)], "b")
    # belly plates down the throat and under the body
    c.poly([(39.5, 27), (42, 19), (45, 12.5), (47, 13), (45, 19.5), (42.5, 28)], "y")
    c.ellipse(29, 32, 8.5, 2.6, "y")
    c.poly([(48, 11.6), (55.5, 11.4), (54.5, 12.9), (48, 13)], "y")
    # near legs
    c.ellipse(19, 29, 6, 6, "b").line((19.5, 32), (18.5, 37), 1.9, "b").ellipse(20, 37.6, 3.4, 1.3, "b")
    c.line((36.5, 28), (37.5, 37), 1.7, "b").ellipse(38.7, 37.6, 2.8, 1.2, "b")
    for x in (22.5, 20.5, 41, 39):
        c.put(int(x) + OX, 38 + OY, "w")
    # horns swept back, eye, nostril, mouth line
    c.line((44.5, 6), (39.5, 0.5), .9, "w").line((47, 5.6), (44, 0), .8, "w")
    c.put(48 + OX, 8 + OY, "e")
    c.put(49 + OX, 8 + OY, "e")
    c.put(55 + OX, 9 + OY, "k")
    for x in range(50, 56):
        c.put(x + OX, 11 + OY, "k")
    return c.colours(plates="y")


WING_POSES = (
    dict(E=(27, 11), Wr=(24, 2), T=[(13, 2), (13, 9), (18, 15)]),
    dict(E=(25, 13), Wr=(18, 6), T=[(6, 8), (8, 14), (15, 18)]),
    dict(E=(29, 9), Wr=(30, -2), T=[(19, -4), (16, 4), (19, 12)]),
)


def wing(i):
    p = WING_POSES[i]
    c = Canvas(W, H, OX, OY)
    S, back = (31, 21), (22, 21)
    pts = [S, p["E"], p["Wr"], p["T"][0]]
    tips = p["T"] + [back]
    for a, b in zip(tips, tips[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        pts += [(mx + (S[0] - mx) * .28, my + (S[1] - my) * .28), b]
    c.poly(pts, "m")
    c.line(S, p["E"], 1.1, "n").line(p["E"], p["Wr"], .9, "n")
    for t in p["T"]:
        c.line(p["Wr"], t, .55, "n")
    c.put(p["Wr"][0] + OX, p["Wr"][1] + OY - 1, "w")  # wrist claw
    return c.colours()


TAIL_POSES = ((-8, 24), (-9, 31), (-6, 36))


def tail(i):
    c = Canvas(W, H, OX, OY)
    tip = TAIL_POSES[i]
    a, ctrl, b = (14, 29), (2, 34 if i != 2 else 38), tip
    n = 24
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        q = lambda t: ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * ctrl[0] + t * t * b[0],
                       (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * ctrl[1] + t * t * b[1])
        c.line(q(t0), q(t1), 2.6 - 1.8 * t0, "b")
    dx, dy = b[0] - ctrl[0], b[1] - ctrl[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    c.poly([(b[0] - uy * 2.4, b[1] + ux * 2.4), (b[0] + ux * 3.5, b[1] + uy * 3.5), (b[0] + uy * 2.4, b[1] - ux * 2.4),
            (b[0] - ux * 1, b[1] - uy * 1)], "f")
    return c.colours()


BLUE_FIRE = ("#ffffff", "#c9f7ff", "#6fd6ff", "#2f86da", "#1d4f9c")
WARM_FIRE = ("#fff3c4", "#ffd05a", "#ff9a2e", "#e0561f", "#8a2a12")


def breath(length, seed, fade=False):
    """Pixel flame cone heading right from (0,0); returns {cell: colour}."""
    rng = random.Random(seed)
    out = {}
    for x in range(length):
        t = x / max(length - 1, 1)
        half = 1 + 6.5 * math.sin(min(t, .92) / .92 * math.pi * .62) + rng.uniform(-.8, .8)
        if t > .85:
            half *= (1 - t) / .15 + .2
        drift = math.sin(x * .45 + seed) * 1.2 * t
        for y in range(-9, 10):
            d = abs(y - drift) / max(half, .5)
            if d > 1 or (d > .8 and rng.random() < .25):
                continue
            band = 0 if d < .25 and t < .7 else 1 if d < .45 else 2 if d < .7 else 3 if d < .9 else 4
            if fade:
                band = min(4, band + 2)
                if rng.random() < .35:
                    continue
            out[(x, y)] = BLUE_FIRE[band]
    for _ in range(length // 3):  # loose sparks past the tip
        out[(length + rng.randint(0, 6), rng.randint(-7, 7))] = rng.choice(BLUE_FIRE[1:3])
    return out


def raven(i):
    c = Canvas(14, 12)
    c.ellipse(6, 7, 4, 3.2, "r").ellipse(9.5, 4, 2.4, 2.2, "r")
    c.poly([(11, 3.4), (13.8, 4.4), (11, 5.2)], "s")  # beak
    c.poly([(2.5, 6), (-0.5, 8.5) if i == 0 else (0, 5), (3, 8.5)], "r")  # tail feathers
    c.line((5, 10), (5, 11.4), .5, "s").line((7, 10), (7, 11.4), .5, "s")
    col = c.colours()
    col[(10, 3)] = "#d8f6ff" if i == 0 else OUTLINE  # blink
    return col


def flame(cols, seed, height):
    """Small brazier flame, base at (0,0) going up."""
    rng = random.Random(seed)
    out = {}
    for y in range(height):
        t = y / height
        half = 3.6 * (1 - t) ** .8 + rng.uniform(-.5, .5)
        sway = math.sin(y * .7 + seed) * t * 1.3
        for x in range(-5, 6):
            d = abs(x - sway) / max(half, .4)
            if d <= 1:
                out[(x, -y)] = cols[0 if d < .3 and t < .5 else 1 if d < .55 else 2 if d < .8 else 3]
    return out


def brazier():
    c = Canvas(16, 12)
    c.poly([(1, 1), (15, 1), (12, 5), (4, 5)], "s").line((8, 5), (8, 9), 1, "s").poly([(4, 11.5), (12, 11.5), (10, 9), (6, 9)], "s")
    return c.colours()


# ------------------------------------------------------------------ project icons (40 x 30 cells)

def hourglass(frame, frames=4):
    """Sand runs from the top bulb to the bottom one over `frames` frames."""
    c = Canvas(40, 30)
    t = frame / (frames - 1)
    c.poly([(13, 4), (27, 4), (21, 14.5), (19, 14.5)], "i").poly([(19, 15.5), (21, 15.5), (27, 26), (13, 26)], "i")
    top = 4.8 + 8.5 * t  # sand surface sinks in the top bulb
    if t < 1:
        c.poly([(13 + (top - 4) * .6, top), (27 - (top - 4) * .6, top), (21, 14.5), (19, 14.5)], "a")
    pile = 26 - 8 * t
    c.poly([(14, 26), (26, 26), (26 - (26 - pile) * .3, pile + 2), (20, pile), (14 + (26 - pile) * .3, pile + 2)], "a")
    if t < 1:
        c.line((20, 15), (20, 25), .45, "a")
    c.ellipse(20, 3, 10, 1.6, "d").ellipse(20, 27, 10, 1.6, "d")
    c.line((11.5, 3), (11.5, 27), .8, "d").line((28.5, 3), (28.5, 27), .8, "d")
    return c.colours()


def balance(tilt):
    """A balance: beam tilted -1, 0 or 1; the heavier pan holds coins."""
    c = Canvas(40, 30)
    c.line((20, 6), (20, 26), 1, "g").poly([(14, 28), (26, 28), (23, 25), (17, 25)], "g")
    lx, ly, rx, ry = 7, 8 + 2 * tilt, 33, 8 - 2 * tilt
    c.line((lx, ly), (rx, ry), .8, "g").ellipse(20, 6, 1.6, 1.6, "g")
    for px, py in ((lx, ly), (rx, ry)):
        c.line((px, py), (px - 4, py + 9), .3, "s").line((px, py), (px + 4, py + 9), .3, "s")
        c.poly([(px - 6, py + 9), (px + 6, py + 9), (px + 4, py + 11.5), (px - 4, py + 11.5)], "g")
    heavy = (lx, ly) if tilt > 0 else (rx, ry)
    if tilt:
        c.ellipse(heavy[0] - 1.5, heavy[1] + 7.8, 2, 1.4, "a").ellipse(heavy[0] + 1.8, heavy[1] + 7.6, 2, 1.4, "a")
    else:
        c.ellipse(lx, ly + 7.8, 2, 1.4, "a").ellipse(rx, ry + 7.8, 2, 1.4, "a")
    return c.colours()


def town(lit):
    """Three houses and a tower; window pattern changes with `lit`."""
    c = Canvas(40, 30)
    for x0, w, h, roof in ((3, 9, 9, "c"), (13, 8, 14, "l"), (23, 7, 20, "l"), (31, 7, 10, "c")):
        c.poly([(x0, 26), (x0 + w, 26), (x0 + w, 26 - h), (x0, 26 - h)], "l" if roof == "c" else "s")
        c.poly([(x0 - 1, 26 - h), (x0 + w + 1, 26 - h), (x0 + w / 2, 26 - h - 4)], roof)
    col = c.colours()
    rng = random.Random(lit)
    for x0, w, h, _ in ((3, 9, 9, ""), (13, 8, 14, ""), (23, 7, 20, ""), (31, 7, 10, "")):
        for yy in range(26 - h + 2, 25, 3):
            for xx in range(x0 + 2, x0 + w - 1, 3):
                col[(xx, yy)] = "#ffd05a" if rng.random() < .55 else "#232030"
    for x in range(0, 40):
        col[(x, 27)] = "#2a2f3c"
        col[(x, 28)] = "#3a4152" if x % 4 else "#e6e1d3"
    return col


def cart(frame):
    c = Canvas(10, 7)
    c.poly([(1, 1), (9, 1), (9, 4.5), (1, 4.5)], "c").ellipse(3, 5.2, 1.3, 1.3, "s").ellipse(7, 5.2, 1.3, 1.3, "s")
    col = c.colours()
    col[(9 if frame else 8, 2)] = "#fff3c4"
    return col
