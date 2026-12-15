import argparse
import asyncio
import sys
import time

from mailroom.dates import next_send, parse_date
from mailroom.errors import MailroomError
from mailroom.guard import check_recipient, recipients_from_hook
from mailroom.issue_rules import Issue
from mailroom.plan import build_plan, left_unfilled, read_plan, write_plan
from mailroom.sender import send_plan, send_plan_at_once
from mailroom.report import build_report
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
    p = sub.add_parser("send")
    p.add_argument("issue", nargs="?")
    p.add_argument("--run-date", type=parse_date)
    p.add_argument("--dry-run", action="store_true", help="write the plan, send nothing")
    p.add_argument("--out", default="outbox/plan.json")
    p.add_argument("--from-plan", help="send a plan file (checked again first)")
    p.add_argument("--at-once", type=int, default=1)
    p.add_argument("--latency", type=float, default=0.0)
    p = sub.add_parser("report")
    p.add_argument("--run-date", type=parse_date, required=True)
    sub.add_parser("guard", help="read a Claude Code hook's JSON on stdin; exit 2 to refuse a non-practice recipient")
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
    elif args.command == "guard":
        for address in recipients_from_hook(sys.stdin.read()):
            reason = check_recipient(address)
            if reason:
                print(reason, file=sys.stderr)
                sys.exit(2)
    elif args.command == "report":
        print(build_report(read_subscribers("data/subscribers.csv"), args.run_date))
    elif args.command == "send":
        send(args)
    elif args.command == "check":
        try:
            problems = Issue.from_file(args.issue).check()
        except FileNotFoundError:
            raise MailroomError(f"The file {args.issue} does not exist.") from None
        if problems:
            print(chr(10).join(problems))
            sys.exit(1)
        print("OK")
    elif args.command == "next-send":
        print(next_send(args.run_date).isoformat())


def send(args: argparse.Namespace) -> None:
    if args.from_plan:
        plan = read_plan(args.from_plan)
    else:
        if not args.issue or not args.run_date:
            raise MailroomError("send needs an issue file and --run-date (or --from-plan).")
        issue = Issue.from_file(args.issue)
        problems = issue.check()
        if problems:
            print(chr(10).join(problems))
            raise MailroomError("The issue breaks the rules, so nothing was planned.")
        plan = build_plan(issue, read_subscribers("data/subscribers.csv"), args.run_date)
        if left_unfilled(plan):
            raise MailroomError("Some placeholders were left unfilled.")
        if args.dry_run:
            write_plan(plan, args.out)
            print(f"wrote {len(plan.emails)} emails to {args.out}")
            return
    started = time.perf_counter()
    if args.at_once > 1:
        ids = asyncio.run(send_plan_at_once(plan, args.at_once, latency=args.latency))
    else:
        ids = send_plan(plan, latency=args.latency)
    print(f"sent {len(ids)} emails in {time.perf_counter() - started:.1f}s")
