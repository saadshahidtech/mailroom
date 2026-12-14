from datetime import date

from mailroom.dates import next_send
from mailroom.subscribers import count_by_group, new_since, read_subscribers

ROWS = read_subscribers("data/subscribers.csv")


def test_reads_24_subscribers():
    assert len(ROWS) == 24


def test_each_group_has_8_subscribers():
    assert count_by_group(ROWS) == {"tea-curious": 8, "gift-buyers": 8, "daily-drinkers": 8}


def test_30_days_before_run_date_includes_the_boundary_day():
    assert len(new_since(ROWS, date(2026, 11, 20), 30)) == 7


def test_next_send_after_20_november_is_first_monday_of_december():
    assert next_send(date(2026, 11, 20)) == date(2026, 12, 7)


def test_next_send_on_a_send_day_is_the_following_month():
    assert next_send(date(2026, 12, 7)) == date(2027, 1, 4)


def test_next_send_at_year_end_rolls_into_january():
    assert next_send(date(2026, 12, 31)) == date(2027, 1, 4)


def test_a_subscriber_prints_with_a_real_date_and_has_a_full_name():
    first = ROWS[0]
    assert first.joined_on == date(2026, 9, 14)
    assert first.full_name == "Ayesha Khan"
    assert "joined_on=datetime.date(2026, 9, 14)" in repr(first)
