"""Turn text into SVG outline paths with Fraunces (SIL OFL, see fonts/OFL.txt) so it renders identically everywhere."""
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FILES = {"label": "Fraunces-Label.ttf", "text": "Fraunces-Text.ttf", "italic": "Fraunces-Italic.ttf", "bold": "Fraunces-Bold.ttf"}


@lru_cache(None)
def font(face):
    f = TTFont(Path(__file__).with_name("fonts") / FILES[face])
    return f.getBestCmap(), f.getGlyphSet(), f["hmtx"], f["head"].unitsPerEm


def outline(text, x, y, size, anchor="start", tracking=0.0, face="label"):
    """Return (path d, width). `tracking` is extra space between letters in px."""
    cmap, glyphs, hmtx, upm = font(face)
    scale = size / upm
    names = [cmap.get(ord(c), cmap[32]) for c in text]
    widths = [hmtx[n][0] * scale + tracking for n in names]
    width = sum(widths) - tracking
    cursor = x - width * {"start": 0, "middle": .5, "end": 1}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}")
    for name, w in zip(names, widths):
        glyphs[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += w
    return pen.getCommands(), width
