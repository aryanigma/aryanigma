"""python scripts/test_activity.py — offline checks for the hoard."""
from datetime import date, datetime, timedelta, timezone
import xml.dom.minidom

from generate_activity import render, streaks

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
print("ok")
