import subprocess
import sys

from mailroom import read_subscribers, count_by_group

rows = read_subscribers("data/subscribers.csv")
assert len(rows) == 24, f"expected 24 subscribers, got {len(rows)}"
groups = count_by_group(rows)
assert groups == {"tea-curious": 8, "gift-buyers": 8, "daily-drinkers": 8}, groups
print("checks passed")
