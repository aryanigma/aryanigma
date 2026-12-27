"""python scripts/test_activity.py — offline checks for the hoard."""
from datetime import date, datetime, timedelta, timezone
import xml.dom.minidom

from generate_activity import is_mine, parse_claims, render, streaks

today = date(2026, 12, 9)
days = {today - timedelta(i): 1 for i in range(1, 4)} | {today: 0, today - timedelta(10): 1}
assert streaks(days, today) == (3, 3), streaks(days, today)

now = datetime(2026, 12, 9, 12, tzinfo=timezone(timedelta(hours=5)))
dates = [date(2025, 3, 1)] * 13 + [date(2026, 1, 1) + timedelta(i % 340) for i in range(690)]
current, archive = render(dates, now), render(dates, now, archive=True)
for out in (current, archive):
    xml.dom.minidom.parseString(out)
assert "690 commits in 2026" in current and "703 across all years" in current
assert "2025: 13" in archive
xml.dom.minidom.parseString(render([], now, archive=True))  # a fresh account still renders
claims = parse_claims("Org/Shared contact@team.org\n\nOrg/Named contact@team.org Team Bot\n")
c = lambda login, name, email: {"author": {"login": login} if login else None, "commit": {"author": {"name": name, "email": email}}}
assert is_mine(c("aryanigma", "x", "x@y"), "a/b", claims)
assert is_mine(c(None, "Aryan Ali Khan", "work@team.org"), "a/b", claims)        # signed with my name
assert is_mine(c("TeamBot", "Team", "contact@team.org"), "org/shared", claims)   # claimed shared account
assert not is_mine(c("TeamBot", "Team", "contact@team.org"), "org/other", claims)  # claim is per repo
assert is_mine(c("TeamBot", "Team Bot", "contact@team.org"), "org/named", claims)     # claim limited to one author name
assert not is_mine(c("TeamBot", "Rayyan", "contact@team.org"), "org/named", claims)
assert not is_mine(c("github-actions[bot]", "aryanigma", "x"), "a/b", claims)   # the refresh bot never counts
assert not is_mine(c("rayyan-41", "Rayyan", "r@x"), "a/b", claims)
print("ok")
