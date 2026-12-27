"""Render the Hoard: every commit you authored, on every branch of every repo you can reach, by year.

GitHub's own graph only counts default-branch commits in repos it attributes to you. This walks all branches of
every repo you own, collaborate on, or reach through an organisation, and dedupes commits by SHA. A commit is yours
if it is linked to your login, signed with one of MY_NAMES, or matches a PROFILE_CLAIMS line; bots never count. Only counts and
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
START_YEAR = 2022  # the account opened in January 2022; earlier vaults go back to here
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


MY_NAMES = {"aryan ali khan", "aryanigma", "aryan-minhas"}  # author names you commit under, whatever the email


def parse_claims(text):
    """PROFILE_CLAIMS secret: one 'owner/repo email [author name]' per line, for repos where you committed through a shared
    account. Kept in a secret so private repository names never appear in this public code."""
    claims = set()
    for line in (text or "").splitlines():
        if line.strip():
            repo, email, *name = line.casefold().split(maxsplit=2)
            claims.add((repo, email, name[0].strip() if name else None))
    return claims


def is_mine(commit, repo, claims):
    author = commit["commit"]["author"]
    login = (commit.get("author") or {}).get("login") or ""
    if login.endswith("[bot]"):
        return False  # the refresh job and other bots never count
    return (login.casefold() == PROFILE or author["name"].casefold() in MY_NAMES
            or any((repo.casefold(), author["email"].casefold(), name) in claims
                   for name in (None, author["name"].casefold())))


def commit_dates(token, claims=frozenset()):
    """Your commits as (local date, the repo's main language) pairs, one per unique SHA."""
    with urlopen(Request(f"{API}/user", headers={"Authorization": f"Bearer {token}", "User-Agent": "aryanigma-profile/5.0"}), timeout=60) as r:
        if json.load(r)["login"].casefold() != PROFILE:
            raise SystemExit(f"PROFILE_ACTIVITY_TOKEN must belong to @{PROFILE}")
    repos = pages(token, f"{API}/user/repos?affiliation=owner,collaborator,organization_member&per_page=100")
    seen, skipped = {}, 0
    for repo in repos:
        if not repo["size"]:
            continue  # empty repos answer 409
        if repo["full_name"].casefold() == f"{PROFILE}/{PROFILE}":
            continue  # the profile repo itself never counts, so editing or refreshing it can't inflate the total
        try:
            for branch in pages(token, f"{repo['url']}/branches?per_page=100"):
                for c in pages(token, f"{repo['url']}/commits?per_page=100&sha={quote(branch['name'], safe='')}"):
                    if is_mine(c, repo["full_name"], claims):
                        seen[c["sha"]] = (c["commit"]["author"]["date"], repo["language"] or "Other")
        except HTTPError as e:  # e.g. an org that needs SSO authorisation for this token
            skipped += 1
            print(f"skipped a repository (HTTP {e.code})", file=sys.stderr)
    print(f"{len(repos)} repositories, {skipped} skipped, {len(seen)} unique commits", file=sys.stderr)
    return [(datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(LOCAL_TZ).date(), lang) for d, lang in seen.values()]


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

def text(s, x, y, size, fill, anchor="start", tracking=0.0, face="label"):
    d, w = outline(s, x, y, size, anchor, tracking, face)
    return f'<path d="{d}" fill="{fill}"/>'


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


COIN = ("#5a4416", "#8a6a24", "#c9a24a", "#e9c46a", "#fff1b8")


def coin(x, y, level, title):
    """An 11px pixel coin, brighter with more commits; an empty day is a dim socket."""
    if not level:
        return f'<rect x="{x + 4}" y="{y + 4}" width="3" height="3" fill="#262c3a"/>'
    c, rim = COIN[level], COIN[max(level - 2, 0)]
    return (f'<g><title>{title}</title><rect x="{x + 3}" y="{y}" width="5" height="11" fill="{rim}"/><rect x="{x}" y="{y + 3}" width="11" height="5" fill="{rim}"/>'
            f'<rect x="{x + 1}" y="{y + 1}" width="9" height="9" fill="{rim}"/><rect x="{x + 2}" y="{y + 2}" width="7" height="7" fill="{c}"/>'
            f'<rect x="{x + 3}" y="{y + 3}" width="2" height="2" fill="#fff6d0" opacity=".8"/></g>')


def calendar(days, year, now, x, y, cell=17):
    first = date(year, 1, 1)
    offset = (first.weekday() + 1) % 7  # Sunday-first rows, like GitHub
    last = date(year, 12, 31)
    out = []
    d = first
    while d <= last:
        wk, wd = ((d - first).days + offset) // 7, ((d - first).days + offset) % 7
        cx, cy = x + wk * cell, y + wd * cell
        if d.day == 1:
            out.append(text(d.strftime("%b").upper(), cx, y - 12, 13, MUTED, tracking=2))
        if d <= now.date():
            n = days.get(d, 0)
            level = 0 if not n else 1 if n < 3 else 2 if n < 6 else 3 if n < 12 else 4
            out.append(coin(cx, cy, level, f"{d:%d %b %Y} · {n} commit{'' if n == 1 else 's'}"))
        d += timedelta(days=1)
    return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'


def glints(rng, area, n=7):
    x0, y0, x1, y1 = area
    return "".join(
        sparkle(round(rng.uniform(x0, x1)), round(rng.uniform(y0, y1)), rng.choice((4, 5, 7)), "#ffe39a",
                f'opacity="0" style="animation:glint {rng.uniform(2.5, 5):.1f}s ease-in-out {-rng.uniform(0, 5):.1f}s infinite"')
        for _ in range(n))


CSS = "@keyframes glint{0%,70%,100%{opacity:0}80%{opacity:1}}"
PANEL_W, PANEL_H = 1200, 450


def panel(days, years, year, now, oy=0):
    """One year: count, runs, a coin heap scaled against the best year, and a coin per day."""
    n = years.get(year, 0)
    year_days = {d: c for d, c in days.items() if d.year == year}
    longest, current = streaks(year_days, now.date() if year == now.year else date(year, 12, 31))
    facts = [f"LONGEST RUN  {longest} DAYS"] + ([f"CURRENT RUN  {current} DAYS"] if year == now.year else [])
    rng = random.Random(year)
    heap = mound(n, max(years.values()) or 1)
    return (
        f'<g transform="translate(0 {oy})">'
        f'<rect width="{PANEL_W}" height="{PANEL_H}" fill="url(#panel)"/>'
        + text(str(year), 64, 70, 20, BRONZE, tracking=6)
        + f'<rect x="64" y="84" width="60" height="2" fill="url(#bronze)"/>'
        + text(f"{n:,}", 58, 192, 104, "url(#bronze)", face="bold")
        + text("commits" if n != 1 else "commit", 64, 228, 24, MUTED, face="italic")
        + "".join(text(s, 380 + i * 270, 150, 15, PALE, tracking=2.5) for i, s in enumerate(facts))
        + f'<g transform="translate({1150 - 52 * 6} {40}) scale(6)" shape-rendering="crispEdges">{rects(heap)}</g>'
        + glints(rng, (850, 60, 1140, 210))
        + calendar(days, year, now, (PANEL_W - 53 * 17) / 2, 296)
        + f'<rect x=".5" y=".5" width="{PANEL_W - 1}" height="{PANEL_H - 1}" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/>'
        + "</g>"
    )


def document(inner, h, title, desc):
    defs = (f"<defs>{gradients()}"
            f'<linearGradient id="panel" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset="1" stop-color="#1b2030"/></linearGradient></defs>')
    return svg(PANEL_W, h, defs + inner, CSS, title, desc)


def render(dates, now, archive=False):
    """This year's panel, or (archive=True) every earlier year stacked newest first."""
    days = Counter(dates)
    years = Counter(d.year for d in dates)
    years.setdefault(now.year, 0)
    total = sum(years.values())
    summary = ", ".join(f"{y}: {n:,}" for y, n in sorted(years.items()))
    if not archive:
        return document(panel(days, years, now.year, now), PANEL_H, f"{now.year}: {years[now.year]:,} commits",
                        f"{years[now.year]:,} commits in {now.year} on every branch of every repository, public and private. "
                        f"{total:,} across all years ({summary}).")
    past = range(now.year - 1, min(START_YEAR, *years) - 1, -1)
    gap, inner, y0 = 24, [], 0
    for y in past:
        if not years.get(y) and y != START_YEAR:
            continue  # years with no commits are left out; only the opening year is marked
        if years.get(y):
            inner.append(panel(days, years, y, now, y0))
            y0 += PANEL_H + gap
        else:  # an empty year is a short strip, not a blank calendar
            note = "THE VAULT OPENED  ·  JANUARY 2022"
            inner.append(f'<g transform="translate(0 {y0})"><rect width="{PANEL_W}" height="110" fill="url(#panel)"/>'
                         + text(str(y), 64, 66, 20, BRONZE, tracking=6) + f'<rect x="64" y="80" width="60" height="2" fill="url(#bronze)"/>'
                         + text(note, 380, 64, 15, MUTED, tracking=3)
                         + f'<rect x=".5" y=".5" width="{PANEL_W - 1}" height="109" fill="none" stroke="{BRONZE}" stroke-opacity=".35"/></g>')
            y0 += 110 + gap
    return document("".join(inner), max(y0 - gap, 110), "Earlier years",
                    f"Commits in earlier years: {summary}. The account opened in January {START_YEAR}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out-dir", type=Path, default=ASSETS)
    args = parser.parse_args()
    token = os.environ.get("PROFILE_ACTIVITY_TOKEN")
    if not token:
        parser.exit(2, "Set PROFILE_ACTIVITY_TOKEN (classic token with repo + read:org).\n")
    now = datetime.now(LOCAL_TZ)
    found = commit_dates(token, parse_claims(os.environ.get("PROFILE_CLAIMS")))
    dates = [d for d, _ in found]
    (args.out_dir / "hoard.svg").write_text(render(dates, now), encoding="utf-8", newline="\n")
    (args.out_dir / "hoard-archive.svg").write_text(render(dates, now, archive=True), encoding="utf-8", newline="\n")
    days, today = Counter(dates), now.date()
    longest, current = streaks(days, today)
    stats = {"years": dict(sorted(Counter(d.year for d in dates).items())), "longest": longest, "current": current,
             "month": sum(n for d, n in days.items() if (d.year, d.month) == (today.year, today.month)),
             "week": sum(n for d, n in days.items() if 0 <= (today - d).days < 7),
             "languages": dict(Counter(lang for _, lang in found).most_common())}  # only language names, never repo names
    (args.out_dir / "stats.json").write_text(json.dumps(stats), encoding="utf-8")
    print("Hoard:", dict(sorted(Counter(d.year for d in dates).items())))


if __name__ == "__main__":
    main()
