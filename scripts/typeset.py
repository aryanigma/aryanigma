"""Turn text into SVG outline paths with Caudex Bold (SIL OFL, see fonts/OFL.txt) so it renders identically everywhere."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT = TTFont(Path(__file__).with_name("fonts") / "Caudex-Bold.ttf")
CMAP, GLYPHS, HMTX = FONT.getBestCmap(), FONT.getGlyphSet(), FONT["hmtx"]
UPM = FONT["head"].unitsPerEm


def outline(text, x, y, size, anchor="start", tracking=0.0):
    """Return (path d, width). `tracking` is extra space between letters in px."""
    scale = size / UPM
    names = [CMAP.get(ord(c), CMAP[32]) for c in text]
    widths = [HMTX[n][0] * scale + tracking for n in names]
    width = sum(widths) - tracking
    cursor = x - width * {"start": 0, "middle": .5, "end": 1}[anchor]
    pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.1f}")
    for name, w in zip(names, widths):
        GLYPHS[name].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += w
    return pen.getCommands(), width
