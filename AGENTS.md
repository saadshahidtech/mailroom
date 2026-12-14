# Mailroom

Mailroom is a small Python tool for the Kettlebird Tea newsletter, "Kettlebird Tea's Steep Club".
It counts subscribers, checks an issue before it goes out, and sends it to a practice mail server.
No real emails are ever sent.

## How I learn
- I have completed lessons up to 14.9 of The AI Agent Factory (updated as I go).
- Use only what I have learned so far. If you need something newer, stop, name it, and let me decide.
- Anything new: ask me to predict the result before you run it.

## Rules
- Python 3.12 or newer, managed with uv (`uv run ...`).
- I give the expected answers; you write them as checks, show them failing, then write the code.
- Never read today's date inside the logic. The run date is passed in on the command line.
- When something breaks, show me the full error before changing anything. Fix the data, not the code, when the data is wrong.
- Subject and preview length count what Python's len() counts (code points), not what a reader sees. An emoji with a skin tone counts as 2. This is my decision, and a test proves it.
- Tests first: I decide the test cases and their expected answers. Never change an expected answer to make a test pass.
- One module per job in src/mailroom/. Only commands.py prints.
- On this Windows machine, an Application Control policy blocks the `mailroom` launcher exe, so run it as `uv run python -m mailroom ...` (same thing as `uv run mailroom ...`).
- Every function has type hints, and `uv run python -m pyright` must be clean.
- Pass Subscriber and Issue objects around, never raw rows or raw text. Column names in quotes appear only in the code that reads the CSV.
- Data from outside goes through the Pydantic model before any code uses it. The model checks the shape; our own rules check the meaning.
- Report every problem with its row, and exit 1. Exit 2 and one plain sentence (no traceback) for a user's mistake such as a missing file or wrong columns.
- The key and the address come from the environment (RESEND_API_KEY, RESEND_API_URL). Sending works only against localhost / 127.0.0.1, and only to @resend.dev or @example.com recipients.
- Handle each HTTP status on purpose. Never retry a 4xx. Retry only server errors and connection failures, and every send has an idempotency key.
- Send with a limit on how many requests are in flight at once (`--at-once`).
- Decision: Mailroom keeps httpx, not the vendor SDK. I read the SDK source: it has a 30 s timeout and never retries, so we would write the retry and the key anyway.
- The practice server is a local Python stand-in (tools/practice_server.py), because the npx one was not allowed to run in this session. Use 127.0.0.1: on Windows `localhost` tried IPv6 first and made each request ~2 s slower.
- Every change goes on a branch and arrives as a pull request. Nothing is pushed straight to main.
- A pull request shows its evidence: what, why, and the real output of pytest, pyright and the issue check.
