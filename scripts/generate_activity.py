"""Render public preview or owner-authorized commit totals and contribution activity."""

import argparse
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen


PROFILE = "aryanigma"
ASSETS = Path(__file__).resolve().parents[1] / "assets"
GRAPHQL_URL = "https://api.github.com/graphql"
CALENDAR_URL = f"https://github.com/users/{PROFILE}/contributions"

OVERVIEW = """
query ProfileActivity {
  viewer {
    login
    createdAt
    contributionsCollection {
      restrictedContributionsCount
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


class CalendarHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "ContributionCalendar-day" in attrs.get("class", "").split():
            self.dates[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip" and attrs.get("for", "").startswith("contribution-day-component-"):
            self.tooltip = attrs["for"]

    def handle_data(self, data):
        if self.tooltip:
            match = re.search(r"\b(No|[\d,]+)\s+contributions?\b", data, re.IGNORECASE)
            if match:
                value = match[1].replace(",", "")
                self.counts[self.tooltip] = 0 if value.lower() == "no" else int(value)

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.tooltip = None


def metric(value):
    if type(value) is not int or value < 0:
        raise ValueError("GitHub returned an invalid activity count")
    return value


def current_year(days, now):
    first = date(now.year, 1, 1)
    end = now.date()
    observed = {day: n for day, n in days.items() if first <= day <= end}
    if not observed or min(observed) != first or (max(observed)-first).days != len(observed)-1:
        raise ValueError("GitHub did not return a complete current-year calendar")
    if (end-max(observed)).days > 1:
        raise ValueError("GitHub returned a stale current-year calendar")
    return observed


def public_preview(now):
    url = f"{CALENDAR_URL}?from={now.year}-01-01&to={now.date().isoformat()}"
    request = Request(url, headers={"User-Agent": "aryanigma-profile/3.0"})
    with urlopen(request, timeout=25) as response:
        parser = CalendarHTML()
        parser.feed(response.read().decode("utf-8"))
        parser.close()
    dates = {key: day for key, day in parser.dates.items() if day <= now.date()}
    if not dates.keys() <= parser.counts.keys():
        raise ValueError("GitHub did not return all public calendar day counts")
    return current_year({day: parser.counts[key] for key, day in dates.items()}, now)


def github_query(token, query):
    request = Request(
        GRAPHQL_URL,
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "aryanigma-profile/3.0"},
    )
    try:
        with urlopen(request, timeout=25) as response:
            if "partial-results" in response.headers.get("X-GitHub-SSO", "").lower():
                raise ValueError("GitHub reported incomplete organization SSO access")
            granted = response.headers.get("X-OAuth-Scopes")
            if granted is not None and not {"read:user", "user"} & set(granted.replace(" ", "").split(",")):
                raise ValueError("The owner token needs the read:user scope")
            payload = json.load(response)
    except HTTPError as error:
        raise ValueError(f"GitHub rejected the activity request (HTTP {error.code})") from None
    if payload.get("errors") or not payload.get("data"):
        raise ValueError("GitHub could not return owner activity. Check token access and organization SSO.")
    viewer = payload["data"]["viewer"]
    if viewer["login"].casefold() != PROFILE:
        raise ValueError(f"PROFILE_ACTIVITY_TOKEN must belong to @{PROFILE}")
    return viewer


def yearly_query(years, now):
    selections = []
    for year in years:
        if year == now.year:
            end = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        else:
            end = f"{year}-12-31T23:59:59Z"
        selections.append(
            f'y{year}: contributionsCollection(from:"{year}-01-01T00:00:00Z", to:"{end}") '
            "{ totalCommitContributions restrictedContributionsCount }"
        )
    return "query YearlyCommits { viewer { login " + " ".join(selections) + " } }"


def require_full_access(collection):
    if metric(collection["restrictedContributionsCount"]):
        raise ValueError("GitHub reported inaccessible activity. Check token scope and organization authorization.")


def owner_activity(token, now):
    end = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    period = f'contributionsCollection(from:"{now.year}-01-01T00:00:00Z", to:"{end}") {{'
    user = github_query(token, OVERVIEW.replace("contributionsCollection {",period))
    overview = user["contributionsCollection"]
    require_full_access(overview)
    calendar = overview["contributionCalendar"]
    days = {
        date.fromisoformat(day["date"]): metric(day["contributionCount"])
        for week in calendar["weeks"] for day in week["contributionDays"]
    }
    days = current_year(days, now)
    created = date.fromisoformat(user["createdAt"][:10]).year
    if not 2008 <= created <= now.year:
        raise ValueError("GitHub returned an invalid account creation year")
    counts = {}
    # Small batches keep the query bounded even for accounts with a long history.
    for first in range(created, now.year+1, 6):
        span = range(first, min(first+6, now.year+1))
        records = github_query(token, yearly_query(span, now))
        for year in span:
            record = records[f"y{year}"]
            require_full_access(record)
            counts[year] = metric(record["totalCommitContributions"])
    return days, sum(counts.values())



def field(days, now, mobile):
    first = date(now.year,1,1)
    last = date(now.year,12,31)
    start_weekday = (first.weekday()+1)%7
    week_count = ((last-first).days+start_weekday)//7+1
    ranges = [(0,week_count,142)] if not mobile else [(0,27,211),(27,week_count,440)]
    graph = []
    palette = ("#262727","#615843","#887655","#b3a078","#e4cda0")
    gap = 20.5 if not mobile else 20
    for start,end,top in ranges:
        left = 62 if not mobile else 70
        ordered = []
        route = []
        month_labels = []
        for week in range(start,end):
            x = left+(week-start)*gap
            order = range(7) if week%2==0 else range(6,-1,-1)
            for weekday in range(7):
                delta = (week*7+weekday)-start_weekday
                day = first + timedelta(days=delta)
                if not first <= day <= last:
                    continue
                y = top+weekday*gap
                n = days.get(day,0)
                rate = 0 if n<1 else 1 if n<3 else 2 if n<6 else 3 if n<13 else 4
                ordered.append((x,y,day,n,rate))
                if day.day==1:
                    month_labels.append(f'<text x="{x-5:.1f}" y="{top-24}" class="mono" font-size="{17 if mobile else 14}" fill="#bfb8a9">{day.strftime("%b").upper()}</text>')
            route.extend(
                (x,top+weekday*gap)
                for weekday in order
                if first <= first+timedelta(days=week*7+weekday-start_weekday) <= now.date()
            )
        tiles = "".join(
            f'<rect x="{x-7:.1f}" y="{y-7:.1f}" width="14" height="14" rx="1.8" fill="{palette[rate]}" opacity="{.35 if day>now.date() else .89}"'
            + (f'><title>{day.isoformat()} · {n} {"contribution" if n==1 else "contributions"}</title></rect>' if n else '/>')
            for x,y,day,n,rate in ordered
        )
        trail = ""
        if len(route)>1:
            path = "M" + " ".join(f"{x:.1f},{y:.1f}" for x,y in route)
            title = f"trail-{start}"
            leg = ("first" if start == 0 else "second") if mobile else "full"
            key_points = {"full": "0;0.5;1", "first": "0;1;1", "second": "0;0;1"}[leg]
            trail = f'''<g class="moving {leg}">
      <path id="{title}" d="{path}" fill="none"/>
      <path d="{path}" class="snake-tail" pathLength="1000" stroke="#b09161" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="{path}" class="snake-scale" pathLength="1000" stroke="#f3dfb1" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
      <circle r="6.4" fill="#f1d69c" stroke="#7e6340" stroke-width="1.7">
        <animateMotion dur="25s" repeatCount="indefinite" rotate="auto" calcMode="linear" keyTimes="0;0.5;1" keyPoints="{key_points}"><mpath href="#{title}"/></animateMotion>
      </circle>
    </g>'''
        graph.extend([*month_labels,tiles,trail])
    return "\n    ".join(graph)


def render(days, total, now, mobile=False):
    w,h = (656,665) if mobile else (1200,354)
    left = 46 if mobile else 53
    total_label = "—" if total is None else f"{total:,}"
    mode = "Awaiting owner authorization" if total is None else "Public + authorized private"
    scope = "Signed-out preview" if total is None else f"Through {now.date().isoformat()}"
    description = (
        f"All-time total pending owner authorization. {now.year} public-profile contribution snake."
        if total is None else
        f"{total:,} all-time GitHub-attributed commits across public and authorized private repositories. "
        f"Contribution snake from January 1, {now.year}."
    )
    caption_y = 151 if mobile else 98
    mode_y = 116 if mobile else 65
    label_x = left+105 if mobile else left+125
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Commit total and {now.year} contribution snake</title>
  <desc id="desc">{description}</desc>
  <defs>
    <linearGradient id="plate" x2="100%" y2="100%"><stop stop-color="#1c1d1e"/><stop offset=".5" stop-color="#090a0b"/><stop offset="1" stop-color="#151617"/></linearGradient>
    <linearGradient id="metal" x2="0" y2="100%"><stop stop-color="#f2ebdb"/><stop offset="1" stop-color="#bdad91"/></linearGradient>
    <pattern id="scratch" width="43" height="31" patternUnits="userSpaceOnUse"><path d="M0 24 23 0m1 31 19-19m-11 7 8-8" stroke="#cac3b4" opacity=".07" stroke-width=".7"/></pattern>
  </defs>
  <style>
    .mono{{font-family:ui-monospace,Consolas,'Liberation Mono',monospace}}
    .serif{{font-family:Georgia,serif}}
    .snake-tail,.snake-scale{{stroke-dasharray:32 1000;animation:track 25s linear infinite}}
    .first{{animation:hide-first 25s step-end infinite}}
    .second{{animation:show-second 25s step-end infinite}}
    .first :is(.snake-tail,.snake-scale){{animation-name:track-first}}
    .second :is(.snake-tail,.snake-scale){{animation-name:track-second}}
    @keyframes track{{from{{stroke-dashoffset:32}}to{{stroke-dashoffset:-968}}}}
    @keyframes track-first{{0%{{stroke-dashoffset:32}}50%,100%{{stroke-dashoffset:-968}}}}
    @keyframes track-second{{0%,50%{{stroke-dashoffset:32}}100%{{stroke-dashoffset:-968}}}}
    @keyframes hide-first{{0%{{opacity:1}}50%,100%{{opacity:0}}}}
    @keyframes show-second{{0%{{opacity:0}}50%,100%{{opacity:1}}}}
    @media(prefers-reduced-motion:reduce){{.moving{{display:none}}.snake-tail,.snake-scale,.first,.second{{animation:none}}}}
  </style>
  <path d="M1 16 16 1H{w-16}L{w-1} 16V{h-16}L{w-16} {h-1}H16L1 {h-16}Z" fill="url(#plate)" stroke="#a09279"/>
  <path d="M9 20 20 9H{w-20}L{w-9} 20V{h-20}L{w-20} {h-9}H20L9 {h-20}Z" fill="url(#scratch)" stroke="#605952"/>
  <path d="M17 40V25l8-8h19m{w-88} 0h19l8 8v15M17 {h-40}v15l8 8h19m{w-88} 0h19l8-8v-15" stroke="#b5a383" fill="none" opacity=".73"/>
  <text x="{left}" y="{83 if mobile else 79}" class="serif" font-size="{62 if mobile else 64}" font-weight="bold" fill="url(#metal)">{total_label}</text>
  <text x="{label_x if total is None else left}" y="{58 if mobile else 43}" class="mono" font-size="{19 if mobile else 16}" fill="#e0d4be" transform="translate({0 if total is None else min(310, 39*len(total_label)+14)})">ALL-TIME COMMITS</text>
  <text x="{label_x if total is None else left}" y="{85 if mobile else 65}" class="mono" font-size="{17 if mobile else 15}" fill="#b5aa95" transform="translate({0 if total is None else min(310, 39*len(total_label)+14)})">{mode}</text>
  <path d="M{left} {caption_y-27}H{w-left}" stroke="#5a5349"/>
  <text x="{left}" y="{caption_y}" class="mono" font-size="{21 if mobile else 18}" fill="#e4cfaa" letter-spacing="1.2">{now.year} CONTRIBUTION SNAKE</text>
  <text x="{w-left}" y="{h-35}" text-anchor="end" class="mono" font-size="{17 if mobile else 15}" fill="#b9b1a2">{scope}</text>
  <path d="M{left} {h-64}H{w-left}" stroke="#5a5349"/>
  {field(days,now,mobile)}
</svg>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ASSETS/"activity.svg")
    parser.add_argument("--mobile-output", type=Path, default=ASSETS/"activity-mobile.svg")
    parser.add_argument("--public-preview", action="store_true")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    if args.public_preview:
        days, total = public_preview(now), None
    else:
        token = os.environ.get("PROFILE_ACTIVITY_TOKEN")
        if not token:
            parser.exit(2, "Set PROFILE_ACTIVITY_TOKEN to refresh owner activity, or use --public-preview.\n")
        days, total = owner_activity(token, now)
    desktop = render(days, total, now)
    mobile = render(days, total, now, mobile=True)
    args.output.write_text(desktop, encoding="utf-8", newline="\n")
    args.mobile_output.write_text(mobile, encoding="utf-8", newline="\n")
    print("Rendered both commit and snake assets.")


if __name__ == "__main__":
    main()
