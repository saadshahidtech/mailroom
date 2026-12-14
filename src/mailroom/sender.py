import asyncio
import hashlib
import os
import time
from typing import Any

import httpx

from mailroom.errors import MailroomError
from mailroom.guard import check_api_url, check_recipient
from mailroom.plan import Plan, PlannedEmail

FROM_ADDRESS = "Kettlebird Tea <onboarding@resend.dev>"
MAX_TRIES = 3
BACKOFF_SECONDS = 0.2
TIMEOUT_SECONDS = 10.0


def settings() -> tuple[str, str]:
    """The address and the key come from the environment, never from the code."""
    url = os.environ.get("RESEND_API_URL", "http://127.0.0.1:4000")
    key = os.environ.get("RESEND_API_KEY", "")
    reason = check_api_url(url)
    if reason:
        raise MailroomError(reason)
    if not key:
        raise MailroomError("RESEND_API_KEY is not set. Any made-up value works for the practice server.")
    return url, key


def idempotency_key(email: PlannedEmail, plan: Plan | None = None) -> str:
    """The same email in the same plan always gets the same key, so a retry cannot send twice."""
    run = plan.run_date.isoformat() if plan else "single"
    return hashlib.sha256(f"{run}|{email.to}|{email.subject}".encode()).hexdigest()[:32]


def request_for(email: PlannedEmail, key: str, plan: Plan | None = None) -> dict[str, Any]:
    return {
        "headers": {"Authorization": f"Bearer {key}", "Idempotency-Key": idempotency_key(email, plan)},
        "json": {"from": FROM_ADDRESS, "to": [email.to], "subject": email.subject, "text": email.text},
    }


def explain_failure(status: int, body: str) -> str:
    if status == 401:
        return "The server refused the API key (401). Check RESEND_API_KEY."
    if status == 404:
        return f"The server could not find that (404): {body}"
    if status == 409:
        return f"The server saw this idempotency key with a different email (409): {body}"
    if status == 422:
        return f"The server says the email is not valid (422): {body}"
    if 400 <= status < 500:
        return f"The server refused the request ({status}): {body}"
    return f"The server failed ({status}): {body}"


def should_retry(status: int) -> bool:
    """Only what can succeed later: a server error. Never a 4xx, it would fail the same way."""
    return status >= 500


def guard(email: PlannedEmail) -> None:
    reason = check_recipient(email.to)
    if reason:
        raise MailroomError(reason)


def unreachable(base_url: str) -> MailroomError:
    return MailroomError(f"Cannot reach the mail server at {base_url}. Is it running?")


def send_one(client: httpx.Client, base_url: str, key: str, email: PlannedEmail,
             plan: Plan | None = None, latency: float = 0.0) -> str:
    guard(email)
    for attempt in range(1, MAX_TRIES + 1):
        if latency:
            time.sleep(latency)
        try:
            response = client.post(f"{base_url}/emails", **request_for(email, key, plan))
        except httpx.TransportError:
            if attempt == MAX_TRIES:
                raise unreachable(base_url) from None
            time.sleep(BACKOFF_SECONDS * attempt)
            continue
        if response.status_code < 300:
            return response.json()["id"]
        if should_retry(response.status_code) and attempt < MAX_TRIES:
            time.sleep(BACKOFF_SECONDS * attempt)
            continue
        raise MailroomError(explain_failure(response.status_code, response.text))
    raise AssertionError("unreachable")


def send_plan(plan: Plan, transport: httpx.BaseTransport | None = None, latency: float = 0.0) -> list[str]:
    """One by one."""
    base_url, key = settings()
    with httpx.Client(transport=transport, timeout=TIMEOUT_SECONDS) as client:
        return [send_one(client, base_url, key, e, plan, latency) for e in plan.emails]


async def send_one_async(client: httpx.AsyncClient, limit: asyncio.Semaphore, base_url: str, key: str,
                         email: PlannedEmail, plan: Plan, latency: float) -> str:
    guard(email)
    async with limit:
        for attempt in range(1, MAX_TRIES + 1):
            if latency:
                await asyncio.sleep(latency)
            try:
                response = await client.post(f"{base_url}/emails", **request_for(email, key, plan))
            except httpx.TransportError:
                if attempt == MAX_TRIES:
                    raise unreachable(base_url) from None
                await asyncio.sleep(BACKOFF_SECONDS * attempt)
                continue
            if response.status_code < 300:
                return response.json()["id"]
            if should_retry(response.status_code) and attempt < MAX_TRIES:
                await asyncio.sleep(BACKOFF_SECONDS * attempt)
                continue
            raise MailroomError(explain_failure(response.status_code, response.text))
    raise AssertionError("unreachable")


async def send_plan_at_once(plan: Plan, at_once: int, transport: httpx.AsyncBaseTransport | None = None,
                            latency: float = 0.0) -> list[str]:
    """At the same time, but never more than `at_once` requests in flight. Results stay in plan order."""
    base_url, key = settings()
    limit = asyncio.Semaphore(at_once)
    async with httpx.AsyncClient(transport=transport, timeout=TIMEOUT_SECONDS) as client:
        tasks = [send_one_async(client, limit, base_url, key, e, plan, latency) for e in plan.emails]
        return list(await asyncio.gather(*tasks))
