# Mailroom

A small Python tool for the Kettlebird Tea "Steep Club" newsletter: count subscribers, check an issue, import sign-ups, and send to a **practice** mail server. No real emails are ever sent.

## Try it
```
uv sync
uv run python -m mailroom --help
uv run python -m mailroom subscribers
uv run python -m mailroom check issues/issue-01.md
uv run python -m mailroom report --run-date 2026-11-20
uv run python -m mailroom import data/new-signups.csv --run-date 2026-11-20
```
(`uv run mailroom ...` is the same; on locked-down Windows machines use `python -m`.)

## Sending (practice only)
```
uv run python tools/practice_server.py 4000      # in a second terminal
export RESEND_API_KEY=anything
uv run python -m mailroom send issues/issue-01.md --run-date 2026-11-20 --dry-run
uv run python -m mailroom send --from-plan outbox/plan.json --at-once 5
```
Mailroom refuses any server that is not localhost and any recipient that is not @resend.dev or @example.com.

## Checks
```
uv run python -m pytest -q
uv run python -m pyright
```
Rules for contributors are in `AGENTS.md`; what a reviewer checks is in `REVIEW.md`.
