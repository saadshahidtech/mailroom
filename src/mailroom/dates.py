from datetime import date, datetime, timedelta


def parse_date(text: str) -> date:
    return datetime.strptime(text, "%Y-%m-%d").date()


def first_monday(year: int, month: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(7 - first.weekday()) % 7)


def next_send(run_date: date) -> date:
    """First Monday of a month that is strictly after the run date."""
    year, month = run_date.year, run_date.month
    while True:
        candidate = first_monday(year, month)
        if candidate > run_date:
            return candidate
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
