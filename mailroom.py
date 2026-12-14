import argparse
import csv
import sys
from datetime import date, datetime, timedelta


def read_subscribers(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def count_by_group(rows):
    counts = {}
    for row in rows:
        counts[row["group"]] = counts.get(row["group"], 0) + 1
    return counts


def parse_date(text):
    return datetime.strptime(text, "%Y-%m-%d").date()


def new_since(rows, run_date, days):
    cutoff = run_date - timedelta(days=days)
    return [r for r in rows if parse_date(r["joined_on"]) >= cutoff]


def first_monday(year, month):
    first = date(year, month, 1)
    return first + timedelta(days=(7 - first.weekday()) % 7)


def next_send(run_date):
    """First Monday of a month that is strictly after the run date."""
    year, month = run_date.year, run_date.month
    while True:
        candidate = first_monday(year, month)
        if candidate > run_date:
            return candidate
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)


def main(argv):
    parser = argparse.ArgumentParser(prog="mailroom")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("subscribers")
    p.add_argument("--since-days", type=int)
    p.add_argument("--run-date", type=parse_date)
    p = sub.add_parser("next-send")
    p.add_argument("--run-date", type=parse_date, required=True)
    args = parser.parse_args(argv[1:])
    if args.command == "subscribers":
        rows = read_subscribers("data/subscribers.csv")
        if args.since_days is not None:
            rows = new_since(rows, args.run_date, args.since_days)
            print(f"{len(rows)} subscribers joined in the last {args.since_days} days")
            return
        print(f"{len(rows)} subscribers")
        for group, n in count_by_group(rows).items():
            print(f"  {group}: {n}")
    elif args.command == "next-send":
        print(next_send(args.run_date).isoformat())


if __name__ == "__main__":
    main(sys.argv)
