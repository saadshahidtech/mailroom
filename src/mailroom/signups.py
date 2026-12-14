import csv
import re
from dataclasses import dataclass, field
from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError, field_validator

from mailroom.errors import MailroomError

ALLOWED_DOMAIN = "example.com"
COLUMNS = ["first_name", "last_name", "email", "group", "joined_on", "consent"]
EMAIL_SHAPE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Signup(BaseModel):
    """The shape of one sign-up row. Meaning (domain, run date) is checked separately."""

    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: str
    last_name: str
    email: str
    group: Literal["tea-curious", "gift-buyers", "daily-drinkers"]
    joined_on: date
    consent: str

    @field_validator("email")
    @classmethod
    def email_must_look_like_one(cls, value: str) -> str:
        if not EMAIL_SHAPE.match(value):
            raise ValueError("does not look like an email address")
        return value

    @field_validator("consent")
    @classmethod
    def consent_must_not_be_empty(cls, value: str) -> str:
        if not value:
            raise ValueError("consent must not be empty")
        return value


@dataclass(frozen=True)
class Problem:
    row: int
    field: str
    reason: str

    def __str__(self) -> str:
        return f"row {self.row}: {self.field}: {self.reason}"


@dataclass
class ImportResult:
    accepted: list[Signup] = field(default_factory=list)
    problems: list[Problem] = field(default_factory=list)


def check_own_rules(signup: Signup, row: int, run_date: date | None) -> list[Problem]:
    """Rules the model cannot hold: they depend on our business and on the run date."""
    problems: list[Problem] = []
    if not signup.email.endswith("@" + ALLOWED_DOMAIN):
        problems.append(Problem(row, "email", f"must be an @{ALLOWED_DOMAIN} address"))
    if run_date is not None and signup.joined_on > run_date:
        problems.append(Problem(row, "joined_on", f"{signup.joined_on} is after the run date {run_date}"))
    return problems


def read_signups(path: str, run_date: date | None, own_rules: bool = True, strict: bool = False) -> ImportResult:
    try:
        f = open(path, newline="", encoding="utf-8")
    except FileNotFoundError:
        raise MailroomError(f"The file {path} does not exist.") from None
    result = ImportResult()
    with f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise MailroomError(f"{path} is missing columns: {', '.join(missing)}.")
        for row_number, row in enumerate(reader, start=2):
            try:
                signup = Signup.model_validate(row)
            except ValidationError as error:
                for e in error.errors():
                    reason = str(e["msg"]).removeprefix("Value error, ")
                    result.problems.append(Problem(row_number, str(e["loc"][0]), reason))
            else:
                found = check_own_rules(signup, row_number, run_date) if own_rules else []
                if found:
                    result.problems.extend(found)
                else:
                    result.accepted.append(signup)
            if strict and result.problems:
                break
    return result
