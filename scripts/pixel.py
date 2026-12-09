"""Tiny pixel-art kit: paint shapes onto a cell grid, then auto-outline, light from the top-left, and emit SVG rects."""

import math

OUTLINE = "#0a0e16"
# material: (base, highlight, shade)
MATS = {
    "b": ("#5b7fa6", "#87aacd", "#3e5c7e"),  # frost scales
    "f": ("#3b5374", "#4d6a8e", "#2a3d57"),  # far limbs
    "y": ("#d3dfe9", "#eef4f9", "#a5b8cb"),  # belly plates
    "w": ("#e9e1cf", "#ffffff", "#b3a891"),  # horns, claws
    "m": ("#2c4669", "#3d5e87", "#1f3452"),  # wing membrane
    "n": ("#7fa2c8", "#a9c7e4", "#5a7ea4"),  # wing bones
    "e": ("#8ff3ff", "#d8fdff", "#8ff3ff"),  # eye
    "k": ("#0b0f18", "#0b0f18", "#0b0f18"),  # pupil, nostril
    "r": ("#26262b", "#3a3a42", "#17171b"),  # raven
    "g": ("#e2b54a", "#ffe39a", "#a77a22"),  # gold
    "s": ("#6d6a72", "#8f8c95", "#4c4a52"),  # stone / iron
    "d": ("#7a5230", "#9c6c40", "#553820"),  # wood
    "a": ("#e9c46a", "#f6dc93", "#c79a3c"),  # sand
    "i": ("#3c5670", "#5d7c99", "#2b3f54"),  # glass
    "c": ("#a33a2a", "#cf5a40", "#74251a"),  # red paint
    "l": ("#3b3550", "#4d4669", "#2a2540"),  # dusk stone
}


class Canvas:
    def __init__(self, w, h, ox=0, oy=0):
        """ox, oy shift every shape, so sprites can be drawn in their own coordinates with a margin."""
        self.w, self.h, self.cells, self.ox, self.oy = w, h, {}, ox, oy

    def put(self, x, y, m):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.cells[(x, y)] = m

    def ellipse(self, cx, cy, rx, ry, m):
        cx, cy = cx + self.ox, cy + self.oy
        for y in range(self.h):
            for x in range(self.w):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.put(x, y, m)
        return self

    def poly(self, pts, m):
        pts = [(x + self.ox, y + self.oy) for x, y in pts]
        for y in range(self.h):
            for x in range(self.w):
                px, py, inside = x + .5, y + .5, False
                for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                    if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
                        inside = not inside
                if inside:
                    self.put(x, y, m)
        return self

    def line(self, a, b, r, m):
        """Thick line: every cell within r of the segment ab."""
        (ax, ay), (bx, by) = (a[0] + self.ox, a[1] + self.oy), (b[0] + self.ox, b[1] + self.oy)
        L = max(math.hypot(bx - ax, by - ay), 1e-9)
        for y in range(self.h):
            for x in range(self.w):
                px, py = x + .5, y + .5
                t = max(0, min(1, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L ** 2))
                if math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay)) <= r:
                    self.put(x, y, m)
        return self

    def colours(self, outline=True, plates=()):
        """Resolve materials to colours: top edges lit, bottom edges shaded, plus a 1px outline."""
        out = {}
        filled = self.cells
        for (x, y), m in filled.items():
            base, hi, lo = MATS[m]
            col = base
            if (x, y - 1) not in filled or (x - 1, y) not in filled and (x, y - 1) not in filled:
                col = hi
            if (x, y + 1) not in filled or (x + 1, y) not in filled:
                col = lo
            if m in plates and y % 2 == 0 and col == base:
                col = lo  # belly plates read as stripes
            out[(x, y)] = col
        if outline:
            for (x, y) in list(filled):
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if (nx, ny) not in filled:
                        out.setdefault((nx, ny), OUTLINE)
        return out


def rects(colours, ox=0, oy=0):
    """Merge horizontal runs of one colour into single rects (cells are 1x1 units)."""
    rows = {}
    for (x, y), c in colours.items():
        rows.setdefault(y, {})[x] = c
    out = []
    for y, row in sorted(rows.items()):
        xs = sorted(row)
        start = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is not None and x == prev + 1 and row[x] == row[start]:
                prev = x
                continue
            out.append(f'<rect x="{start + ox}" y="{y + oy}" width="{prev - start + 1}" height="1" fill="{row[start]}"/>')
            if x is not None:
                start = prev = x
    return "".join(out)


def swap(frames, order, dur, cls):
    """Hard-cut frame swap: exactly one frame visible at a time (each frame is SVG markup)."""
    n = len(order)
    css, groups = [], []
    for i, frame in enumerate(frames):
        on = [k for k, f in enumerate(order) if f == i]
        if not on:
            continue
        stops = []
        for k in range(n):
            stops.append(f"{k / n * 100:.3f}%{{opacity:{1 if k in on else 0}}}")
        css.append(f"@keyframes {cls}{i}{{{''.join(stops)}100%{{opacity:{1 if 0 in on else 0}}}}}")
        groups.append(f'<g opacity="{1 if order[0] == i else 0}" style="animation:{cls}{i} {dur}s step-end infinite">{frame}</g>')
    return "".join(groups), "".join(css)
