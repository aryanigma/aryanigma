"""python scripts/test_activity.py — offline checks for the chronicle."""
from datetime import date, datetime, timedelta, timezone
import xml.dom.minidom

from generate_activity import render, streaks

today = date(2026, 12, 9)
days = {today - timedelta(i): 1 for i in range(1, 4)} | {today: 0, today - timedelta(10): 1}
assert streaks(days, today) == (3, 3), streaks(days, today)

now = datetime(2026, 12, 9, 12, tzinfo=timezone(timedelta(hours=5)))
dates = [date(2025, 3, 1)] * 13 + [date(2026, 1, 1) + timedelta(i % 340) for i in range(690)]
for mobile in (False, True):
    out = render(dates, now, mobile=mobile)
    xml.dom.minidom.parseString(out)
    assert "703 commits" in out and "2026: 690" in out and "2025: 13" in out
assert "0 commits" in render([], now)  # a fresh account still renders
print("ok")
