from datetime import date

from mailroom.report import build_report
from mailroom.subscribers import read_subscribers


def test_report_lists_total_groups_new_and_next_send():
    text = build_report(read_subscribers("data/subscribers.csv"), date(2026, 11, 20))
    assert "24 subscribers" in text
    assert "tea-curious: 8" in text
    assert "7 joined in the last 30 days" in text
    assert "next send: 2026-12-07" in text
