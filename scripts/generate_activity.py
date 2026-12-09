"""Render the Chronicle: every commit you authored, on every branch of every repo you can reach, by year.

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

from build_profile import BRONZE, CRIMSON, EMBER, FLAME, MUTED, NIGHT, PALE, gradients, svg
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


def banners(years, x, y, w, h, now):
    """One hanging banner per year, length by commits, swaying on a bronze rod."""
    items = sorted(years.items())
    top = max(years.values()) or 1
    slot = w / len(items)
    bw = min(96, slot * .62)
    out = [f'<path d="M{x - 10} {y}H{x + w + 10}" stroke="{BRONZE}" stroke-width="5" stroke-linecap="round"/>',
           f'<circle cx="{x - 14}" cy="{y}" r="7" fill="url(#bronze)"/><circle cx="{x + w + 14}" cy="{y}" r="7" fill="url(#bronze)"/>']
    rng = random.Random(4)
    for i, (yr, n) in enumerate(items):
        length = 110 + (h - 110) * n / top
        bx = x + slot * i + (slot - bw) / 2
        cx = bx + bw / 2
        live = yr == now.year
        cloth = "url(#live)" if live else "url(#cloth)"
        notch = 26
        shape = (f"M{bx:.0f} {y + 6}H{bx + bw:.0f}V{y + length:.0f}L{cx:.0f} {y + length - notch:.0f}L{bx:.0f} {y + length:.0f}Z")
        sway = rng.uniform(3.5, 5.5)
        out.append(
            f'<g><animateTransform attributeName="transform" type="rotate" values="-1.2 {cx:.0f} {y};1.2 {cx:.0f} {y};-1.2 {cx:.0f} {y}" '
            f'dur="{sway:.1f}s" begin="{-rng.uniform(0, sway):.1f}s" repeatCount="indefinite" calcMode="spline" keySplines=".5 0 .5 1;.5 0 .5 1"/>'
            f'<path d="{shape}" fill="{cloth}"/>'
            f'<path d="{shape}" fill="none" stroke="{BRONZE}" stroke-opacity=".55" stroke-width="1.5" transform="translate(0 0)"/>'
            f'<path d="M{bx + 6:.0f} {y + 12}H{bx + bw - 6:.0f}" stroke="{BRONZE}" stroke-opacity=".5"/>'
            + text(str(yr), cx, y + 40, 20, PALE, "middle", 2)
            + text(f"{n:,}", cx, y + length - notch - 14, 26 if bw > 70 else 20, "url(#bronze)", "middle")
            + "</g>"
        )
    return "".join(out)


def embers(days, now, x, y, w, h):
    """This year as a line of embers: one stroke per day, height by commits."""
    first = date(now.year, 1, 1)
    count = (date(now.year, 12, 31) - first).days + 1
    step = w / count
    top = max((days.get(first + timedelta(i), 0) for i in range(count)), default=0) or 1
    strokes = []
    for i in range(count):
        d = first + timedelta(i)
        n = days.get(d, 0)
        if d > now.date():
            strokes.append(f'<path d="M{x + i * step:.1f} {y}v-2" stroke="{MUTED}" stroke-opacity=".25"/>')
        elif n:
            hh = 6 + (h - 6) * (n / top) ** .6
            strokes.append(f'<path d="M{x + i * step:.1f} {y}v-{hh:.1f}" stroke="{FLAME if n >= top * .5 else EMBER}" stroke-opacity="{.55 + .45 * n / top:.2f}"><title>{d:%d %b} · {n}</title></path>')
        else:
            strokes.append(f'<path d="M{x + i * step:.1f} {y}v-2" stroke="{MUTED}" stroke-opacity=".5"/>')
    months = "".join(text(date(now.year, m, 1).strftime("%b").upper(), x + (date(now.year, m, 1) - first).days * step, y + 26, 12, MUTED, tracking=2)
                     for m in range(1, 13))
    return (f'<clipPath id="reveal"><rect x="{x - 4}" y="{y - h - 10}" width="{w + 8}" height="{h + 14}" class="reveal"/></clipPath>'
            f'<g clip-path="url(#reveal)" stroke-width="{max(1.2, step * .62):.1f}" stroke-linecap="round">{"".join(strokes)}</g>{months}')


def sparks(rng, x, y, w, n=14):
    out, css = [], []
    for i in range(n):
        sx, dur = rng.uniform(x, x + w), rng.uniform(4, 8)
        out.append(f'<circle cx="{sx:.0f}" cy="{y}" r="{rng.uniform(1, 2):.1f}" fill="{FLAME}" style="animation:rise{i} {dur:.1f}s linear {-rng.uniform(0, dur):.1f}s infinite"/>')
        css.append(f"@keyframes rise{i}{{from{{transform:none;opacity:0}}15%{{opacity:.9}}to{{transform:translate({rng.uniform(-30, 30):.0f}px,-{rng.uniform(60, 120):.0f}px);opacity:0}}}}")
    return "".join(out), "".join(css)


CSS = (".reveal{transform-box:fill-box;transform-origin:left;animation:reveal 2.6s cubic-bezier(.3,.7,.2,1) .4s both}"
       "@keyframes reveal{from{transform:scaleX(0)}}")


def render(dates, now, mobile=False):
    days = Counter(dates)
    years = Counter(d.year for d in dates) or Counter({now.year: 0})
    total = sum(years.values())
    longest, current = streaks(days, now.date())
    busiest = max(days, key=days.get) if days else None
    lines = [
        f"longest streak  ·  {longest} days",
        f"current streak  ·  {current} days",
    ] + ([f"busiest day  ·  {busiest:%d %B} — {days[busiest]} commits"] if busiest else [])
    rng = random.Random(9)
    if mobile:
        w, lx = 720, 60
        head = (text("THE CHRONICLE", lx, 80, 18, BRONZE, tracking=6)
                + text(f"{total:,}", lx - 4, 200, 120, "url(#bronze)")
                + text("commits — every branch, every repository", lx, 246, 23, PALE)
                + text("public and private, counted by the hour", lx, 278, 18, MUTED)
                + "".join(text(s, lx, 330 + i * 32, 19, PALE) for i, s in enumerate(lines)))
        ban = banners(years, 90, 460, 540, 300, now)
        ey = 900
        ember = embers(days, now, 60, ey, 600, 70)
        h = ey + 60
    else:
        w, lx = 1200, 70
        head = (text("THE CHRONICLE", lx, 84, 18, BRONZE, tracking=6)
                + text(f"{total:,}", lx - 6, 214, 132, "url(#bronze)")
                + text("commits — every branch, every repository", lx, 262, 24, PALE)
                + text("public and private, counted by the hour", lx, 294, 18, MUTED)
                + "".join(text(s, lx, 350 + i * 32, 19, PALE) for i, s in enumerate(lines)))
        ban = banners(years, 640, 74, 480, 330, now)
        ey = 590
        ember = embers(days, now, 70, ey, 1060, 80)
        h = ey + 56
    rise, rise_css = sparks(rng, 70, ey - 6, w - 140)
    ember_label = text(f"{now.year}, DAY BY DAY", lx, ey - 104 if not mobile else ey - 94, 13, MUTED, tracking=4)
    body = (
        f"<defs>{gradients()}"
        f'<linearGradient id="panel" x2="0" y2="1"><stop stop-color="#0b1017"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>'
        f'<linearGradient id="cloth" x2="0" y2="1"><stop stop-color="#4a1616"/><stop offset="1" stop-color="#2a0c0c"/></linearGradient>'
        f'<linearGradient id="live" x2="0" y2="1"><stop stop-color="#7a2414"/><stop offset="1" stop-color="{CRIMSON}"/></linearGradient>'
        f'<linearGradient id="ember" x1="0" y1="1" x2="0" y2="0" gradientUnits="objectBoundingBox"><stop stop-color="{EMBER}"/><stop offset="1" stop-color="{FLAME}"/></linearGradient>'
        f"</defs>"
        f'<rect width="{w}" height="{h}" rx="10" fill="url(#panel)"/>'
        f'<rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="6" fill="none" stroke="{BRONZE}" stroke-opacity=".25"/>'
        + head + ban + ember_label + ember + rise
    )
    desc = (f"{total:,} commits on every branch of every repository, public and private. By year: "
            + ", ".join(f"{y}: {n:,}" for y, n in sorted(years.items()))
            + f". Longest streak {longest} days, current streak {current} days.")
    return svg(w, h, body, CSS + rise_css, f"The Chronicle — {total:,} commits", desc)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=ASSETS / "chronicle.svg")
    parser.add_argument("--mobile-output", type=Path, default=ASSETS / "chronicle-mobile.svg")
    args = parser.parse_args()
    token = os.environ.get("PROFILE_ACTIVITY_TOKEN")
    if not token:
        parser.exit(2, "Set PROFILE_ACTIVITY_TOKEN (classic token with repo + read:org).\n")
    now = datetime.now(LOCAL_TZ)
    dates = commit_dates(token)
    args.output.write_text(render(dates, now), encoding="utf-8", newline="\n")
    args.mobile_output.write_text(render(dates, now, mobile=True), encoding="utf-8", newline="\n")
    print("Chronicle:", dict(sorted(Counter(d.year for d in dates).items())))


if __name__ == "__main__":
    main()
