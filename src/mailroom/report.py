from datetime import date

from mailroom.dates import next_send
from mailroom.subscribers import Subscriber, count_by_group, new_since


def build_report(subscribers: list[Subscriber], run_date: date) -> str:
    lines = [f"{len(subscribers)} subscribers"]
    lines += [f"  {group}: {n}" for group, n in count_by_group(subscribers).items()]
    lines.append(f"{len(new_since(subscribers, run_date, 30))} joined in the last 30 days")
    lines.append(f"next send: {next_send(run_date).isoformat()}")
    return "\n".join(lines)
