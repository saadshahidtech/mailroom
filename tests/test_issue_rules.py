from pathlib import Path

from mailroom.issue_rules import check_issue, check_subject

FOOTER = (
    "Steep well,\nThe team\n\n"
    "You're getting this because you joined the waitlist.\n"
    "Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}\n"
)


def make_issue(subject: str | None = "Hello", preview: str | None = "A short preview",
               greeting: str = "Hi {{first_name}},",
               link: str = "[Join](https://kettlebird.example/join)", footer: str = FOOTER) -> str:
    parts = []
    if subject is not None:
        parts.append(f"Subject: {subject}")
    if preview is not None:
        parts.append(f"Preview: {preview}")
    parts += ["", greeting, "", "Some body text.", "", link, "", footer]
    return "\n".join(parts)


# Rule 1: subject
def test_empty_subject_is_a_problem():
    assert check_subject("Subject: ") != []


def test_subject_of_49_characters_is_ok():
    assert check_subject("Subject: " + "a" * 49) == []


def test_subject_of_exactly_50_characters_is_ok():
    assert check_subject("Subject: " + "a" * 50) == []


def test_subject_of_51_characters_is_a_problem():
    assert check_subject("Subject: " + "a" * 51) != []


def test_normal_subject_is_ok():
    assert check_subject("Subject: The Steep Club opens Monday") == []


def test_issue_without_a_subject_line_is_a_problem():
    problems = check_issue(make_issue(subject=None))
    assert any("Subject" in p for p in problems)


# Rule 2: preview
def test_preview_of_90_characters_is_ok():
    assert check_issue(make_issue(preview="p" * 90)) == []


def test_preview_of_91_characters_is_a_problem():
    problems = check_issue(make_issue(preview="p" * 91))
    assert len(problems) == 1 and "Preview" in problems[0]


# Rule 3: greeting
def test_greeting_with_first_name_is_ok():
    assert check_issue(make_issue()) == []


def test_greeting_without_first_name_is_a_problem():
    problems = check_issue(make_issue(greeting="Hello there,"))
    assert len(problems) == 1 and "first_name" in problems[0]


# Rule 4: exactly one main link
def test_one_link_is_ok():
    assert check_issue(make_issue()) == []


def test_two_links_is_a_problem():
    two = "[One](https://a.example/x)\n\n[Two](https://b.example/y)"
    problems = check_issue(make_issue(link=two))
    assert len(problems) == 1 and "link" in problems[0]


def test_no_link_is_a_problem():
    problems = check_issue(make_issue(link="No link here"))
    assert len(problems) == 1 and "link" in problems[0]


def test_unsubscribe_placeholder_does_not_count_as_a_link():
    assert check_issue(make_issue()) == []


# Rule 5: footer
def test_missing_footer_is_a_problem():
    problems = check_issue(make_issue(footer="Steep well,\nThe team\n"))
    assert any("footer" in p for p in problems)


def test_footer_without_unsubscribe_is_a_problem():
    footer = "You're getting this because you joined.\nKettlebird Tea, somewhere\n"
    problems = check_issue(make_issue(footer=footer))
    assert any("Unsubscribe" in p for p in problems)


# Whole issue
def test_issue_with_two_problems_reports_both():
    problems = check_issue(make_issue(preview="p" * 91, footer="Steep well,\n"))
    assert len(problems) == 2


def test_problems_say_which_line_they_are_on():
    problems = check_issue(make_issue(preview="p" * 91))
    assert problems[0].startswith("line 2:")


def test_issue_01_follows_every_rule():
    assert check_issue(Path("issues/issue-01.md").read_text(encoding="utf-8")) == []


# Step 7: a character is what Python's len() counts
def test_subject_length_counts_python_characters_not_what_a_reader_sees():
    thumbs_up = "\U0001F44D\U0001F3FD"  # one emoji to a reader, two code points
    assert len(thumbs_up) == 2
    # 49 letters + 2 code points = 51 by len(), although a reader sees 50 characters
    assert check_subject("Subject: " + "a" * 49 + thumbs_up) != []
    assert check_subject("Subject: " + "a" * 48 + thumbs_up) == []


def test_issue_personalizes_the_greeting():
    from mailroom.issue_rules import Issue

    issue = Issue.from_file("issues/issue-01.md")
    assert "Hi Ayesha," in issue.personalize("Ayesha")
    assert "{{first_name}}" not in issue.personalize("Ayesha")
    assert len(issue.links) == 1
    assert issue.subject != "" and len(issue.subject) <= 50


def test_preview_that_repeats_the_subject_is_a_problem():
    problems = check_issue(make_issue(subject="Same words", preview="Same words"))
    assert len(problems) == 1 and "repeat" in problems[0]


def test_different_preview_is_fine():
    assert check_issue(make_issue(subject="One thing", preview="Another thing")) == []


def test_http_link_is_a_problem():
    problems = check_issue(make_issue(link="[Join](http://kettlebird.example/join)"))
    assert len(problems) == 1 and "https" in problems[0]
