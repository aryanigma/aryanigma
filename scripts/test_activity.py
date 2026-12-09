"""python scripts/test_activity.py — offline checks for the cipher log."""
from datetime import date, datetime, timedelta, timezone
import xml.dom.minidom

from generate_activity import render, streaks

today = date(2026, 12, 9)
days = {today - timedelta(i): 1 for i in range(1, 4)} | {today: 0, today - timedelta(10): 1}
assert streaks(days, today) == (3, 3), streaks(days, today)

now = datetime(2026, 12, 9, tzinfo=timezone.utc)
years = {2024: 120, 2025: 480, 2026: 905}
cal = {date(2026, 1, 1) + timedelta(i): i % 7 for i in range(343)}
for mobile in (False, True):
    out = render(years, cal, now, preview=False, mobile=mobile)
    xml.dom.minidom.parseString(out)
    assert "1,505 all-time commits" in out and "2026: 905" in out
print("ok")
