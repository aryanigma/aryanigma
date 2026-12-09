"""Build the hero: a frost dragon on a castle wall lights a brazier with blue fire, under a winter moon.

Run: python scripts/build_profile.py   (needs fonttools; output is deterministic)
"""

from pathlib import Path
import random

from pixel import rects, swap
from sprites import BLUE_FIRE, MOUTH, WARM_FIRE, balance, body, brazier, breath, cart, flame, hourglass, raven, tail, town, wing
from typeset import outline

ASSETS = Path(__file__).resolve().parents[1] / "assets"

NIGHT, NIGHT2 = "#0f1220", "#1b2030"
BRONZE, BRONZE_HI, BRONZE_LO = "#c9a24a", "#ecd08a", "#8a6a24"
EMBER, FLAME, CRIMSON = "#ff9a2e", "#ffd05a", "#5e1717"
PALE, MUTED = "#e6e1d3", "#8b93a3"
ICE = "#9fdcff"

BASE_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, body, css="", title="", desc=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
        f"<style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def gradients():
    return (f'<linearGradient id="bronze" x2="0" y2="1"><stop stop-color="{BRONZE_HI}"/><stop offset="1" stop-color="{BRONZE}"/></linearGradient>'
            '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>')


def sparkle(x, y, r, fill, extra=""):
    return (f'<path d="M{x} {y - r}L{x + r * .28:.1f} {y - r * .28:.1f}L{x + r} {y}L{x + r * .28:.1f} {y + r * .28:.1f}'
            f'L{x} {y + r}L{x - r * .28:.1f} {y + r * .28:.1f}L{x - r} {y}L{x - r * .28:.1f} {y - r * .28:.1f}Z" fill="{fill}" {extra}/>')


# ------------------------------------------------------------------ scene

SLOTS, CYCLE = 64, 8.0  # the breath timeline: 64 slots of 1/8 s


def timeline(spans, default):
    """Slot -> frame index from {(start, end): frame or [frames to alternate]}."""
    order = [default] * SLOTS
    for (a, b), f in spans.items():
        for k in range(a, b):
            order[k] = f[(k - a) % len(f)] if isinstance(f, list) else f
    return order


def scenery(rng, w):
    stars = "".join(
        sparkle(round(rng.uniform(20, w - 20)), round(rng.uniform(16, 230)), rng.choice((3, 4, 6)), "#e8d9a8",
                f'opacity="{rng.uniform(.4, .9):.2f}" style="animation:tw {rng.uniform(2.5, 6):.1f}s ease-in-out {-rng.uniform(0, 6):.1f}s infinite"')
        if rng.random() < .25 else
        f'<rect x="{rng.uniform(0, w):.0f}" y="{rng.uniform(0, 260):.0f}" width="2" height="2" fill="#cfd8e6" opacity="{rng.uniform(.25, .7):.2f}"/>'
        for _ in range(70)
    )
    moon = (
        '<circle cx="1040" cy="104" r="120" fill="url(#halo)"/>'
        '<circle cx="1040" cy="104" r="44" fill="url(#moon)"/>'
        '<g fill="#9fb3c8" opacity=".35"><circle cx="1026" cy="92" r="7"/><circle cx="1054" cy="118" r="9"/><circle cx="1050" cy="86" r="4"/><circle cx="1022" cy="120" r="4"/></g>'
        '<ellipse cx="1000" cy="150" rx="110" ry="7" fill="#2a3246" opacity=".8"/>'
    )
    hills = (
        '<path d="M0 330C140 250 260 240 400 290S640 230 760 268S1000 220 1200 280V500H0Z" fill="#232b3b"/>'
        '<path d="M0 330C140 250 260 240 400 290S640 230 760 268S1000 220 1200 280" fill="none" stroke="#3e4a62" stroke-width="5" stroke-linecap="round"/>'
        '<path d="M0 372C180 320 330 330 520 356S860 318 1200 350V500H0Z" fill="#1b2230"/>'
    )
    trees = "".join(
        f'<path d="M{x} {y - h}L{x + h * .34:.0f} {y}H{x - h * .34:.0f}Z M{x} {y - h * 1.2:.0f}L{x + h * .22:.0f} {y - h * .5:.0f}H{x - h * .22:.0f}Z" fill="#17322f"/>'
        f'<path d="M{x} {y - h * 1.2:.0f}L{x + h * .1:.0f} {y - h * .95:.0f}H{x - h * .1:.0f}Z" fill="#dfe8f0" opacity=".8"/>'
        for x, y, h in ((70, 372, 54), (112, 368, 72), (150, 374, 46), (1120, 362, 60), (1160, 366, 44), (610, 356, 40), (640, 352, 52))
    )
    return stars + moon + hills + trees


def wall(w):
    top = 420
    blocks = []
    for row, y in enumerate(range(top + 14, 500, 22)):
        off = 0 if row % 2 else 34
        for x in range(-off, w, 68):
            blocks.append(f'<rect x="{x + 2}" y="{y + 2}" width="64" height="18" rx="2" fill="#2b303c"/>')
    merlons = "".join(f'<rect x="{x}" y="{top - 34}" width="46" height="36" rx="2" fill="#2f3542"/><rect x="{x}" y="{top - 34}" width="46" height="5" rx="2" fill="#4a5265"/>'
                      for x in (40, 128, 1100))
    return (f'<rect y="{top}" width="{w}" height="{500 - top}" fill="#1c2029"/>{"".join(blocks)}'
            f'<rect y="{top}" width="{w}" height="14" fill="#3a4152"/><rect y="{top}" width="{w}" height="4" fill="#5a6378"/>{merlons}')


def dragon_and_fire():
    s = 6
    dx, dy = 330, 420 - 45 * s
    wings, wing_css = swap([rects(wing(i)) for i in range(3)], [0, 1, 0, 2], 1.6, "wg")
    tails, tail_css = swap([rects(tail(i)) for i in range(3)], [0, 1, 2, 1], 2.8, "tl")
    dragon = (f'<g transform="translate({dx} {dy}) scale({s})" shape-rendering="crispEdges">'
              f'{tails}{rects(body())}{wings}</g>')
    # breath: grows, roars (two alternating frames), fades; aimed down at the brazier
    frames = ["", breath(10, 1), breath(24, 2), breath(42, 3), breath(42, 4), breath(38, 5, fade=True)]
    frames = [rects(f) if f else "" for f in frames]
    order = timeline({(34, 35): 1, (35, 36): 2, (36, 52): [3, 4], (52, 54): 5}, 0)
    fire, fire_css = swap(frames, order, CYCLE, "br")
    mx, my = dx + (MOUTH[0] + 1) * s, dy + MOUTH[1] * s
    breath_svg = f'<g transform="translate({mx} {my}) rotate(27) scale({s})" shape-rendering="crispEdges">{fire}</g>'
    # brazier: warm flicker until the breath lands, then cold blue fire for a while
    bx, by, bs = 935, 420 - 12 * 5, 5
    warm = [rects({(x + 8, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k, 7).items()}) for k in (1, 2)]
    cold = [rects({(x + 8, y + 1): c for (x, y), c in flame(BLUE_FIRE[1:], k, 13).items()}) for k in (3, 4)]
    border = timeline({(38, 62): [2, 3]}, 0)
    border = [f if f >= 2 else k % 2 for k, f in enumerate(border)]
    bflame, bflame_css = swap(warm + cold, border, CYCLE, "bz")
    braz = f'<g transform="translate({bx} {by}) scale({bs})" shape-rendering="crispEdges">{rects(brazier())}{bflame}</g>'
    glow = (f'<ellipse cx="{bx + 40}" cy="{by}" rx="150" ry="90" fill="url(#coldglow)" class="cold"/>'
            f'<ellipse cx="{bx + 40}" cy="{by}" rx="70" ry="44" fill="url(#warmglow)" class="warm"/>')
    k0, k1 = 38 / SLOTS * 100, 62 / SLOTS * 100
    css = (wing_css + tail_css + fire_css + bflame_css
           + f".cold{{animation:cold {CYCLE}s infinite}}@keyframes cold{{0%,{k0 - 1:.1f}%{{opacity:0}}{k0 + 2:.1f}%,{k1 - 4:.1f}%{{opacity:1}}{k1 + 2:.1f}%,100%{{opacity:0}}}}"
           + f".warm{{animation:warm {CYCLE}s infinite}}@keyframes warm{{0%,{k0 - 1:.1f}%,{k1 + 2:.1f}%,100%{{opacity:1}}{k0 + 2:.1f}%,{k1 - 4:.1f}%{{opacity:0}}}}")
    return glow + dragon + braz + breath_svg, css


def snow(rng, w, h):
    out, css = [], []
    for layer, (count, size, speed, op) in enumerate(((50, 3, 20, .5), (26, 4, 13, .8))):
        flakes = "".join(
            f'<rect x="{x:.0f}" y="{y:.0f}" width="{size}" height="{size}"/><rect x="{x:.0f}" y="{y - h:.0f}" width="{size}" height="{size}"/>'
            for x, y in ((rng.uniform(0, w + 60), rng.uniform(0, h)) for _ in range(count)))
        css.append(f"@keyframes fall{layer}{{to{{transform:translate(-60px,{h}px)}}}}")
        out.append(f'<g fill="#eef3f8" opacity="{op}" style="animation:fall{layer} {speed}s linear infinite">{flakes}</g>')
    return "".join(out), "".join(css)


def hero():
    rng = random.Random(29)
    w, h = 1200, 500
    title, tw = outline("ARYAN ALI KHAN", 64, 92, 50, tracking=7)
    sub, _ = outline("SYSTEMS THAT KEEP RUNNING AFTER DARK", 64, 150, 15, tracking=3.2)
    beast, beast_css = dragon_and_fire()
    birds, bird_css = swap([rects(raven(0)), rects(raven(1))], [0] * 9 + [1], 4.2, "rv")
    flakes, snow_css = snow(rng, w, h)
    body_svg = f"""<defs>{gradients()}
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient>
<radialGradient id="moon" cx=".4" cy=".38"><stop stop-color="#f6fbff"/><stop offset="1" stop-color="#c3d3e2"/></radialGradient>
<radialGradient id="halo"><stop stop-color="{ICE}" stop-opacity=".22"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>
<radialGradient id="coldglow"><stop stop-color="{ICE}" stop-opacity=".45"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient>
<radialGradient id="warmglow"><stop stop-color="{EMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{scenery(rng, w)}
{wall(w)}
<g transform="translate(140 344) scale(4)" shape-rendering="crispEdges">{birds}</g>
{beast}
{flakes}
<path d="{title}" fill="{PALE}"/>
<rect x="64" y="114" width="{tw:.0f}" height="2" fill="url(#bronze)"/>
{sparkle(round(64 + tw / 2), 115, 6, BRONZE_HI)}
<path d="{sub}" fill="{MUTED}"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>"""
    css = beast_css + bird_css + snow_css + "@keyframes tw{50%{opacity:.15}}"
    desc = ("Aryan Ali Khan: systems that keep running after dark. On a castle wall under a winter moon, a pixel frost "
            "dragon beats its wings and breathes blue fire into a brazier while a raven watches and snow falls.")
    return svg(w, h, body_svg, css, "Aryan Ali Khan", desc)


# ------------------------------------------------------------------ section plates, project cards, footer

def text(s, x, y, size, fill, anchor="start", tracking=0.0, face="label"):
    d, w = outline(s, x, y, size, anchor, tracking, face)
    return f'<path d="{d}" fill="{fill}"/>', w


def plate(numeral, label):
    """Section header: numeral, spaced caps, gold rules either side meeting at small diamonds."""
    w, h = 1200, 110
    t, tw = text(label, w / 2, 70, 26, PALE, "middle", 8)
    n, _ = text(numeral, w / 2, 34, 15, BRONZE, "middle", 4)
    half = tw / 2 + 36
    rules = "".join(
        f'<rect x="{x0:.0f}" y="61" width="{x1 - x0:.0f}" height="2" fill="url(#bronze)" opacity=".8"/>'
        f'<rect x="{xd - 4:.0f}" y="58" width="8" height="8" transform="rotate(45 {xd:.0f} 62)" fill="{BRONZE_HI}"/>'
        for x0, x1, xd in ((120, w / 2 - half, w / 2 - half + 10), (w / 2 + half, w - 120, w / 2 + half - 10)))
    body = f"<defs>{gradients()}</defs>{n}{t}{rules}"
    return svg(w, h, body, "", f"{numeral} {label}", "")


PROJECTS = (
    ("chronorift", "CHRONORIFT", ["A turn-based RPG run as", "three processes that share", "memory and wait their turn."], "C++  ·  LINUX  ·  IPC"),
    ("aval", "AVAL SYSTEMS", ["Reconciliation that matches", "the sure things, weighs the", "rest, and asks a person."], "JAVA  ·  PGVECTOR  ·  OLLAMA"),
    ("citymind", "CITYMIND", ["A city that plans its routes", "and plans them again when", "a street closes."], "PYTHON  ·  D* LITE  ·  PIXIJS"),
)


def card(key, name, lines, tags):
    w, h = 400, 520
    if key == "chronorift":
        icon, css = swap([rects(hourglass(i)) for i in range(4)], [0, 1, 2, 3, 3, 3], 3.6, "hg")
    elif key == "aval":
        icon, css = swap([rects(balance(t)) for t in (-1, 0, 1)], [0, 0, 1, 2, 2, 1], 4.2, "bl")
    else:
        towns, css = swap([rects(town(i)) for i in (1, 2, 3)], [0, 1, 2], 3.0, "tw")
        carts, css2 = swap([rects(cart(0)), rects(cart(1))], [0, 1], .5, "ct")
        icon = (towns + f'<g style="animation:drive 6s linear infinite"><g transform="translate(0 24.2) scale(.45)">{carts}</g></g>')
        css += css2 + "@keyframes drive{from{transform:translateX(-6px)}to{transform:translateX(42px)}}"
    title, tw = text(name, w / 2, 330, 24, PALE, "middle", 5)
    body_lines = "".join(text(l, w / 2, 378 + i * 27, 18, MUTED, "middle", 0, "italic")[0] for i, l in enumerate(lines))
    tag, _ = text(tags, w / 2, 482, 12, BRONZE, "middle", 2.5)
    body = (f"<defs>{gradients()}"
            f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="{NIGHT2}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="6" fill="url(#sky)"/>'
            f'<ellipse cx="{w / 2}" cy="250" rx="120" ry="10" fill="#0a0d16" opacity=".6"/>'
            f'<g transform="translate(40 30) scale(8)" shape-rendering="crispEdges">{icon}</g>'
            f'{title}<rect x="{w / 2 - tw / 2:.0f}" y="344" width="{tw:.0f}" height="1.5" fill="url(#bronze)" opacity=".7"/>'
            f'{body_lines}{tag}'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="6" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>')
    return svg(w, h, body, css, name.title(), f"{name.title()}: {' '.join(lines)} Built with {tags.title()}.")


def footer():
    rng = random.Random(5)
    w, h = 1200, 200
    warm = [rects({(x + 8, y + 1): c for (x, y), c in flame(WARM_FIRE[1:], k, 7).items()}) for k in (1, 2)]
    fl, fl_css = swap(warm, [0, 1], .5, "ff")
    birds, bird_css = swap([rects(raven(0)), rects(raven(1))], [0] * 7 + [1], 3.4, "fr")
    sig, sw = text("aryanigma", w / 2, 92, 46, PALE, "middle", 1, "italic")
    flakes, snow_css = snow(rng, w, h)
    body = (f"<defs>{gradients()}"
            f'<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT2}"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>'
            f'<radialGradient id="warmglow"><stop stop-color="{EMBER}" stop-opacity=".35"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
            f'<rect y="160" width="{w}" height="40" fill="#1c2029"/><rect y="160" width="{w}" height="4" fill="#5a6378"/>'
            f'{sig}<rect x="{w / 2 - sw / 2:.0f}" y="112" width="{sw:.0f}" height="1.5" fill="url(#bronze)"/>'
            + sparkle(w // 2, 113, 5, BRONZE_HI)
            + f'<ellipse cx="1012" cy="128" rx="70" ry="40" fill="url(#warmglow)"/>'
            f'<g transform="translate(972 100) scale(5)" shape-rendering="crispEdges">{rects(brazier())}{fl}</g>'
            f'<g transform="translate(160 112) scale(4)" shape-rendering="crispEdges">{birds}</g>'
            + flakes)
    return svg(w, h, body, fl_css + bird_css + snow_css, "aryanigma", "Signed aryanigma, beside a lit brazier and a raven on the wall.")


def main():
    files = {"hero.svg": hero(), "footer.svg": footer(),
             "plate-hoard.svg": plate("I", "THE HOARD"), "plate-work.svg": plate("II", "THE WORK"),
             "plate-armory.svg": plate("III", "THE ARMORY")}
    for p in PROJECTS:
        files[f"card-{p[0]}.svg"] = card(*p)
    for name, text_ in files.items():
        (ASSETS / name).write_text(text_, encoding="utf-8", newline="\n")
        print(f"{name:22} {len(text_) / 1024:6.1f} KB")


if __name__ == "__main__":
    main()
