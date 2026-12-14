import csv
from datetime import timedelta

from mailroom.dates import parse_date


def read_subscribers(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count_by_group(rows):
    counts = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    return counts


def new_since(rows, run_date, days):
    cutoff = run_date - timedelta(days=days)
    return [r for r in rows if parse_date(r["joined_on"]) >= cutoff]
