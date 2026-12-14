import subprocess
import sys

from datetime import date

from mailroom import read_subscribers, count_by_group, new_since, next_send

rows = read_subscribers("data/subscribers.csv")
assert len(rows) == 24, f"expected 24 subscribers, got {len(rows)}"
groups = count_by_group(rows)
assert groups == {"tea-curious": 8, "gift-buyers": 8, "daily-drinkers": 8}, groups
assert len(new_since(rows, date(2026, 11, 20), 30)) == 7
assert next_send(date(2026, 11, 20)) == date(2026, 12, 7)
assert next_send(date(2026, 12, 7)) == date(2027, 1, 4)
assert next_send(date(2026, 12, 31)) == date(2027, 1, 4)
print("checks passed")
