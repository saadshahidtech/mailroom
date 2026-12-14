import argparse
import sys

from mailroom.dates import next_send, parse_date
from mailroom.errors import MailroomError
from mailroom.issue_rules import Issue
from mailroom.signups import read_signups
from mailroom.subscribers import count_by_group, new_since, read_subscribers


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="mailroom")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("subscribers")
    p.add_argument("--since-days", type=int)
    p.add_argument("--run-date", type=parse_date)
    p = sub.add_parser("import")
    p.add_argument("file")
    p.add_argument("--run-date", type=parse_date)
    p.add_argument("--strict", action="store_true", help="stop at the first problem")
    p = sub.add_parser("check")
    p.add_argument("issue")
    p = sub.add_parser("next-send")
    p.add_argument("--run-date", type=parse_date, required=True)
    args = parser.parse_args(argv)
    try:
        run(args)
    except MailroomError as error:
        print(error)
        sys.exit(2)


def run(args: argparse.Namespace) -> None:
    if args.command == "subscribers":
        rows = read_subscribers("data/subscribers.csv")
        if args.since_days is not None:
            rows = new_since(rows, args.run_date, args.since_days)
            print(f"{len(rows)} subscribers joined in the last {args.since_days} days")
            return
        print(f"{len(rows)} subscribers")
        for group, n in count_by_group(rows).items():
            print(f"  {group}: {n}")
    elif args.command == "import":
        result = read_signups(args.file, args.run_date, strict=args.strict)
        for signup in result.accepted:
            print(f"accepted: {signup.first_name} {signup.last_name} <{signup.email}>")
        for problem in result.problems:
            print(f"rejected: {problem}")
        print(f"{len(result.accepted)} accepted, {len(result.problems)} problems")
        if result.problems:
            sys.exit(1)
    elif args.command == "check":
        with open(args.issue, encoding="utf-8") as f:
            problems = Issue(f.read()).check()
        if problems:
            print(chr(10).join(problems))
            sys.exit(1)
        print("OK")
    elif args.command == "next-send":
        print(next_send(args.run_date).isoformat())
