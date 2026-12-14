import argparse
import csv
import re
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


SUBJECT_MAX = 50
PREVIEW_MAX = 90
LINK = re.compile(r"\[[^\]]+\]\([^)]+\)")


def check_subject(line):
    subject = line.removeprefix("Subject:").strip()
    if not subject:
        return ["Subject is empty"]
    if len(subject) > SUBJECT_MAX:
        return [f"Subject is {len(subject)} characters, the limit is {SUBJECT_MAX}"]
    return []


def check_issue(text):
    """Return every problem in an issue, each starting with its line number."""
    lines = text.splitlines()
    problems = []

    def problem(number, message):
        problems.append(f"line {number}: {message}")

    if lines and lines[0].startswith("Subject:"):
        for message in check_subject(lines[0]):
            problem(1, message)
    else:
        problem(1, "the issue must start with a Subject line")

    if len(lines) > 1 and lines[1].startswith("Preview:"):
        preview = lines[1].removeprefix("Preview:").strip()
        if len(preview) > PREVIEW_MAX:
            problem(2, f"Preview is {len(preview)} characters, the limit is {PREVIEW_MAX}")
    else:
        problem(2, "the Subject line must be followed by a Preview line")

    if not any("{{first_name}}" in line for line in lines[2:]):
        problem(3, "no greeting with {{first_name}}")

    links = [n for n, line in enumerate(lines, start=1) for _ in LINK.findall(line)]
    if len(links) != 1:
        problem(links[1] if len(links) > 1 else len(lines), f"expected exactly one main link, found {len(links)}")

    filled = [(n, line) for n, line in enumerate(lines, start=1) if line.strip()]
    last_two = filled[-2:]
    if len(last_two) < 2 or not last_two[0][1].startswith("You're getting this because"):
        problem(last_two[0][0] if last_two else 1, "footer must start with a line beginning \"You're getting this because\"")
    elif "Unsubscribe: {{unsubscribe_url}}" not in last_two[1][1]:
        problem(last_two[1][0], "footer must end with a line containing Unsubscribe: {{unsubscribe_url}}")
    return problems


def main(argv):
    parser = argparse.ArgumentParser(prog="mailroom")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("subscribers")
    p.add_argument("--since-days", type=int)
    p.add_argument("--run-date", type=parse_date)
    p = sub.add_parser("check")
    p.add_argument("issue")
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
    elif args.command == "check":
        with open(args.issue, encoding="utf-8") as f:
            problems = check_issue(f.read())
        if problems:
            print(chr(10).join(problems))
            sys.exit(1)
        print("OK")
    elif args.command == "next-send":
        print(next_send(args.run_date).isoformat())


if __name__ == "__main__":
    main(sys.argv)
