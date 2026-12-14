import re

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
