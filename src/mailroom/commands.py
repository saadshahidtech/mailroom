import argparse
import sys

from mailroom.dates import next_send, parse_date
from mailroom.issue_rules import Issue
from mailroom.subscribers import count_by_group, new_since, read_subscribers


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="mailroom")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("subscribers")
    p.add_argument("--since-days", type=int)
    p.add_argument("--run-date", type=parse_date)
    p = sub.add_parser("check")
    p.add_argument("issue")
    p = sub.add_parser("next-send")
    p.add_argument("--run-date", type=parse_date, required=True)
    args = parser.parse_args(argv)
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
            problems = Issue(f.read()).check()
        if problems:
            print(chr(10).join(problems))
            sys.exit(1)
        print("OK")
    elif args.command == "next-send":
        print(next_send(args.run_date).isoformat())
