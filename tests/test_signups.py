from datetime import date
from pathlib import Path

import pytest

from mailroom.errors import MailroomError
from mailroom.signups import read_signups

RUN_DATE = date(2026, 11, 20)


def names(result):
    return [r.first_name for r in result.accepted]


def test_model_alone_accepts_four_of_eight_rows():
    result = read_signups("data/new-signups.csv", run_date=None, own_rules=False)
    assert names(result) == ["Maria", "Sara", "Tom", "Ines"]


def test_rejected_rows_say_row_field_and_reason():
    result = read_signups("data/new-signups.csv", run_date=None, own_rules=False)
    found = {(p.row, p.field) for p in result.problems}
    assert found == {(3, "email"), (4, "consent"), (5, "group"), (6, "joined_on")}
    assert all(p.reason for p in result.problems)


def test_own_rules_keep_only_maria_and_ines():
    result = read_signups("data/new-signups.csv", run_date=RUN_DATE)
    assert names(result) == ["Maria", "Ines"]


def test_gmail_address_is_rejected_by_our_domain_rule():
    result = read_signups("data/new-signups.csv", run_date=RUN_DATE)
    assert any(p.row == 7 and p.field == "email" for p in result.problems)


def test_sign_up_after_the_run_date_is_rejected():
    result = read_signups("data/new-signups.csv", run_date=RUN_DATE)
    assert any(p.row == 8 and p.field == "joined_on" for p in result.problems)


def test_all_six_problems_are_reported_at_once():
    assert len(read_signups("data/new-signups.csv", run_date=RUN_DATE).problems) == 6


def test_missing_file_is_a_mailroom_error():
    with pytest.raises(MailroomError, match="does not exist"):
        read_signups("data/nope.csv", run_date=RUN_DATE)


def test_wrong_columns_stop_everything(tmp_path: Path):
    bad = tmp_path / "bad.csv"
    bad.write_text("name,mail\nA,a@example.com\n", encoding="utf-8")
    with pytest.raises(MailroomError, match="missing columns"):
        read_signups(str(bad), run_date=RUN_DATE)
