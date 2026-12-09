"""Render the Hoard: every commit you authored, on every branch of every repo you can reach, by year.

GitHub's own graph only counts default-branch commits in repos it attributes to you. This walks all branches of
every repo you own, collaborate on, or reach through an organisation, and dedupes commits by SHA. Only counts and
dates leave the script: no repository names, messages or SHAs are written to the image.

  PROFILE_ACTIVITY_TOKEN=<classic token: repo, read:org> python scripts/generate_activity.py
"""

import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import random
import sys
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from build_profile import BRONZE, MUTED, NIGHT, PALE, gradients, sparkle, svg
from pixel import MATS, OUTLINE, Canvas, rects
from typeset import outline

PROFILE = "aryanigma"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
LOCAL_TZ = timezone(timedelta(hours=5))  # Pakistan time, so late-night commits land on the right day
API = "https://api.github.com"


# ------------------------------------------------------------------ data

def pages(token, url):
    """GET every page of a list endpoint."""
    out = []
    while url:
        req = Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                                    "User-Agent": "aryanigma-profile/5.0"})
        with urlopen(req, timeout=60) as r:
            out += json.load(r)
            link = r.headers.get("Link") or ""
        url = next((p.split(";")[0].strip()[1:-1] for p in link.split(",") if 'rel="next"' in p), None)
    return out


def commit_dates(token):
    with urlopen(Request(f"{API}/user", headers={"Authorization": f"Bearer {token}", "User-Agent": "aryanigma-profile/5.0"}), timeout=60) as r:
        if json.load(r)["login"].casefold() != PROFILE:
            raise SystemExit(f"PROFILE_ACTIVITY_TOKEN must belong to @{PROFILE}")
    repos = pages(token, f"{API}/user/repos?affiliation=owner,collaborator,organization_member&per_page=100")
    seen, skipped = {}, 0
    for repo in repos:
        if not repo["size"]:
            continue  # empty repos answer 409
        try:
            for branch in pages(token, f"{repo['url']}/branches?per_page=100"):
                for c in pages(token, f"{repo['url']}/commits?per_page=100&author={PROFILE}&sha={quote(branch['name'], safe='')}"):
                    seen[c["sha"]] = c["commit"]["author"]["date"]
        except HTTPError as e:  # e.g. an org that needs SSO authorisation for this token
            skipped += 1
            print(f"skipped a repository (HTTP {e.code})", file=sys.stderr)
    print(f"{len(repos)} repositories, {skipped} skipped, {len(seen)} unique commits", file=sys.stderr)
    return [datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(LOCAL_TZ).date() for d in seen.values()]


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

def text(s, x, y, size, fill, anchor="start", tracking=0.0, extra=""):
    d, _ = outline(s, x, y, size, anchor, tracking)
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def mound(n, top):
    """A pixel heap of coins and a few gems: wider and taller with more commits."""
    rng = random.Random(n)
    r = 3 + 21 * (n / top) ** .55 if n else 0
    c = Canvas(52, 30)
    if not r:
        c.line((22, 29), (30, 29), .6, "s")  # an empty year still marks its place
        return c.colours()
    tall = r * .8
    c.poly([(26 - r, 30)] + [(26 + dx, 30 - tall * (1 - abs(dx) / r) ** 1.25) for dx in [r * (k / 10 - 1) for k in range(21)]] + [(26 + r, 30)], "g")
    for _ in range(int(r * .7)):  # coins resting on the slope
        dx = rng.uniform(-r * .85, r * .85)
        c.ellipse(26 + dx, 30 - tall * (1 - abs(dx) / r) ** 1.25 + .6, 1.5, 1.1, "g")
    col = c.colours()
    for (x, y), v in list(col.items()):
        if v != MATS["g"][0]:
            continue
        roll = rng.random()
        if (x + 2 * y) % 5 == 0:
            col[(x, y)] = MATS["g"][2]  # coin rims
        elif roll < .07:
            col[(x, y)] = "#fff6d0"
        elif roll < .085:
            col[(x, y)] = rng.choice(("#d6304a", "#3fbf7f", "#4aa3ff"))
    return col


def hoard(years, x, y, w, scale, now):
    items = sorted(years.items())
    top = max(years.values()) or 1
    slot = w / len(items)
    out = []
    for i, (yr, n) in enumerate(items):
        cx = x + slot * i + slot / 2
        live = yr == now.year
        pile = mound(n, top)
        peak = min((py for (_, py), col in pile.items() if col != OUTLINE), default=29)
        out.append(f'<g transform="translate({cx - 26 * scale:.0f} {y - 30 * scale:.0f}) scale({scale})" shape-rendering="crispEdges">{rects(pile)}</g>')
        out.append(text(f"{n:,}", cx, y - (30 - peak) * scale - 14, 26, PALE, "middle"))
        out.append(text(str(yr), cx, y + 30, 16, BRONZE if live else MUTED, "middle", 3))
    return "".join(out)


def embers(days, now, x, y, w):
    """This year as a row of pixel embers: one per day, brighter with more commits."""
    first = date(now.year, 1, 1)
    count = (date(now.year, 12, 31) - first).days + 1
    step = w / count
    top = max((days.get(first + timedelta(i), 0) for i in range(count)), default=0) or 1
    cells = []
    for i in range(count):
        d = first + timedelta(i)
        n = days.get(d, 0)
        if d > now.date():
            continue
        if not n:
            cells.append(f'<rect x="{x + i * step:.1f}" y="{y - 2}" width="{step:.1f}" height="2" fill="#2a3142"/>')
            continue
        level = min(4, 1 + int(4 * (n / top) ** .5))
        colour = ("#8a2a12", "#e0561f", "#ff9a2e", "#ffd05a", "#fff3c4")[level]
        hh = 4 * (level + 1)
        cells.append(f'<rect x="{x + i * step:.1f}" y="{y - hh}" width="{step:.1f}" height="{hh}" fill="{colour}"><title>{d:%d %b} · {n}</title></rect>')
    months = "".join(text(date(now.year, m, 1).strftime("%b").upper(), x + (date(now.year, m, 1) - first).days * step, y + 22, 11, MUTED, tracking=2)
                     for m in range(1, 13))
    return f'<g shape-rendering="crispEdges">{"".join(cells)}</g>{months}'


def glints(rng, area, n=9):
    x0, y0, x1, y1 = area
    return "".join(
        sparkle(round(rng.uniform(x0, x1)), round(rng.uniform(y0, y1)), rng.choice((4, 5, 7)), "#ffe39a",
                f'opacity="0" style="animation:glint {rng.uniform(2.5, 5):.1f}s ease-in-out {-rng.uniform(0, 5):.1f}s infinite"')
        for _ in range(n))


CSS = "@keyframes glint{0%,70%,100%{opacity:0}80%{opacity:1}}"


def render(dates, now, mobile=False):
    days = Counter(dates)
    years = Counter(d.year for d in dates) or Counter({now.year: 0})
    total = sum(years.values())
    longest, current = streaks(days, now.date())
    busiest = max(days, key=days.get) if days else None
    facts = [f"longest streak  {longest} days", f"current streak  {current} days"]
    if busiest:
        facts.append(f"busiest day  {busiest:%d %B}, {days[busiest]} commits")
    rng = random.Random(9)
    w = 720 if mobile else 1200
    lx = 56 if mobile else 64
    title, tw = outline("THE HOARD", lx, 74, 34, tracking=6)
    head = (f'<path d="{title}" fill="{PALE}"/><rect x="{lx}" y="90" width="{tw:.0f}" height="2" fill="url(#bronze)"/>'
            + sparkle(round(lx + tw / 2), 91, 5, "#ecd08a")
            + text("EVERY COMMIT, EVERY BRANCH, EVERY REPOSITORY", lx, 120, 13, MUTED, tracking=2.6))
    if mobile:
        nums = (text(f"{total:,}", lx - 4, 232, 104, "url(#bronze)") + text("commits, public and private", lx, 270, 20, PALE)
                + "".join(text(s, lx, 314 + i * 28, 17, MUTED) for i, s in enumerate(facts)))
        pile = hoard(years, 40, 620, 640, 7, now)
        ey, h = 760, 820
    else:
        nums = (text(f"{total:,}", lx - 6, 250, 120, "url(#bronze)") + text("commits, public and private", lx, 292, 22, PALE)
                + "".join(text(s, lx, 338 + i * 28, 17, MUTED) for i, s in enumerate(facts)))
        pile = hoard(years, 560, 360, 580, 7, now)
        ey, h = 500, 560
    body = (
        f"<defs>{gradients()}"
        f'<linearGradient id="panel" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="#1b2030"/></linearGradient>'
        f"</defs>"
        f'<rect width="{w}" height="{h}" fill="url(#panel)"/>'
        + head + nums + pile
        + glints(rng, (w * .5 if not mobile else 60, 180 if not mobile else 420, w - 60, 340 if not mobile else 600))
        + text(f"{now.year}, ONE EMBER A DAY", lx, ey - 40, 12, MUTED, tracking=3)
        + embers(days, now, lx, ey, w - 2 * lx)
        + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>'
    )
    desc = (f"{total:,} commits on every branch of every repository, public and private. By year: "
            + ", ".join(f"{y}: {n:,}" for y, n in sorted(years.items()))
            + f". Longest streak {longest} days, current streak {current} days.")
    return svg(w, h, body, CSS, f"The hoard — {total:,} commits", desc)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=ASSETS / "hoard.svg")
    parser.add_argument("--mobile-output", type=Path, default=ASSETS / "hoard-mobile.svg")
    args = parser.parse_args()
    token = os.environ.get("PROFILE_ACTIVITY_TOKEN")
    if not token:
        parser.exit(2, "Set PROFILE_ACTIVITY_TOKEN (classic token with repo + read:org).\n")
    now = datetime.now(LOCAL_TZ)
    dates = commit_dates(token)
    args.output.write_text(render(dates, now), encoding="utf-8", newline="\n")
    args.mobile_output.write_text(render(dates, now, mobile=True), encoding="utf-8", newline="\n")
    print("Hoard:", dict(sorted(Counter(d.year for d in dates).items())))


if __name__ == "__main__":
    main()
