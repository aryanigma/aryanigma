"""Build the static animated SVGs for the profile README (hero, files, plugboard, dividers, tape).

Run: python scripts/build_profile.py   (stdlib only, deterministic output)
"""

from pathlib import Path
import random

ASSETS = Path(__file__).resolve().parents[1] / "assets"

BG, PANEL, LINE = "#050607", "#0b0d10", "#1d2228"
BRASS, BRASS2, AMBER = "#d6a956", "#7f6131", "#ffb23f"
INK, DIM, CYAN, RED, PAPER = "#ece5d3", "#7d8590", "#55e0ff", "#ff4b3e", "#e8dcc0"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SERIF = "Georgia,'Times New Roman',serif"
GLYPHS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%@*"
CYCLE = 12  # seconds, shared by the hero's decrypt, lamps and tape
HANDLE = "ARYANIGMA"

BASE_CSS = (
    ".m{font-family:" + MONO + "}.s{font-family:" + SERIF + "}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1.1s steps(1) infinite}"
    "@keyframes sweep{from{transform:translateX(-260px)}to{transform:translateX(1460px)}}"
    "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}"
    # Reduced motion: every element's base attributes are its finished, static state.
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def svg(w, h, body, css="", title="", desc=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d"><title id="t">{title}</title><desc id="d">{desc}</desc>'
        f"<style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def defs():
    return f"""<defs>
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bloom" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="9"/></filter>
<linearGradient id="brass" x2="0" y2="1"><stop stop-color="#f6e2b0"/><stop offset=".55" stop-color="{BRASS}"/><stop offset="1" stop-color="#8a6630"/></linearGradient>
<linearGradient id="ink" x2="0" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#cfc6b0"/></linearGradient>
<linearGradient id="beam" x2="1"><stop stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".09"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<linearGradient id="drum" x2="1"><stop stop-color="#1a1408"/><stop offset=".5" stop-color="#b89049"/><stop offset="1" stop-color="#1a1408"/></linearGradient>
<radialGradient id="vig" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>
<pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#fff" opacity=".07"/></pattern>
</defs>"""


def frame(w, h, label_l="", label_r=""):
    """Panel, grid, scanlines, corner brackets and HUD labels."""
    c = BRASS
    k = 26
    corners = (
        f"M14 {14+k}V14H{14+k}M{w-14-k} 14H{w-14}V{14+k}"
        f"M{w-14} {h-14-k}V{h-14}H{w-14-k}M{14+k} {h-14}H14V{h-14-k}"
    )
    hud = ""
    if label_l:
        hud += f'<text x="34" y="40" class="m" font-size="13" fill="{DIM}" letter-spacing="2">{label_l}</text>'
    if label_r:
        hud += f'<text x="{w-34}" y="40" text-anchor="end" class="m" font-size="13" fill="{DIM}" letter-spacing="2">{label_r}</text>'
    return (
        f'<rect width="{w}" height="{h}" rx="18" fill="{BG}"/>'
        f'<rect x="6" y="6" width="{w-12}" height="{h-12}" rx="14" fill="url(#dots)" stroke="{LINE}"/>'
        f'<path d="{corners}" fill="none" stroke="{c}" stroke-width="2"/>{hud}'
    )


def overlay(w, h, sweep=True):
    beam = (
        f'<rect y="0" width="220" height="{h}" fill="url(#beam)" '
        f'style="animation:sweep 7s linear infinite"/>' if sweep else ""
    )
    return (
        f'<g pointer-events="none">{beam}<rect width="{w}" height="{h}" rx="18" fill="url(#scan)"/>'
        f'<rect width="{w}" height="{h}" rx="18" fill="url(#vig)"/></g>'
    )


def cipher_rain(w, h, rows, rng, top=60):
    """Rows of five-letter cipher groups drifting sideways at different speeds."""
    out, css = [], []
    gap = (h - top - 40) / rows
    for r in range(rows):
        groups = " ".join("".join(rng.choice(GLYPHS[:26]) for _ in range(5)) for _ in range(24))
        span = len(groups) * 8.4
        y = top + r * gap + 14
        speed = rng.uniform(40, 90)
        direction = "" if r % 2 else "reverse"
        name = f"rain{r}"
        css.append(f"@keyframes {name}{{to{{transform:translateX(-{span:.0f}px)}}}}")
        out.append(
            f'<g style="animation:{name} {speed:.0f}s linear infinite {direction}">'
            f'<text y="{y:.0f}" class="m" font-size="14" fill="{BRASS}" opacity="{rng.uniform(.05,.12):.2f}" '
            f'textLength="{span*2:.0f}" lengthAdjust="spacing">{groups} {groups}</text></g>'
        )
    return "".join(out), "".join(css)


# ------------------------------------------------------------------ hero

def decrypt_text(text, x, y, size, rng, cls="n", fill="url(#ink)", start=2.2, anchor_center=False):
    """Each character flickers through random glyphs, then settles. Loops on CYCLE."""
    adv = size * 0.6
    if anchor_center:
        x -= adv * len(text) / 2
    parts = []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        cx = x + adv * i + adv / 2
        for j in range(7):
            g = rng.choice(GLYPHS)
            d = i * 0.07 + j * 0.3
            parts.append(
                f'<text x="{cx:.1f}" y="{y}" text-anchor="middle" class="m f" font-size="{size}" '
                f'fill="{CYAN}" opacity="0" style="animation-delay:{d:.2f}s">{g}</text>'
            )
        parts.append(
            f'<text x="{cx:.1f}" y="{y}" text-anchor="middle" class="m {cls}" font-size="{size}" '
            f'font-weight="700" fill="{fill}" style="animation-delay:{start + i*0.07:.2f}s">{ch}</text>'
        )
    return '<g filter="url(#glow)">' + "".join(parts) + "</g>"


DECRYPT_CSS = (
    f".f{{animation:flick {CYCLE}s linear infinite both}}"
    f".n{{animation:settle {CYCLE}s linear infinite both}}"
    "@keyframes flick{0%{opacity:0}.1%,2.4%{opacity:1}2.5%,100%{opacity:0}}"
    "@keyframes settle{0%{opacity:0}.1%,77%{opacity:1}78%,100%{opacity:0}}"
)

LAMP_ROWS = ("QWERTZUIO", "ASDFGHJK", "PYXCVBNML")


def lamp_times():
    return [3.2 + k * 0.6 for k in range(len(HANDLE))]


def machine(rng):
    """Cipher machine: three stepping rotors, a lampboard spelling the handle, and a paper tape."""
    w, h = 520, 470
    css = []
    out = [
        f'<rect width="{w}" height="{h}" rx="22" fill="{PANEL}" stroke="{BRASS2}" stroke-width="2"/>',
        f'<rect x="10" y="10" width="{w-20}" height="{h-20}" rx="16" fill="none" stroke="#000" stroke-width="3" opacity=".6"/>',
        f'<text x="30" y="36" class="m" font-size="12" fill="{DIM}" letter-spacing="3">ROTOR ASSEMBLY · I · IV · III</text>',
        f'<circle cx="{w-34}" cy="31" r="5" fill="{RED}" class="blink"/>',
        f'<text x="{w-46}" y="36" text-anchor="end" class="m" font-size="12" fill="{RED}" letter-spacing="2">LIVE</text>',
    ]
    # current flowing through the rotors
    out.append(f'<path d="M30 112H490" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="3 9" opacity=".7" style="animation:flow 1s linear infinite"/>')
    css.append("@keyframes flow{to{stroke-dashoffset:-12}}")
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZA"
    # steps per full turn: right rotor turns once per cycle, the others slower, like an odometer
    for idx, (cx, turn) in enumerate(((150, CYCLE * 26), (260, CYCLE * 4), (370, CYCLE))):
        cid = f"win{idx}"
        out.append(f'<clipPath id="{cid}"><rect x="{cx-30}" y="86" width="60" height="52" rx="6"/></clipPath>')
        out.append(f'<rect x="{cx-36}" y="78" width="72" height="68" rx="10" fill="#000" stroke="url(#brass)" stroke-width="3"/>')
        col = "".join(
            f'<text x="{cx}" y="{125 + i*52}" text-anchor="middle" class="m" font-size="34" font-weight="700" fill="{INK}">{c}</text>'
            for i, c in enumerate(letters)
        )
        css.append(f"@keyframes rot{idx}{{to{{transform:translateY(-{26*52}px)}}}}")
        out.append(f'<g clip-path="url(#{cid})"><g style="animation:rot{idx} {turn}s steps(26) infinite">{col}</g></g>')
        out.append(f'<rect x="{cx-30}" y="86" width="60" height="52" rx="6" fill="url(#beam)" opacity=".0"/>')
        # knurled thumbwheel
        wid = f"wheel{idx}"
        wx = cx + 44
        out.append(f'<clipPath id="{wid}"><rect x="{wx}" y="58" width="20" height="108" rx="8"/></clipPath>')
        ridges = "".join(f'<path d="M{wx} {50+i*6}h20" stroke="#000" stroke-width="2" opacity=".55"/>' for i in range(22))
        css.append(f"@keyframes knurl{idx}{{to{{transform:translateY(-6px)}}}}")
        out.append(
            f'<rect x="{wx}" y="58" width="20" height="108" rx="8" fill="url(#drum)"/>'
            f'<g clip-path="url(#{wid})"><g style="animation:knurl{idx} {turn/26/1.2:.2f}s linear infinite">{ridges}</g></g>'
            f'<rect x="{wx}" y="58" width="20" height="108" rx="8" fill="none" stroke="{BRASS2}"/>'
        )
    # lampboard
    times = lamp_times()
    lit_at = {}
    for k, ch in enumerate(HANDLE):
        lit_at.setdefault(ch, []).append(times[k])
    out.append(f'<text x="30" y="186" class="m" font-size="12" fill="{DIM}" letter-spacing="3">LAMPBOARD</text>')
    for r, row in enumerate(LAMP_ROWS):
        x0 = (w - len(row) * 50) / 2 + 25
        y = 222 + r * 52
        for i, ch in enumerate(row):
            x = x0 + i * 50
            out.append(
                f'<circle cx="{x:.0f}" cy="{y}" r="19" fill="#14120e" stroke="#3a3326" stroke-width="2"/>'
                f'<text x="{x:.0f}" y="{y+6}" text-anchor="middle" class="m" font-size="17" fill="#5f5848">{ch}</text>'
            )
            if ch in lit_at:
                frames = ["0%{opacity:0}"]
                for t in lit_at[ch]:
                    a, b, c, d = (t / CYCLE * 100, (t + .05) / CYCLE * 100, (t + .45) / CYCLE * 100, (t + .6) / CYCLE * 100)
                    frames.append(f"{a:.2f}%{{opacity:0}}{b:.2f}%,{c:.2f}%{{opacity:1}}{d:.2f}%{{opacity:0}}")
                frames.append("100%{opacity:0}")
                css.append(f"@keyframes lamp{ch}{{{''.join(frames)}}}")
                out.append(
                    f'<g opacity="0" style="animation:lamp{ch} {CYCLE}s linear infinite">'
                    f'<circle cx="{x:.0f}" cy="{y}" r="30" fill="{AMBER}" filter="url(#bloom)"/>'
                    f'<circle cx="{x:.0f}" cy="{y}" r="19" fill="{AMBER}"/>'
                    f'<text x="{x:.0f}" y="{y+6}" text-anchor="middle" class="m" font-size="17" font-weight="700" fill="#2a1600">{ch}</text></g>'
                )
    # paper tape printing the handle
    ty = 388
    out.append(f'<text x="30" y="{ty-14}" class="m" font-size="12" fill="{DIM}" letter-spacing="3">OUTPUT TAPE</text>')
    out.append(f'<rect x="30" y="{ty}" width="460" height="52" rx="3" fill="{PAPER}"/>')
    out.append("".join(f'<circle cx="{44+i*18}" cy="{ty+8}" r="2.4" fill="{PANEL}"/>' for i in range(26)))
    for k, ch in enumerate(HANDLE):
        a = times[k] / CYCLE * 100
        css.append(f"@keyframes tape{k}{{0%,{a:.2f}%{{opacity:0}}{a+.3:.2f}%,93%{{opacity:1}}94%,100%{{opacity:0}}}}")
        out.append(
            f'<text x="{88 + k*42}" y="{ty+40}" text-anchor="middle" class="m" font-size="26" font-weight="700" '
            f'fill="#1b140a" style="animation:tape{k} {CYCLE}s linear infinite">{ch}</text>'
        )
    out.append(f'<text x="56" y="{ty+40}" text-anchor="middle" class="m" font-size="22" fill="#8a7a58">&gt;</text>')
    return "".join(out), "".join(css), (w, h)


STATUS = (
    ("concurrency", "C++ · POSIX shm · semaphores"),
    ("reconciliation", "Java · pgvector · local embeddings"),
    ("routing", "Python · D* Lite · PixiJS"),
)


def status_rows(x, y, size=15, anchor="start"):
    out = []
    for i, (k, v) in enumerate(STATUS):
        yy = y + i * (size + 15)
        out.append(
            f'<text x="{x}" y="{yy}" text-anchor="{anchor}" class="m" font-size="{size}" fill="{DIM}">'
            f'<tspan fill="{CYAN}" style="animation:pulse 2.4s ease-in-out {i*.8:.1f}s infinite">■</tspan> '
            f'<tspan fill="{INK}">{k}</tspan> — {v}</text>'
        )
    return "".join(out)


def hero(mobile=False):
    rng = random.Random(7)
    w, h = (720, 1120) if mobile else (1200, 640)
    rain, rain_css = cipher_rain(w, h, 22 if mobile else 14, rng)
    mach, mach_css, (mw, mh) = machine(rng)
    if mobile:
        cx = w / 2
        text = (
            f'<text x="{cx}" y="112" text-anchor="middle" class="m" font-size="15" fill="{CYAN}" letter-spacing="2">'
            f'&gt; INTERCEPTED · DECRYPTING IDENTITY<tspan class="blink">_</tspan></text>'
            + decrypt_text("ARYAN ALI KHAN", cx, 186, 44, rng, anchor_center=True)
            + f'<text x="{cx}" y="236" text-anchor="middle" class="m" font-size="19" fill="url(#brass)" letter-spacing="6">@ARYANIGMA</text>'
            f'<text x="{cx}" y="290" text-anchor="middle" class="s" font-size="22" fill="{INK}">Systems engineer · applied AI · simulation</text>'
            f'<text x="{cx}" y="324" text-anchor="middle" class="s" font-size="20" font-style="italic" fill="{DIM}">Trinity Byte — Rawalpindi, Pakistan</text>'
            f'<g transform="translate({(w-mw)/2},370)">{mach}</g>'
            + status_rows(cx, 900, 17, "middle")
            + f'<text x="{cx}" y="{h-40}" text-anchor="middle" class="m" font-size="12" fill="{DIM}" letter-spacing="3">KEY ARY · RING 01-09-13 · CYCLE {CYCLE}s</text>'
        )
    else:
        text = (
            f'<text x="70" y="132" class="m" font-size="15" fill="{CYAN}" letter-spacing="2">'
            f'&gt; INTERCEPTED TRANSMISSION · DECRYPTING IDENTITY<tspan class="blink">_</tspan></text>'
            + decrypt_text("ARYAN ALI KHAN", 66, 212, 56, rng)
            + f'<text x="70" y="262" class="m" font-size="18" fill="url(#brass)" letter-spacing="7">@ARYANIGMA</text>'
            f'<path d="M70 292H560" stroke="{LINE}"/>'
            f'<text x="70" y="334" class="s" font-size="25" fill="{INK}">Systems engineer — applied AI,</text>'
            f'<text x="70" y="368" class="s" font-size="25" fill="{INK}">simulation and automation.</text>'
            f'<text x="70" y="404" class="s" font-size="20" font-style="italic" fill="{DIM}">Building at Trinity Byte · Rawalpindi, Pakistan</text>'
            + status_rows(70, 470)
            + f'<g transform="translate(640,96)">{mach}</g>'
        )
    body = (
        defs() + frame(w, h, "CIPHER CORE · v26.12", "MSG 0x2A · KEY ARY")
        + rain + text + overlay(w, h)
    )
    desc = (
        "Aryan Ali Khan, @aryanigma. Systems engineer working on applied AI, simulation and automation at Trinity Byte, "
        "Rawalpindi. The name decrypts from scrambled cipher text while a cipher machine's rotors step and its lampboard "
        "spells ARYANIGMA onto a paper tape."
    )
    return svg(w, h, body, rain_css + mach_css + DECRYPT_CSS, "Aryan Ali Khan — aryanigma", desc)


# ------------------------------------------------------------------ project files

def chips(x, y, items):
    out, cx = [], x
    for it in items:
        cw = len(it) * 10.2 + 28
        out.append(
            f'<rect x="{cx}" y="{y}" width="{cw:.0f}" height="34" rx="17" fill="none" stroke="{BRASS2}"/>'
            f'<text x="{cx + cw/2:.0f}" y="{y+23}" text-anchor="middle" class="m" font-size="17" fill="{BRASS}">{it}</text>'
        )
        cx += cw + 12
    return "".join(out)


def smil(attr, values, times, dur, extra=""):
    return (
        f'<animate attributeName="{attr}" values="{";".join(map(str, values))}" '
        f'keyTimes="{";".join(f"{t:.3f}" for t in times)}" dur="{dur}s" repeatCount="indefinite" {extra}/>'
    )


def window_flag(on_from, on_to, dur, attr="opacity", off=0, on=1):
    """SMIL value track that is `on` between two fractions of the cycle."""
    return smil(attr, [off, off, on, on, off, off], [0, on_from, on_from + .01, on_to, on_to + .01, 1], dur)


def draw_path(d, start, end, dur, stroke, width=3, dash="", hide_at=.96, extra=""):
    """Path that draws itself between two fractions of the cycle and clears at the end."""
    return (
        f'<path d="{d}" pathLength="1" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" '
        f'stroke-linejoin="round" stroke-dasharray="1 1" {extra}>'
        + smil("stroke-dashoffset", [1, 1, 0, 0, 1], [0, start, end, hide_at, 1], dur)
        + "</path>" + (f'<path d="{d}" fill="none" stroke="{BG}" stroke-width="{width+2}" stroke-dasharray="{dash}"/>' if dash else "")
    )


def chronorift_diagram():
    dur = 9
    A, B, C, S = (70, 52), (440, 52), (255, 236), (255, 140)
    procs = (("PROC·A", A), ("PROC·B", B), ("PROC·C", C))
    out = []
    for _, p in procs:
        out.append(f'<path d="M{p[0]} {p[1]}L{S[0]} {S[1]}" stroke="{LINE}" stroke-width="2"/>')
        out.append(f'<path d="M{p[0]} {p[1]}L{S[0]} {S[1]}" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="2 8" opacity=".6" style="animation:flow 1.2s linear infinite"/>')
    # shared memory block with eight cells
    out.append(f'<rect x="{S[0]-80}" y="{S[1]-32}" width="160" height="64" rx="8" fill="{PANEL}" stroke="{CYAN}" stroke-width="1.5"/>')
    out.append(f'<text x="{S[0]}" y="{S[1]-12}" text-anchor="middle" class="m" font-size="12" fill="{CYAN}" letter-spacing="2">SHARED MEMORY</text>')
    # token itinerary: hold at each process, write through shared memory
    stops = [(A, .9), (S, .25), (B, .9), (S, .25), (C, .9), (S, .25)]
    travel = (dur - sum(s for _, s in stops)) / len(stops)
    vals, times, t, windows = [], [], 0.0, {}
    for i, (p, hold) in enumerate(stops):
        vals += [f"{p[0]} {p[1]}", f"{p[0]} {p[1]}"]
        times += [t / dur, (t + hold) / dur]
        windows.setdefault(p, []).append((t / dur, (t + hold) / dur))
        t += hold + travel
    vals.append(f"{A[0]} {A[1]}")
    times.append(1)
    for i in range(8):
        on = windows[S][i % 3][0]
        out.append(f'<rect x="{S[0]-70+i*18}" y="{S[1]+2}" width="14" height="16" rx="2" fill="{CYAN}" opacity=".15">'
                   + smil("opacity", [.15, .15, .9, .15, .15], [0, on, on + .02, min(on + .2, .99), 1], dur) + "</rect>")
    for name, p in procs:
        a, b = windows[p][0]
        out.append(
            f'<rect x="{p[0]-62}" y="{p[1]-28}" width="124" height="56" rx="8" fill="{AMBER}" opacity="0" filter="url(#bloom)">'
            + window_flag(a, b, dur, on=.45) + "</rect>"
            f'<rect x="{p[0]-62}" y="{p[1]-28}" width="124" height="56" rx="8" fill="{PANEL}" stroke="{BRASS}" stroke-width="2"/>'
            f'<text x="{p[0]}" y="{p[1]-3}" text-anchor="middle" class="m" font-size="17" font-weight="700" fill="{INK}">{name}</text>'
            f'<text x="{p[0]}" y="{p[1]+17}" text-anchor="middle" class="m" font-size="12" fill="{DIM}">'
            f'sem_wait<tspan fill="{AMBER}" opacity="0">' + window_flag(a, b, dur) + " ▸ TURN</tspan></text>"
        )
    out.append(
        f'<g><circle r="8" fill="{AMBER}" filter="url(#glow)"/><circle r="15" fill="none" stroke="{AMBER}" opacity=".5"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
        f'keyTimes="{";".join(f"{x:.4f}" for x in times)}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" '
        f'keySplines="{";".join([".5 0 .5 1"] * (len(vals)-1))}"/></g>'
    )
    out.append(f'<text x="0" y="300" class="m" font-size="13" fill="{DIM}">WATCHDOG · wait-for graph acyclic <tspan fill="#6dff9a" class="blink">✓</tspan></text>')
    return "".join(out)


def aval_diagram():
    dur = 10
    left = ["Al-Noor Textiles  4,250", "Blue Harbor Fr.   1,180", "Indus Mills       9,925", "Kestrel Labs      7,040", "Saffron Foods     1,615"]
    right = ["INDUS MILLS       9,925", "AL NOOR TEXTILE   4,250", "KESTREL LAB.      7,040", "BLUE HARBOUR FRT  1,180"]
    links = [(2, 0, "exact"), (0, 1, "0.94"), (3, 2, "exact"), (1, 3, "0.91")]
    out = [
        f'<text x="0" y="14" class="m" font-size="12" fill="{DIM}" letter-spacing="2">LEDGER</text>',
        f'<text x="510" y="14" text-anchor="end" class="m" font-size="12" fill="{DIM}" letter-spacing="2">BANK STATEMENT</text>',
    ]
    ry = lambda i: 30 + i * 42
    for i, row in enumerate(left):
        out.append(f'<rect x="0" y="{ry(i)}" width="190" height="32" rx="4" fill="{PANEL}" stroke="{LINE}"/>'
                   f'<text x="10" y="{ry(i)+21}" class="m" font-size="12.5" fill="{INK}" xml:space="preserve">{row}</text>')
    for i, row in enumerate(right):
        out.append(f'<rect x="320" y="{ry(i)}" width="190" height="32" rx="4" fill="{PANEL}" stroke="{LINE}"/>'
                   f'<text x="330" y="{ry(i)+21}" class="m" font-size="12.5" fill="{INK}" xml:space="preserve">{row}</text>')
    for k, (l, r, kind) in enumerate(links):
        s, e = .08 + k * .14, .16 + k * .14
        y1, y2 = ry(l) + 16, ry(r) + 16
        exact = kind == "exact"
        col = BRASS if exact else CYAN
        d = f"M190 {y1}C255 {y1} 255 {y2} 320 {y2}"
        out.append(draw_path(d, s, e, dur, col, 2.5, "" if exact else ""))
        label = "= exact" if exact else f"≈ {kind}"
        out.append(f'<text x="314" y="{y2 - 20}" text-anchor="end" class="m" font-size="11" fill="{col}" opacity="0">'
                   + window_flag(e, .95, dur) + f"{label}</text>")
    # unmatched row goes to the human review gate
    s, e = .66, .74
    out.append(draw_path(f"M95 {ry(4)+32}V262H175", s, e, dur, AMBER, 2.5))
    out.append(
        f'<rect x="175" y="244" width="160" height="36" rx="6" fill="{PANEL}" stroke="{AMBER}" stroke-width="2"/>'
        f'<rect x="175" y="244" width="160" height="36" rx="6" fill="{AMBER}" opacity="0">'
        + smil("opacity", [0, 0, .35, 0, .35, 0, .35, 0], [0, e, e + .03, e + .06, e + .09, e + .12, e + .15, 1], dur) + "</rect>"
        f'<text x="255" y="267" text-anchor="middle" class="m" font-size="14" font-weight="700" fill="{AMBER}">HUMAN REVIEW</text>'
    )
    out.append(f'<text x="510" y="272" text-anchor="end" class="m" font-size="12" fill="{DIM}">4/5 auto · 1 held</text>')
    return "".join(out)


def citymind_diagram():
    dur = 10
    cols, rows, cell = 11, 6, 44
    ox, oy = 13, 12
    roads = {(c, r) for c in range(cols) for r in range(rows) if r in (0, 2, 5) or c in (0, 2, 5, 8, 10)}
    rng = random.Random(3)
    out = []
    for c in range(cols):
        for r in range(rows):
            x, y = ox + c * cell, oy + r * cell
            if (c, r) in roads:
                out.append(f'<rect x="{x+2}" y="{y+2}" width="{cell-4}" height="{cell-4}" rx="3" fill="#0f1317"/>')
            else:
                out.append(f'<rect x="{x+5}" y="{y+5}" width="{cell-10}" height="{cell-10}" rx="3" fill="#161b21" stroke="{LINE}"/>')
                for _ in range(3):
                    wx, wy = x + rng.randint(10, cell - 14), y + rng.randint(10, cell - 14)
                    out.append(f'<rect x="{wx}" y="{wy}" width="4" height="4" fill="{AMBER}" opacity=".7" '
                               f'style="animation:pulse {rng.uniform(1.5,4):.1f}s ease-in-out {rng.uniform(0,3):.1f}s infinite"/>')
    pt = lambda c, r: (ox + c * cell + cell / 2, oy + r * cell + cell / 2)
    poly = lambda cells: "M" + " L".join(f"{pt(*p)[0]:.0f} {pt(*p)[1]:.0f}" for p in cells)
    p1 = [(c, 5) for c in range(0, 6)] + [(5, r) for r in range(4, -1, -1)] + [(c, 0) for c in range(6, 11)]
    p2 = [(c, 5) for c in range(5, 9)] + [(8, r) for r in range(4, -1, -1)] + [(9, 0), (10, 0)]
    out.append(draw_path(poly(p1), .02, .14, dur, CYAN, 3, extra='stroke-opacity=".8" opacity="1"'))
    # stale part of the first plan turns red when the obstacle lands
    out.append(f'<path d="{poly(p1[5:])}" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="4 6" opacity="0">'
               + window_flag(.35, .95, dur, on=.8) + "</path>")
    out.append(draw_path(poly(p2), .38, .48, dur, AMBER, 3.5))
    ob = pt(5, 3)
    out.append(
        f'<g opacity="0">' + window_flag(.34, .96, dur)
        + f'<rect x="{ob[0]-17}" y="{ob[1]-17}" width="34" height="34" rx="4" fill="{RED}" filter="url(#glow)"/>'
        f'<path d="M{ob[0]-8} {ob[1]-8}l16 16m0-16-16 16" stroke="#200" stroke-width="3"/></g>'
    )
    out.append(f'<text x="{ob[0]+28}" y="{ob[1]+5}" class="m" font-size="13" font-weight="700" fill="{RED}" opacity="0">'
               + window_flag(.35, .6, dur) + "BLOCKED · D* LITE REPLAN</text>")
    # agent: S -> (5,5) on plan one, then along plan two to the goal
    route = [p1[0], (5, 5), (8, 5), (8, 0), (10, 0)]
    t = [0, .15, .35, .38, .52, .68, .74, .9, 1]
    v = [route[0], route[0], route[1], route[1], route[2], route[3], route[4], route[4], route[0]]
    vals = ";".join(f"{pt(*p)[0]:.0f} {pt(*p)[1]:.0f}" for p in v)
    out.append(
        f'<g><circle r="9" fill="{INK}" filter="url(#glow)"/><circle r="4" fill="{BG}"/>'
        f'<animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{";".join(map(str,t))}" '
        f'dur="{dur}s" repeatCount="indefinite"/>'
        + smil("opacity", [1, 1, 0, 0], [0, .9, .91, 1], dur) + "</g>"
    )
    for label, p, col in (("S", p1[0], CYAN), ("G", (10, 0), AMBER)):
        x, y = pt(*p)
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="none" stroke="{col}" stroke-width="2" style="animation:pulse 1.6s infinite"/>'
                   f'<text x="{x:.0f}" y="{y+5:.0f}" text-anchor="middle" class="m" font-size="13" font-weight="700" fill="{col}">{label}</text>')
    return "".join(out)


PROJECTS = (
    ("01", "CHRONORIFT", "A turn-based RPG run by three processes.", ["C++", "Linux", "POSIX shm", "semaphores"], chronorift_diagram,
     "Three processes pass a semaphore token through shared memory while a watchdog checks the wait-for graph for deadlock."),
    ("02", "AVAL SYSTEMS", "Reconciliation that knows when to ask.", ["Java", "PostgreSQL", "pgvector", "Ollama"], aval_diagram,
     "Ledger rows match bank rows exactly or semantically; the row that matches nothing is held for human review."),
    ("03", "CITYMIND", "A city that replans its own routes.", ["Python", "D* Lite", "Flask", "PixiJS"], citymind_diagram,
     "An agent follows a planned route across a city grid; a blocked street triggers a D* Lite replan around it."),
)


def project(num, name, tagline, stack, diagram, desc):
    w, h = 1200, 380
    size = 64 if len(name) < 11 else 54
    stamp = (
        f'<g transform="translate(470 92) rotate(-9)" style="animation:stamp .5s 1s cubic-bezier(.2,1.6,.4,1) both">'
        f'<rect x="-92" y="-22" width="184" height="44" rx="4" fill="none" stroke="{RED}" stroke-width="3"/>'
        f'<text y="9" text-anchor="middle" class="m" font-size="22" font-weight="700" fill="{RED}" letter-spacing="3">DECRYPTED</text></g>'
    )
    css = "@keyframes stamp{from{opacity:0;transform:translate(470px,92px) rotate(-9deg) scale(2.2)}}@keyframes flow{to{stroke-dashoffset:-10}}"
    body = (
        defs() + frame(w, h, f"FILE {num} / 03", "CLEARANCE: PUBLIC")
        + f'<text x="60" y="118" class="m" font-size="15" fill="{CYAN}" letter-spacing="3">&gt; OPENING DOSSIER {num}<tspan class="blink">_</tspan></text>'
        + f'<text x="56" y="{186 if size == 64 else 182}" class="m" font-size="{size}" font-weight="800" fill="url(#ink)" filter="url(#glow)">{name}</text>'
        + f'<text x="60" y="236" class="s" font-size="26" font-style="italic" fill="{BRASS}">{tagline}</text>'
        + chips(60, 280, stack)
        + f'<path d="M620 70V{h-50}" stroke="{LINE}"/>'
        + f'<g transform="translate(650,48)">{diagram()}</g>'
        + stamp + overlay(w, h)
    )
    return svg(w, h, body, css, f"{name.title()} — file {num}", desc)


# ------------------------------------------------------------------ plugboard

STACK = ["C++", "POSIX", "Java", "PostgreSQL", "pgvector", "Ollama", "React",
         "Python", "Flask", "Socket.IO", "PixiJS", "FastAPI", "Supabase", "Vite"]
CABLES = [("C++", "POSIX"), ("Java", "PostgreSQL"), ("PostgreSQL", "pgvector"), ("pgvector", "Ollama"),
          ("Python", "Flask"), ("Flask", "Socket.IO"), ("Socket.IO", "PixiJS"), ("React", "Vite"),
          ("FastAPI", "Supabase"), ("Python", "FastAPI")]


def plugboard(mobile=False):
    per_row = 4 if mobile else 7
    rows = -(-len(STACK) // per_row)
    sx, sy = 160, 132
    w = 720 if mobile else 1200
    h = 140 + rows * sy + 30
    x0 = (w - (per_row - 1) * sx) / 2
    pos = {n: (x0 + (i % per_row) * sx, 150 + (i // per_row) * sy) for i, n in enumerate(STACK)}
    colors = [BRASS, CYAN, RED, AMBER]
    out = [defs(), frame(w, h, "PLUGBOARD · STACK", "WIRED INTO SHIPPED WORK")]
    for k, (a, b) in enumerate(CABLES):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        sag = 60 + abs(x2 - x1) * .12
        d = f"M{x1:.0f} {y1+8}C{x1:.0f} {y1+sag:.0f} {x2:.0f} {y2+sag:.0f} {x2:.0f} {y2+8}"
        col = colors[k % len(colors)]
        out.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="9" opacity=".6"/>'
                   f'<path d="{d}" fill="none" stroke="{col}" stroke-width="4" opacity=".55"/>'
                   f'<path d="{d}" pathLength="100" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" '
                   f'stroke-dasharray="3 97" filter="url(#glow)" style="animation:zap {2.2 + k*.3:.1f}s linear {k*.4:.1f}s infinite"/>')
    for n, (x, y) in pos.items():
        out.append(
            f'<circle cx="{x:.0f}" cy="{y}" r="22" fill="{PANEL}" stroke="url(#brass)" stroke-width="3"/>'
            f'<circle cx="{x-7:.0f}" cy="{y}" r="4.5" fill="#000"/><circle cx="{x+7:.0f}" cy="{y}" r="4.5" fill="#000"/>'
            f'<text x="{x:.0f}" y="{y-34}" text-anchor="middle" class="m" font-size="19" font-weight="700" fill="{INK}">{n}</text>'
        )
    out.append(overlay(w, h, sweep=False))
    css = "@keyframes zap{from{stroke-dashoffset:103}to{stroke-dashoffset:0}}"
    return svg(w, h, "".join(out), css, "Stack plugboard", "Plugboard of the stack: " + ", ".join(STACK) + ", wired together by project.")


# ------------------------------------------------------------------ dividers and tape

def divider(num, label):
    w, h = 1200, 90
    body = (
        defs()
        + f'<path d="M20 45H{w-20}" stroke="{LINE}" stroke-width="2"/>'
        + "".join(f'<path d="M{x} 39v12" stroke="{LINE}" stroke-width="2"/>' for x in range(40, w - 20, 40))
        + f'<path d="M20 45H{w-20}" pathLength="100" stroke="{CYAN}" stroke-width="2" stroke-dasharray="6 94" filter="url(#glow)" style="animation:run 5s linear infinite"/>'
        + f'<rect x="{w/2-190}" y="22" width="380" height="46" rx="6" fill="{BG}" stroke="{BRASS2}"/>'
        + f'<text x="{w/2}" y="52" text-anchor="middle" class="m" font-size="18" letter-spacing="5" fill="{INK}">'
        f'<tspan fill="{BRASS}">{num}</tspan> · {label}</text>'
    )
    css = "@keyframes run{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
    return svg(w, h, body, css, f"Section {num}: {label}", "")


def tape():
    w, h = 1200, 150
    msg = "END OF TRANSMISSION · ARYANIGMA SIGNING OFF · REPLY ON THE SAME KEY · BUILT WITH CURIOSITY IN RAWALPINDI · "
    span = len(msg) * 15.6
    holes = "".join(f'<circle cx="{x}" cy="54" r="3" fill="{BG}"/>' for x in range(10, 2 * int(span) + 40, 22))
    body = (
        defs()
        + f'<rect x="0" y="40" width="{w}" height="70" fill="{PAPER}"/>'
        + f'<g style="animation:feed 40s linear infinite">{holes}'
        f'<text x="0" y="94" class="m" font-size="26" font-weight="700" fill="#1b140a" textLength="{span*2:.0f}" lengthAdjust="spacing">{msg}{msg}</text></g>'
        + f'<rect width="{w}" height="40" fill="{BG}"/><rect y="110" width="{w}" height="40" fill="{BG}"/>'
        + f'<rect x="0" y="40" width="{w}" height="70" fill="url(#vig)"/>'
        + f'<text x="{w/2}" y="138" text-anchor="middle" class="m" font-size="12" fill="{DIM}" letter-spacing="4">— TAPE ENDS —</text>'
    )
    css = f"@keyframes feed{{to{{transform:translateX(-{span:.0f}px)}}}}"
    return svg(w, h, body, css, "End of transmission", msg)


def main():
    files = {
        "hero.svg": hero(),
        "hero-mobile.svg": hero(mobile=True),
        "plugboard.svg": plugboard(),
        "plugboard-mobile.svg": plugboard(mobile=True),
        "divider-log.svg": divider("01", "CIPHER LOG"),
        "divider-files.svg": divider("02", "DECRYPTED FILES"),
        "divider-stack.svg": divider("03", "PLUGBOARD"),
        "tape.svg": tape(),
    }
    for p in PROJECTS:
        files[f"file-{p[1].split()[0].lower()}.svg"] = project(*p)
    for name, text in files.items():
        assert text.count("<svg") == 1 and text.rstrip().endswith("</svg>"), name
        (ASSETS / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"{name:24} {len(text)/1024:6.1f} KB")


if __name__ == "__main__":
    main()
