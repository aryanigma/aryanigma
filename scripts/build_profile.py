"""Build the static hero for the profile README: a moonlit keep, falling snow, and a dragon that breathes fire.

Run: python scripts/build_profile.py   (needs fonttools; output is deterministic)
"""

from pathlib import Path
import random

from typeset import outline

ASSETS = Path(__file__).resolve().parents[1] / "assets"

NIGHT, NIGHT2 = "#070a0f", "#16202d"
BRONZE, BRONZE_HI, BRONZE_LO = "#c8a165", "#f2dcaa", "#6f5129"
EMBER, FLAME, CRIMSON = "#ff6a1a", "#ffd88a", "#5e1717"
PALE, MUTED = "#d9d4c7", "#7f8a99"

BASE_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(w, h, body, css="", title="", desc=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
        f"<style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def gradients():
    return f"""<linearGradient id="bronze" x2="0" y2="1"><stop stop-color="{BRONZE_HI}"/><stop offset=".55" stop-color="{BRONZE}"/><stop offset="1" stop-color="{BRONZE_LO}"/></linearGradient>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="haze" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""


def ridge(rng, y_base, amp, rough, w=1200, step=8):
    """Jagged mountain line by midpoint displacement; returns a closed path to the bottom."""
    n = 2 ** 7
    pts = [0.0] * (n + 1)
    pts[0], pts[n] = rng.uniform(-1, 1), rng.uniform(-1, 1)
    size, scale = n, 1.0
    while size > 1:
        half = size // 2
        for i in range(half, n, size):
            pts[i] = (pts[i - half] + pts[i + half]) / 2 + rng.uniform(-1, 1) * scale
        size, scale = half, scale * rough
    lo, hi = min(pts), max(pts)
    d = "M0 600" + "".join(f"L{w * i / n:.0f} {y_base - amp * (p - lo) / (hi - lo):.0f}" for i, p in enumerate(pts))
    return d + f"L{w} 600Z"


def pines(rng, x0, x1, y, count, color):
    out = []
    for _ in range(count):
        x, h = rng.uniform(x0, x1), rng.uniform(26, 62)
        b = h * .32
        out.append(f"M{x:.0f} {y - h:.0f}L{x + b:.0f} {y + 2}H{x - b:.0f}Z"
                   f"M{x:.0f} {y - h * 1.15:.0f}L{x + b * .6:.0f} {y - h * .45:.0f}H{x - b * .6:.0f}Z")
    return f'<path d="{"".join(out)}" fill="{color}"/>'


# ------------------------------------------------------------------ keep

def keep(rng):
    """Crenellated keep on a cliff, with flickering windows and a banner on the high tower."""
    cliff = "M840 600L862 430L880 392L905 372L960 360L1040 352L1110 360L1150 380L1200 372V600Z"
    towers = [(915, 40, 120), (958, 64, 92), (1025, 46, 168), (1074, 58, 104), (1135, 36, 76)]
    base = 366
    shapes, windows = [], []
    for x, w, h in towers:
        top = base - h
        merlons = "".join(f"M{x + k:.0f} {top}v-9h6v9" for k in range(0, w - 5, 11))
        shapes.append(f"M{x} {base}V{top}H{x + w}V{base}Z{merlons}")
        for _ in range(max(1, h // 45)):
            wx, wy = x + rng.uniform(8, w - 14), rng.uniform(top + 14, base - 24)
            windows.append(
                f'<rect x="{wx:.0f}" y="{wy:.0f}" width="5" height="9" rx="2.5" fill="{FLAME}" class="win" '
                f'style="animation-delay:-{rng.uniform(0, 5):.1f}s"/>'
            )
    wall = f"M905 {base}V318H1135V{base}Z" + "".join(f"M{x} 318v-7h7v7" for x in range(905, 1135, 14))
    pole = (1048, 198 - 52)
    flags = [
        "M1050 150C1066 144 1078 156 1094 150L1092 172C1078 178 1066 166 1050 172Z",
        "M1050 150C1064 156 1080 146 1096 152L1093 174C1078 168 1064 178 1050 172Z",
        "M1050 150C1068 148 1076 152 1092 146L1094 170C1076 174 1068 170 1050 172Z",
    ]
    flag = (
        f'<path d="M{pole[0]} 198V{pole[1]}" stroke="#05070a" stroke-width="3"/>'
        f'<path fill="{CRIMSON}" d="{flags[0]}"><animate attributeName="d" dur="2.4s" repeatCount="indefinite" '
        f'values="{";".join(flags + flags[:1])}" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1;.4 0 .6 1"/></path>'
    )
    return (
        f'<path d="{cliff}" fill="#090d13"/>'
        f'<path d="{wall}{"".join(shapes)}" fill="#05070a"/>' + flag + "".join(windows)
    )


# ------------------------------------------------------------------ dragon (drawn facing left, mirrored in place)

BODY = (
    "M-150 -28C-140 -36 -122 -40 -110 -40L-100 -50L-76 -64L-90 -42C-80 -40 -64 -34 -52 -26"
    "C-30 -14 -10 -22 10 -20C50 -18 80 -14 110 -8C150 0 190 4 230 -6C260 -14 280 -30 300 -24"
    "L318 -36L313 -16L328 -10L304 -12C280 -12 262 6 232 12C190 22 150 22 112 16"
    "C96 26 88 34 80 42L88 50L70 49L64 38C44 22 20 18 0 14C-10 22 -14 30 -20 36L-12 43L-30 42L-32 30"
    "C-40 14 -52 4 -66 -4C-84 -14 -100 -14 -112 -14L-128 -15C-138 -17 -146 -21 -150 -28Z"
    # dorsal spines
    "M-40 -20L-34 -32L-26 -18ZM-8 -20L-1 -33L6 -20ZM40 -18L48 -31L56 -16ZM90 -12L98 -24L106 -10ZM150 0L158 -11L166 2Z"
)

S, B = (15, -24), (78, -16)
POSES = {
    "up": dict(E=(-5, -85), W=(-25, -160), T=[(-80, -205), (10, -178), (62, -112)]),
    "mid": dict(E=(-12, -60), W=(-45, -110), T=[(-150, -128), (-40, -100), (48, -62)]),
    "down": dict(E=(-14, 14), W=(-48, 56), T=[(-118, 98), (-28, 88), (46, 36)]),
}


def wing(pose):
    p = POSES[pose]
    pts = [p["W"], *p["T"], B]
    d = f"M{S[0]} {S[1]}L{p['E'][0]} {p['E'][1]}L{p['W'][0]} {p['W'][1]}L{p['T'][0][0]} {p['T'][0][1]}"
    for a, b in zip(pts[1:], pts[2:]):  # scalloped membrane, each edge sagging toward the shoulder
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        d += f"Q{mx + (S[0] - mx) * .3:.0f} {my + (S[1] - my) * .3:.0f} {b[0]} {b[1]}"
    bones = f"M{S[0]} {S[1]}L{p['E'][0]} {p['E'][1]}L{p['W'][0]} {p['W'][1]}" + "".join(
        f"M{p['W'][0]} {p['W'][1]}L{t[0]} {t[1]}" for t in p["T"])
    return d + "Z", bones


def flapping(fill, dur, delay, opacity=1, bones=True):
    seq = ["up", "mid", "down", "mid", "up"]
    membranes = ";".join(wing(s)[0] for s in seq)
    bone = ";".join(wing(s)[1] for s in seq)
    anim = (f'dur="{dur}s" begin="{delay}s" repeatCount="indefinite" calcMode="spline" '
            f'keyTimes="0;.3;.5;.7;1" keySplines=".5 0 .5 1;.5 0 .5 1;.5 0 .5 1;.5 0 .5 1"')
    out = f'<path d="{wing("up")[0]}" fill="{fill}" opacity="{opacity}"><animate attributeName="d" values="{membranes}" {anim}/></path>'
    if bones:
        out += (f'<path d="{wing("up")[1]}" fill="none" stroke="#2a1814" stroke-width="3" stroke-linecap="round">'
                f'<animate attributeName="d" values="{bone}" {anim}/></path>')
    return out


FIRE_CYCLE = 7  # seconds between breaths

FIRE_CSS = (
    f".fire{{transform-box:fill-box;transform-origin:100% 50%;animation:breath {FIRE_CYCLE}s infinite}}"
    "@keyframes breath{0%,55%{transform:scaleX(0);opacity:0}61%{transform:scaleX(1);opacity:1}"
    "80%{transform:scaleX(1.06);opacity:1}88%,100%{transform:scaleX(.3);opacity:0}}"
    ".lick{transform-box:fill-box;transform-origin:100% 50%;animation:lick .22s ease-in-out infinite alternate}"
    "@keyframes lick{to{transform:scale(1.04,.86)}}"
    f".flash{{animation:flash {FIRE_CYCLE}s infinite}}"
    "@keyframes flash{0%,57%{opacity:0}63%,80%{opacity:1}92%,100%{opacity:0}}"
    ".win{animation:win 5s ease-in-out infinite}@keyframes win{0%,100%{opacity:.55}40%{opacity:1}70%{opacity:.75}}"
    ".eye{animation:eye 4.5s infinite}@keyframes eye{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
)


def fire(rng):
    """Flame cone pointing left from the snout (-150,-28), in dragon space."""
    sx, sy = -150, -37
    layers = [
        (400, 74, "url(#flameO)", 'filter="url(#soft)"'),
        (370, 46, "url(#flameM)", ""),
        (300, 20, "url(#flameC)", ""),
    ]
    out = []
    for length, spread, fill, extra in layers:
        tip = sx - length
        d = (f"M{sx} {sy - 4}C{sx - length * .3:.0f} {sy - spread * .5:.0f} {tip + 40} {sy - spread:.0f} {tip} {sy - spread * .2:.0f}"
             f"C{tip + 30} {sy + spread * .6:.0f} {sx - length * .35:.0f} {sy + spread * .55:.0f} {sx} {sy + 4}Z")
        out.append(f'<path class="lick" d="{d}" fill="{fill}" {extra}/>')
    sparks = []
    for i in range(14):
        tx, ty = -rng.uniform(220, 420), rng.uniform(-70, 60)
        dur = rng.uniform(.6, 1.1)
        sparks.append(
            f'<circle cx="{sx}" cy="{sy}" r="{rng.uniform(1.5, 3.2):.1f}" fill="{FLAME}" '
            f'style="animation:spark{i} {dur:.2f}s linear {-rng.uniform(0, dur):.2f}s infinite"/>')
        sparks.append(f"@keyframes spark{i}{{from{{transform:none;opacity:1}}to{{transform:translate({tx:.0f}px,{ty:.0f}px);opacity:0}}}}")
    circles = "".join(s for s in sparks if s.startswith("<"))
    css = "".join(s for s in sparks if s.startswith("@"))
    return f'<g class="fire">{"".join(out)}<g>{circles}</g></g>', css


def dragon(rng):
    flames, spark_css = fire(rng)
    defs = (
        f'<linearGradient id="flameO" x1="1" x2="0"><stop stop-color="{FLAME}"/><stop offset=".5" stop-color="{EMBER}"/><stop offset="1" stop-color="{CRIMSON}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="flameM" x1="1" x2="0"><stop stop-color="#fff4d6"/><stop offset=".45" stop-color="{FLAME}"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="flameC" x1="1" x2="0"><stop stop-color="#ffffff"/><stop offset="1" stop-color="{FLAME}" stop-opacity="0"/></linearGradient>'
    )
    body = (
        flapping("#0b0606", 1.5, -.18, .92, bones=False)  # far wing, a beat behind
        + f'<path d="{BODY}" fill="#040507" transform="scale(1 1.32)"/>'
        + f'<circle cx="-112" cy="-41" r="3.2" fill="{FLAME}" class="eye" style="transform-box:fill-box;transform-origin:center" filter="url(#glow)"/>'
        + flapping("#1b0d0b", 1.5, 0)
        + flames
    )
    # bob in time with the wingbeat, mirrored so the dragon faces the keep
    return defs, (
        f'<g transform="translate(520 200)"><g><animateTransform attributeName="transform" type="translate" '
        f'values="0 -7;0 7;0 -7" dur="1.5s" repeatCount="indefinite" calcMode="spline" keySplines=".5 0 .5 1;.5 0 .5 1"/>'
        f'<g transform="scale(-.84 .84)">{body}</g></g></g>'
    ), spark_css


# ------------------------------------------------------------------ hero

def snow(rng, w, h):
    out, css = [], []
    for layer, (count, r, speed, op) in enumerate(((70, 1.1, 22, .45), (40, 1.8, 14, .7), (14, 2.6, 9, .85))):
        flakes = "".join(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}"/><circle cx="{x:.0f}" cy="{y - h:.0f}" r="{r}"/>'
            for x, y in ((rng.uniform(0, w + 80), rng.uniform(0, h)) for _ in range(count))
        )
        css.append(f"@keyframes fall{layer}{{to{{transform:translate(-80px,{h}px)}}}}")
        out.append(f'<g fill="#e8eef5" opacity="{op}" style="animation:fall{layer} {speed}s linear infinite">{flakes}</g>')
    return "".join(out), "".join(css)


def stars(rng, w):
    out = []
    for _ in range(90):
        x, y, r = rng.uniform(0, w), rng.uniform(0, 300), rng.choice((.6, .8, 1, 1.3))
        tw = f' style="animation:tw {rng.uniform(2, 6):.1f}s ease-in-out {-rng.uniform(0, 6):.1f}s infinite"' if rng.random() < .3 else ""
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#dfe6ef" opacity="{rng.uniform(.3, .8):.2f}"{tw}/>')
    return "".join(out)


def hero():
    rng = random.Random(1213)
    w, h = 1200, 600
    dragon_defs, dragon_svg, spark_css = dragon(rng)
    snow_svg, snow_css = snow(rng, w, h)
    name, _ = outline("ARYAN ALI KHAN", w / 2, 520, 62, "middle", tracking=9)
    tag, _ = outline("ARYANIGMA  ·  OF  TRINITY  BYTE", w / 2, 562, 17, "middle", tracking=6)
    clouds = "".join(
        f'<g style="animation:drift {sp}s linear {-off}s infinite"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#2b3647" opacity="{op}" filter="url(#haze)"/></g>'
        for cx, cy, rx, ry, op, sp, off in ((300, 150, 260, 18, .5, 90, 10), (820, 230, 300, 14, .45, 120, 70), (560, 120, 200, 10, .35, 70, 30))
    )
    body = f"""<defs>{gradients()}{dragon_defs}
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".7" stop-color="{NIGHT2}"/><stop offset="1" stop-color="#1c2633"/></linearGradient>
<radialGradient id="moon" cx=".42" cy=".38"><stop stop-color="#fbf7ec"/><stop offset=".8" stop-color="#d9d2bf"/><stop offset="1" stop-color="#bfb7a2"/></radialGradient>
<radialGradient id="halo"><stop stop-color="#e9e4d4" stop-opacity=".22"/><stop offset="1" stop-color="#e9e4d4" stop-opacity="0"/></radialGradient>
<radialGradient id="blaze"><stop stop-color="{EMBER}" stop-opacity=".55"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>
<linearGradient id="floor" x2="0" y2="1"><stop stop-color="{NIGHT}" stop-opacity="0"/><stop offset=".55" stop-color="{NIGHT}" stop-opacity=".92"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>
<linearGradient id="shine" x2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="name"><path d="{name}"/></clipPath>
</defs>
<rect width="{w}" height="{h}" fill="url(#sky)"/>
{stars(rng, w)}
<circle cx="600" cy="190" r="270" fill="url(#halo)"/>
<circle cx="600" cy="190" r="94" fill="url(#moon)"/>
<g fill="#000" opacity=".06"><circle cx="575" cy="170" r="16"/><circle cx="628" cy="214" r="22"/><circle cx="612" cy="150" r="8"/><circle cx="560" cy="226" r="10"/></g>
{clouds}
<path d="{ridge(rng, 395, 120, .58)}" fill="#141d29"/>
<path d="{ridge(rng, 445, 90, .5)}" fill="#0e151f"/>
<ellipse cx="1010" cy="330" rx="260" ry="170" fill="url(#blaze)" class="flash"/>
{keep(rng)}
{dragon_svg}
<path d="{ridge(rng, 520, 50, .45)}" fill="#080c12"/>
{pines(rng, 0, 330, 512, 26, "#06090e")}{pines(rng, 1080, 1200, 520, 8, "#06090e")}
{snow_svg}
<rect y="380" width="{w}" height="220" fill="url(#floor)"/>
<path d="{name}" fill="url(#bronze)"/>
<g clip-path="url(#name)"><rect x="-300" y="460" width="220" height="80" fill="url(#shine)" style="animation:shine 9s ease-in-out 2s infinite"/></g>
<path d="{tag}" fill="{MUTED}"/>"""
    css = (
        FIRE_CSS + spark_css + snow_css
        + "@keyframes tw{50%{opacity:.15}}@keyframes drift{from{transform:translateX(-500px)}to{transform:translateX(1300px)}}"
        + "@keyframes shine{0%{transform:translateX(0)}35%,100%{transform:translateX(1800px)}}"
    )
    desc = ("Aryan Ali Khan, aryanigma, of Trinity Byte. Snow falls on a moonlit keep; a dragon beats its wings "
            "before the moon and breathes fire across the keep's towers.")
    return svg(w, h, body, css, "Aryan Ali Khan", desc)


def main():
    text = hero()
    (ASSETS / "hero.svg").write_text(text, encoding="utf-8", newline="\n")
    print(f"hero.svg {len(text) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
