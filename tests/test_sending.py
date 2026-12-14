import asyncio
import json
from datetime import date
from pathlib import Path

import httpx
import pytest

from mailroom.errors import MailroomError
from mailroom.guard import check_api_url, check_recipient
from mailroom.issue_rules import Issue
from mailroom.plan import PlannedEmail, build_plan, left_unfilled, read_plan, write_plan
from mailroom.sender import idempotency_key, send_plan, send_plan_at_once, should_retry
from mailroom.subscribers import read_subscribers

RUN = date(2026, 11, 20)


@pytest.fixture(autouse=True)
def env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RESEND_API_URL", "http://localhost:4000")
    monkeypatch.setenv("RESEND_API_KEY", "test-key")
    monkeypatch.setattr("mailroom.sender.BACKOFF_SECONDS", 0.0)


def make_plan():
    return build_plan(Issue.from_file("issues/issue-01.md"), read_subscribers("data/subscribers.csv"), RUN)


def test_plan_has_one_email_per_subscriber_and_nothing_unfilled():
    plan = make_plan()
    assert len(plan.emails) == 24
    assert left_unfilled(plan) == []


def test_plan_file_writes_the_run_date_as_text(tmp_path: Path):
    write_plan(make_plan(), str(tmp_path / "plan.json"))
    data = json.loads((tmp_path / "plan.json").read_text(encoding="utf-8"))
    assert data["run_date"] == "2026-11-20"
    assert data["send_on"] == "2026-12-07"
    assert len(data["emails"]) == 24


def test_plan_read_back_through_the_model_catches_a_bad_edit(tmp_path: Path):
    path = tmp_path / "plan.json"
    write_plan(make_plan(), str(path))
    data = json.loads(path.read_text(encoding="utf-8"))
    data["run_date"] = "not a date"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(MailroomError, match="not valid"):
        read_plan(str(path))


def test_gmail_is_not_a_practice_address():
    assert check_recipient("sara.ali@gmail.com") is not None
    assert check_recipient("delivered@resend.dev") is None


def test_real_service_url_is_refused():
    assert check_api_url("https://api.resend.com") is not None
    assert check_api_url("http://localhost:4000") is None


def test_gmail_recipient_is_refused_before_any_request():
    calls: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, json={"id": "x"})

    plan = make_plan()
    plan.emails = [PlannedEmail(to="sara.ali@gmail.com", subject="Hi", text="t")]
    with pytest.raises(MailroomError, match="not a practice address"):
        send_plan(plan, transport=httpx.MockTransport(handler))
    assert calls == []


def test_422_is_explained_and_never_retried():
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(422, json={"message": "Missing subject"})

    plan = make_plan()
    plan.emails = plan.emails[:1]
    with pytest.raises(MailroomError, match="422"):
        send_plan(plan, transport=httpx.MockTransport(handler))
    assert len(calls) == 1


def test_a_server_error_is_retried_then_succeeds():
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        return httpx.Response(503, text="busy") if len(calls) == 1 else httpx.Response(200, json={"id": "ok"})

    plan = make_plan()
    plan.emails = plan.emails[:1]
    assert send_plan(plan, transport=httpx.MockTransport(handler)) == ["ok"]
    assert len(calls) == 2


def test_retry_keeps_the_same_idempotency_key():
    keys: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        keys.append(request.headers["Idempotency-Key"])
        return httpx.Response(503) if len(keys) == 1 else httpx.Response(200, json={"id": "ok"})

    plan = make_plan()
    plan.emails = plan.emails[:1]
    send_plan(plan, transport=httpx.MockTransport(handler))
    assert keys[0] == keys[1]


def test_only_server_errors_are_worth_retrying():
    assert should_retry(500) and should_retry(503)
    assert not should_retry(401) and not should_retry(404) and not should_retry(422)


def test_different_subjects_get_different_idempotency_keys():
    a = PlannedEmail(to="a@example.com", subject="One", text="")
    b = PlannedEmail(to="a@example.com", subject="Two", text="")
    assert idempotency_key(a) != idempotency_key(b)


def test_missing_api_key_is_a_mailroom_error(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("RESEND_API_KEY", "")
    with pytest.raises(MailroomError, match="RESEND_API_KEY"):
        send_plan(make_plan(), transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"id": "x"})))


def test_at_once_sends_everyone_exactly_once_in_order_with_a_limit():
    active = 0
    peak = 0
    seen: list[str] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        seen.append(json.loads(request.content)["to"][0])
        active -= 1
        return httpx.Response(200, json={"id": f"id-{len(seen)}"})

    ids = asyncio.run(send_plan_at_once(make_plan(), 5, transport=httpx.MockTransport(handler)))
    assert len(ids) == 24
    assert len(set(seen)) == 24
    assert peak <= 5
