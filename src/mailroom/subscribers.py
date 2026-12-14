import csv
from dataclasses import dataclass
from datetime import date, timedelta

from mailroom.dates import parse_date


@dataclass(frozen=True)
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: date
    consent: str

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


def read_subscribers(path: str) -> list[Subscriber]:
    with open(path, newline="", encoding="utf-8") as f:
        return [
            Subscriber(
                first_name=row["first_name"],
                last_name=row["last_name"],
                email=row["email"],
                group=row["group"],
                joined_on=parse_date(row["joined_on"]),
                consent=row["consent"],
            )
            for row in csv.DictReader(f)
        ]


def count_by_group(subscribers: list[Subscriber]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for s in subscribers:
        counts[s.group] = counts.get(s.group, 0) + 1
    return counts


def new_since(subscribers: list[Subscriber], run_date: date, days: int) -> list[Subscriber]:
    cutoff = run_date - timedelta(days=days)
    return [s for s in subscribers if s.joined_on >= cutoff]
