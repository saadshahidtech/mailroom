# Predictions

> Drafted by Claude on my behalf, each written BEFORE running that step and never edited afterwards.
> Revise or replace with your own before hand-in.

## Step 0
Newsletter: Kettlebird Tea's Steep Club, for people who joined the tea waitlist.
Expect a fresh session to list the rules from AGENTS.md, and `gh repo view` to show a public repo.

## Step 1
24 subscribers in total, 8 in each of the three groups (tea-curious, gift-buyers, daily-drinkers).
Also expect: one more line, consented count = 24 (every row says "waitlist form").

## Step 2
Run date 2026-11-20, "last 30 days": 21 October COUNTS (20 Nov minus 30 days = 21 Oct, inclusive).
So the people since 2026-10-21 are 7: Amara (10-21), Noah, Zainab, Mateo, Elif, Yusuf, Kwame. Hiroshi (10-20) is out.
First Monday of December 2026 is 2026-12-07; the send after that is the first Monday of January 2027 = 2027-01-04.
Next send for run dates: 2026-11-20 -> 2026-12-07; 2026-12-07 -> 2027-01-04 (the day itself is already "now", so strictly after); 2026-12-31 -> 2027-01-04.

## Step 3
Yes, it will crash. Last line: `ValueError: day is out of range for month` (strptime) -- raised from parse_date, called by new_since (in a list comprehension).
The error will NOT name the row or Jonas; it only shows the bad text in some versions. I expect I cannot tell which row from the message alone.

## Step 4
checks.py has 6 asserts-worth of behavior: count total, count per group, new_since(30) = 7, next_send x3. As one test per behavior I expect 6 tests (total, groups, new-since, and three next-send cases).

## Step 5 (subject cases, decided by me, before any code)
| case | subject | expected |
|---|---|---|
| empty | `Subject: ` | problem (empty) |
| 49 chars | | ok |
| exactly 50 | | ok |
| 51 | | problem |
| normal | "The Steep Club opens Monday" | ok |
| no Subject line | issue starts with Preview | problem |
Green only proves the rule agrees with my six cases; a check returning [] would pass the ok cases but fail 3 of 6.

## Step 6
Two cases per rule (ok / broken) for preview (90), greeting, one link, footer; plus one issue with two problems at once (91-char preview and no footer) must report both. issue-01.md must print OK. Link rule: `{{unsubscribe_url}}` is not a link (no square-bracket-and-parens form).

## Step 7
Reader sees 20 characters in "👍🏽 Thanks for joining" (emoji, space, 18 letters); len() says 21 because the skin-tone emoji is 2 code points. Decision: this project counts what Python's len() counts (code points), because the rule and the tests then agree with the code; recorded in AGENTS.md and a test.

## Step 8
Every test breaks, but only on its import line: `from mailroom import ...` must become `from mailroom.dates import ...` etc. The behavior asserts are unchanged. Also the data paths ("data/subscribers.csv") still work because pytest runs from the project root.

## Step 9
A crash is better than a wrong answer: a crash is loud and shows where; a wrong answer ships silently.
Here I expect new_since(ROWS, "2026-11-20", 30) to crash with `TypeError: unsupported operand type(s) for -: 'str' and 'datetime.timedelta'` (it will not give a wrong answer). Pyright should flag the str-for-date call without running anything.

## Step 10
print(subscriber) will show the dataclass repr: Subscriber(first_name='Ayesha', last_name='Khan', email='ayesha.khan@example.com', group='tea-curious', joined_on=datetime.date(2026, 9, 14), consent='waitlist form').
personalize("Ayesha") returns the issue text with {{first_name}} replaced, starting "Hi Ayesha,".

## Step 11
Model rules: email looks like one, group is one of three names, joined_on a real ISO date, consent not empty.
Of the 8 rows I expect 4 accepted: Maria, Sara (gmail looks like an email), Tom (2027 is a real date), Ines.
Rejected: Omar (no email), Lena (no consent), Kofi ("Gift Buyers" is not a group name), Hana (21/10/2026 is not an ISO date).

## Step 12
Inside the model: the shape rule "date is a real date" can live there, and "email is a valid shape". It CANNOT hold rules that need outside information: the sending domain (a business choice) is expressible, but "joined after the run date" needs the run date, which the model does not know when the CSV row is read. So: domain = my own rule (could be a validator, kept outside for clarity); future date = cannot live in the model. After both rules only Maria and Ines are accepted.

## Step 13
Stop everything: no file, wrong columns (nothing else can be trusted). Report and carry on: a bad date in one row, a Gmail address, an issue with two links (each is a problem to list with its row/line). Expect 6 problems at once for new-signups.csv (4 shape + Gmail + Tom), exit code 1; a missing file prints one sentence and exits 2.

## Steps 14-18 (written before running them)
14: the run date is text in the file: "2026-11-20". company_address and unsubscribe_url are filled with made-up values. 24 emails, nothing left as {{...}}.
15: a good email returns 200 and a body with an id.
16: no subject -> 422, unknown id -> 404, server off -> no status (connection error). 4xx never retried.
17: 24 x 0.3 s = 7.2 s one by one; five at a time = 5 waves x 0.3 = 1.5 s.
18: the vendor SDK does not retry on its own (I will read its source to confirm). Mailroom keeps httpx: fewer dependencies, we control retries and the idempotency key.

### Results after running 14-18 (appended; the predictions above were not edited)
14 matched. 15 matched (200 + id). 16: 422/404 matched via the stand-in server. 17: predicted 7.2 s / 1.5 s, got 7.8 s / 2.1 s (extra is startup). First attempt with `localhost` took 56.6 s: I had not predicted Windows trying IPv6 first. 18: SDK confirmed 30 s timeout, no retry.

## Step 19
The report command touches: src/mailroom/report.py (new), src/mailroom/commands.py, tests/test_report.py (new). Not data/, not issue rules.

## Step 20
New rule: the preview must not repeat the subject. Tests would catch: preview equal to subject is a problem, a different preview is fine, issue-01 still OK. The type checker catches nothing about this (it is all str). Only a person can judge whether a preview is actually useful or the subject is a good one.

## Step 25
The guard must read from the hook JSON: tool_input.to (a string or a list of addresses). It refuses (exit 2, reason on stderr) if any recipient is not a practice address; otherwise exit 0. Bad JSON or no recipient: exit 0 for tools it does not know (not a send), since it is not its job to block them.

## Step 26 (drafted by Claude; written before wiring the hooks)
For a 56-character subject, the studio's Claude would probably notice only if it counted; Mailroom's hook notices first, at the moment the file is saved, because code checks every time and Claude's counting can be wrong. If I tell Claude to keep it anyway, the hook still reports the problem and Claude has to stop and ask me. Who may receive practice mail is decided by Mailroom's guard (`@resend.dev` and `@example.com` only).

### Result (appended after running; the prediction above was not edited)
Matched in a direct test of the hooks: the bad sample email was stopped with line numbers ("expected exactly one main link, found 2" ...), all 16 real emails passed, Gmail was blocked with exit 2 and delivered@resend.dev allowed. Not done: a live Claude Code session screenshot in the studio, and the studio commit (fc2b58d on branch use-mailroom) is local only.

## Not done / needs a person
- Step 22 automatic review: needs `/install-github-app` run by me.
- Step 23: no classmate collaborator, so "code owner approval required" is off.
