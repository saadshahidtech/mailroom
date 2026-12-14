import re
from dataclasses import dataclass
from pathlib import Path

SUBJECT_MAX = 50
PREVIEW_MAX = 90
LINK = re.compile(r"\[[^\]]+\]\([^)]+\)")


@dataclass(frozen=True)
class Issue:
    text: str

    @classmethod
    def from_file(cls, path: str) -> "Issue":
        return cls(Path(path).read_text(encoding="utf-8"))

    @property
    def lines(self) -> list[str]:
        return self.text.splitlines()

    @property
    def subject(self) -> str:
        first = self.lines[0] if self.lines else ""
        return first.removeprefix("Subject:").strip() if first.startswith("Subject:") else ""

    @property
    def preview(self) -> str:
        second = self.lines[1] if len(self.lines) > 1 else ""
        return second.removeprefix("Preview:").strip() if second.startswith("Preview:") else ""

    @property
    def links(self) -> list[str]:
        return [m for line in self.lines for m in LINK.findall(line)]

    def personalize(self, first_name: str) -> str:
        return self.text.replace("{{first_name}}", first_name)

    def check(self) -> list[str]:
        return check_issue(self.text)


def check_subject(line: str) -> list[str]:
    subject = line.removeprefix("Subject:").strip()
    if not subject:
        return ["Subject is empty"]
    if len(subject) > SUBJECT_MAX:
        return [f"Subject is {len(subject)} characters, the limit is {SUBJECT_MAX}"]
    return []


def check_issue(text: str) -> list[str]:
    """Return every problem in an issue, each starting with its line number."""
    lines = text.splitlines()
    problems: list[str] = []

    def problem(number: int, message: str) -> None:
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
        if preview and preview == lines[0].removeprefix("Subject:").strip():
            problem(2, "Preview repeats the subject")
    else:
        problem(2, "the Subject line must be followed by a Preview line")

    if not any("{{first_name}}" in line for line in lines[2:]):
        problem(3, "no greeting with {{first_name}}")

    links = [n for n, line in enumerate(lines, start=1) for _ in LINK.findall(line)]
    if len(links) != 1:
        number = links[1] if len(links) > 1 else len(lines)
        problem(number, f"expected exactly one main link, found {len(links)}")

    for n, line in enumerate(lines, start=1):
        for link in LINK.findall(line):
            if "](https://" not in link:
                problem(n, "the link must start with https://")

    filled = [(n, line) for n, line in enumerate(lines, start=1) if line.strip()]
    last_two = filled[-2:]
    if len(last_two) < 2 or not last_two[0][1].startswith("You're getting this because"):
        number = last_two[0][0] if last_two else 1
        problem(number, "footer must start with a line beginning \"You're getting this because\"")
    elif "Unsubscribe: {{unsubscribe_url}}" not in last_two[1][1]:
        problem(last_two[1][0], "footer must end with a line containing Unsubscribe: {{unsubscribe_url}}")
    return problems
