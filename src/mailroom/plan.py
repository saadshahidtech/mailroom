import os
from datetime import date
from pathlib import Path

from pydantic import BaseModel, ValidationError

from mailroom.dates import next_send
from mailroom.errors import MailroomError
from mailroom.issue_rules import Issue
from mailroom.subscribers import Subscriber

DEFAULT_ADDRESS = "1 Teapot Lane, Madeupville"


class PlannedEmail(BaseModel):
    to: str
    subject: str
    text: str


class Plan(BaseModel):
    run_date: date
    send_on: date
    emails: list[PlannedEmail]


def build_plan(issue: Issue, subscribers: list[Subscriber], run_date: date) -> Plan:
    address = os.environ.get("MAILROOM_COMPANY_ADDRESS", DEFAULT_ADDRESS)
    emails = []
    for s in subscribers:
        text = issue.personalize(s.first_name)
        text = text.replace("{{company_address}}", address)
        text = text.replace("{{unsubscribe_url}}", f"https://kettlebird.example/unsubscribe?e={s.email}")
        emails.append(PlannedEmail(to=s.email, subject=issue.subject, text=text))
    return Plan(run_date=run_date, send_on=next_send(run_date), emails=emails)


def left_unfilled(plan: Plan) -> list[str]:
    return [e.to for e in plan.emails if "{{" in e.text]


def write_plan(plan: Plan, path: str) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(plan.model_dump_json(indent=2), encoding="utf-8")


def read_plan(path: str) -> Plan:
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        raise MailroomError(f"The plan {path} does not exist.") from None
    try:
        return Plan.model_validate_json(raw)
    except ValidationError as error:
        raise MailroomError(f"The plan {path} is not valid: {error.error_count()} problem(s). Check it again.") from None
