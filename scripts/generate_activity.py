"""Render the Cipher Log: all-time and year-by-year commits (public + private), streaks, and this year's lampboard.

Owner mode (CI):  PROFILE_ACTIVITY_TOKEN=... python scripts/generate_activity.py
Preview mode:     python scripts/generate_activity.py --public-preview   (signed-out public contributions)
"""

import argparse
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from build_profile import (AMBER, BG, BRASS, BRASS2, CYAN, DIM, INK, LINE, PANEL,
                           defs, frame, overlay, svg)

PROFILE = "aryanigma"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
UA = {"User-Agent": "aryanigma-profile/4.0"}
LEVELS = ("#15181c", "#3b2a10", "#7a5418", "#c3842a", AMBER)


# ------------------------------------------------------------------ data

def metric(value):
    if type(value) is not int or value < 0:
        raise ValueError("GitHub returned an invalid activity count")
    return value


def graphql(token, query):
    request = Request("https://api.github.com/graphql", data=json.dumps({"query": query}).encode(),
                      headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", **UA})
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except HTTPError as error:
        raise ValueError(f"GitHub rejected the activity request (HTTP {error.code})") from None
    if payload.get("errors") or not payload.get("data"):
        raise ValueError(f"GitHub could not return owner activity: {payload.get('errors')}")
    viewer = payload["data"]["viewer"]
    if viewer["login"].casefold() != PROFILE:
        raise ValueError(f"PROFILE_ACTIVITY_TOKEN must belong to @{PROFILE}")
    return viewer


def owner_activity(token, now):
    created = int(graphql(token, "query { viewer { login createdAt } }")["createdAt"][:4])
    if not 2008 <= created <= now.year:
        raise ValueError("GitHub returned an invalid account creation year")
    years, days = {}, {}
    for first in range(created, now.year + 1, 3):  # small batches keep each query cheap
        span = range(first, min(first + 3, now.year + 1))
        fields = " ".join(
            f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"'
            + (now.strftime("%Y-%m-%dT%H:%M:%SZ") if y == now.year else f"{y}-12-31T23:59:59Z")
            + '") { totalCommitContributions restrictedContributionsCount '
              "contributionCalendar { weeks { contributionDays { date contributionCount } } } }"
            for y in span
        )
        viewer = graphql(token, "query { viewer { login " + fields + " } }")
        for y in span:
            c = viewer[f"y{y}"]
            # shortcut: restricted = private work the token cannot itemise (needs `repo` scope or org SSO);
            # it is counted so private work never disappears, at the cost of including non-commit events.
            years[y] = metric(c["totalCommitContributions"]) + metric(c["restrictedContributionsCount"])
            for week in c["contributionCalendar"]["weeks"]:
                for d in week["contributionDays"]:
                    days[date.fromisoformat(d["date"])] = metric(d["contributionCount"])
    return years, days


class CalendarHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates, self.counts, self.tip = {}, {}, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in (attrs.get("class") or "").split():
            self.dates[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip" and (attrs.get("for") or "").startswith("contribution-day-component-"):
            self.tip = attrs["for"]

    def handle_data(self, data):
        if self.tip and (m := re.search(r"\b(No|[\d,]+)\s+contributions?\b", data, re.I)):
            self.counts[self.tip] = 0 if m[1].lower() == "no" else int(m[1].replace(",", ""))

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tip = None


def public_activity(now):
    with urlopen(Request(f"https://api.github.com/users/{PROFILE}", headers=UA), timeout=30) as r:
        created = int(json.load(r)["created_at"][:4])
    years, days = {}, {}
    for y in range(created, now.year + 1):
        url = f"https://github.com/users/{PROFILE}/contributions?from={y}-01-01&to={y}-12-31"
        with urlopen(Request(url, headers=UA), timeout=30) as r:
            p = CalendarHTML()
            p.feed(r.read().decode("utf-8"))
        for key, day in p.dates.items():
            if day.year == y and day <= now.date():
                days[day] = p.counts.get(key, 0)
        years[y] = sum(n for d, n in days.items() if d.year == y)
    return years, days


def streaks(days, today):
    longest = run = 0
    prev = None
    for d in sorted(days):
        run = (run + 1 if prev == d - timedelta(days=1) else 1) if days[d] else 0
        prev = d if days[d] else None
        longest = max(longest, run)
    current, d = 0, today if days.get(today) else today - timedelta(days=1)  # today may still be empty
    while days.get(d):
        current, d = current + 1, d - timedelta(days=1)
    return longest, current


# ------------------------------------------------------------------ render

def odometer(value, x, y, size, uid):
    """Digits roll down like rotor wheels and stop on the real number (static number without motion)."""
    lh = size * 1.12
    adv = size * 0.62
    text = f"{value:,}"
    out = [f'<clipPath id="odo{uid}"><rect x="{x-6}" y="{y-size*.95:.0f}" width="{adv*len(text)+12:.0f}" height="{size*1.2:.0f}"/></clipPath>',
           f'<g clip-path="url(#odo{uid})" filter="url(#glow)">']
    css = []
    for i, ch in enumerate(text):
        cx = x + i * adv + adv / 2
        if not ch.isdigit():
            out.append(f'<text x="{cx:.0f}" y="{y}" text-anchor="middle" class="m" font-size="{size}" font-weight="800" fill="url(#ink)">{ch}</text>')
            continue
        d, spins = int(ch), 20 + i * 3
        col = "".join(
            f'<text x="{cx:.0f}" y="{y - k*lh:.0f}" text-anchor="middle" class="m" font-size="{size}" font-weight="800" '
            f'fill="url(#ink)">{(d - k) % 10}</text>' for k in range(spins + 1)
        )
        name = f"odo{uid}_{i}"
        css.append(f"@keyframes {name}{{from{{transform:translateY({spins*lh:.0f}px)}}to{{transform:none}}}}")
        out.append(f'<g style="animation:{name} {2.2 + i*.25:.2f}s cubic-bezier(.15,.7,.25,1) .3s both">{col}</g>')
    out.append("</g>")
    return "".join(out), "".join(css)


def stat(x, y, label, value, w=250):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="78" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
        f'<text x="{x+18}" y="{y+28}" class="m" font-size="12" fill="{DIM}" letter-spacing="2">{label}</text>'
        f'<text x="{x+18}" y="{y+62}" class="m" font-size="28" font-weight="700" fill="{INK}">{value}</text>'
    )


def year_bars(years, now, x, y, w, h):
    items = sorted(years.items())
    top = max(max(years.values()), 1)
    slot = w / len(items)
    bw = min(96, slot * 0.58)
    out = [f'<path d="M{x} {y+h}H{x+w}" stroke="{LINE}" stroke-width="2"/>']
    for i, (yr, n) in enumerate(items):
        bh = max(4, (h - 40) * n / top)
        bx = x + slot * i + (slot - bw) / 2
        live = yr == now.year
        fill = CYAN if live else "url(#brass)"
        grooves = "".join(f'<path d="M{bx:.0f} {y+h-g:.0f}h{bw:.0f}" stroke="#000" stroke-width="2" opacity=".35"/>'
                          for g in range(10, int(bh), 10))
        out.append(
            f'<g class="bar" style="animation-delay:{.2 + i*.15:.2f}s">'
            f'<rect x="{bx:.0f}" y="{y+h-bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" rx="4" fill="{fill}" opacity="{.95 if live else .85}"/>{grooves}</g>'
            f'<text x="{bx+bw/2:.0f}" y="{y+h-bh-12:.0f}" text-anchor="middle" class="m num" font-size="20" font-weight="700" '
            f'fill="{CYAN if live else INK}" style="animation-delay:{.8 + i*.15:.2f}s">{n:,}</text>'
            f'<text x="{bx+bw/2:.0f}" y="{y+h+28}" text-anchor="middle" class="m" font-size="16" fill="{CYAN if live else DIM}">'
            f'{yr}{" ●" if live else ""}</text>'
        )
    return "".join(out)


def level(n):
    return 0 if n < 1 else 1 if n < 3 else 2 if n < 6 else 3 if n < 12 else 4


def lampboard(days, now, x, y, cell, weeks_per_row):
    first = date(now.year, 1, 1)
    offset = (first.weekday() + 1) % 7  # Sunday-first rows, like GitHub
    total_weeks = ((date(now.year, 12, 31) - first).days + offset) // 7 + 1
    out = []
    for block, start in enumerate(range(0, total_weeks, weeks_per_row)):
        by = y + block * (cell * 7 + 54)
        for wk in range(start, min(start + weeks_per_row, total_weeks)):
            cx = x + (wk - start) * cell + cell / 2
            out.append(f'<rect x="{cx-cell/2+1:.0f}" y="{by-4}" width="{cell-2}" height="{cell*7+8}" rx="4" fill="{CYAN}" opacity="0" '
                       f'class="scan" style="animation-delay:{wk*.09:.2f}s"/>')
            for wd in range(7):
                d = first + timedelta(days=wk * 7 + wd - offset)
                if d.year != now.year:
                    continue
                if d.day == 1:
                    out.append(f'<text x="{cx-cell/2:.0f}" y="{by-12}" class="m" font-size="13" fill="{DIM}">{d.strftime("%b").upper()}</text>')
                n = days.get(d, 0)
                future = d > now.date()
                out.append(f'<circle cx="{cx:.0f}" cy="{by + wd*cell + cell/2:.0f}" r="{cell*.36:.1f}" fill="{LEVELS[level(n)]}" '
                           f'opacity="{.25 if future else 1}"' + (f'><title>{d.isoformat()} · {n}</title></circle>' if n else "/>"))
    return "".join(out)


ACT_CSS = (
    ".bar{transform-box:fill-box;transform-origin:bottom;animation:grow 1.1s cubic-bezier(.2,.9,.3,1) both}"
    "@keyframes grow{from{transform:scaleY(0)}}"
    ".num{animation:fade .5s both}@keyframes fade{from{opacity:0}}"
    ".scan{animation:scan 6s linear infinite}@keyframes scan{0%,3%{opacity:.35}8%,100%{opacity:0}}"
)


def render(years, days, now, preview, mobile=False):
    total = sum(years.values())
    longest, current = streaks(days, now.date())
    best_y = max(years, key=years.get)
    busiest = max(days, key=days.get) if days else None
    noun = "CONTRIBUTIONS" if preview else "COMMITS"
    scope = "PUBLIC PREVIEW" if preview else "PUBLIC + PRIVATE"
    since = min(years)
    stats = [
        (f"{now.year} {noun}", f"{years.get(now.year, 0):,}"),
        ("BEST YEAR", f"{best_y} · {years[best_y]:,}"),
        ("LONGEST STREAK", f"{longest} days"),
        ("CURRENT STREAK", f"{current} days"),
    ]
    if mobile:
        w = 720
        odo, odo_css = odometer(total, 50, 200, 84, "m")
        cards = "".join(stat(50 + (i % 2) * 320, 300 + (i // 2) * 96, l, v, 300) for i, (l, v) in enumerate(stats))
        bars_y = 560
        bars = year_bars(years, now, 50, bars_y, 620, 260)
        board_y = 960
        board = lampboard(days, now, 30, board_y, 24, 27)
        h = board_y + 2 * (24 * 7 + 54) + 30
    else:
        w = 1200
        odo, odo_css = odometer(total, 60, 205, 104, "d")
        cards = "".join(stat(640 + (i % 2) * 270, 92 + (i // 2) * 96, l, v) for i, (l, v) in enumerate(stats))
        bars_y = 330
        bars = year_bars(years, now, 60, bars_y, 1080, 220)
        board_y = 680
        board = lampboard(days, now, 70, board_y, 20, 53)
        h = board_y + 20 * 7 + 60
    busy = f" · busiest day {busiest.strftime('%d %b %Y')} ({days[busiest]})" if busiest and days[busiest] else ""
    body = (
        defs() + frame(w, h, f"CIPHER LOG · {scope}", f"UPDATED {now.strftime('%Y-%m-%d %H:%M')} UTC")
        + f'<text x="{50 if mobile else 60}" y="{90 if mobile else 88}" class="m" font-size="14" fill="{CYAN}" letter-spacing="3">'
          f'ALL-TIME {noun} · SINCE {since}<tspan class="blink">_</tspan></text>'
        + odo
        + f'<text x="{50 if mobile else 64}" y="{bars_y - 28}" class="m" font-size="14" fill="{DIM}" letter-spacing="3">{noun} BY YEAR</text>'
        + cards + bars
        + f'<text x="{30 if mobile else 70}" y="{board_y - 40}" class="m" font-size="14" fill="{DIM}" letter-spacing="3">'
          f'{now.year} LAMPBOARD{busy.upper() if not mobile else ""}</text>'
        + board + overlay(w, h)
    )
    desc = (f"{total:,} all-time {noun.lower()} ({scope.lower()}) since {since}. By year: "
            + ", ".join(f"{y}: {n:,}" for y, n in sorted(years.items()))
            + f". Longest streak {longest} days, current streak {current} days.")
    return svg(w, h, body, odo_css + ACT_CSS, f"Cipher log — {total:,} {noun.lower()}", desc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ASSETS / "cipher-log.svg")
    parser.add_argument("--mobile-output", type=Path, default=ASSETS / "cipher-log-mobile.svg")
    parser.add_argument("--public-preview", action="store_true")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if args.public_preview:
        years, days = public_activity(now)
    else:
        token = os.environ.get("PROFILE_ACTIVITY_TOKEN")
        if not token:
            parser.exit(2, "Set PROFILE_ACTIVITY_TOKEN, or pass --public-preview.\n")
        years, days = owner_activity(token, now)
    assert sum(years.values()) >= 0 and years, "no years returned"
    args.output.write_text(render(years, days, now, args.public_preview), encoding="utf-8", newline="\n")
    args.mobile_output.write_text(render(years, days, now, args.public_preview, mobile=True), encoding="utf-8", newline="\n")
    print("Cipher log:", {y: n for y, n in sorted(years.items())})


if __name__ == "__main__":
    main()
