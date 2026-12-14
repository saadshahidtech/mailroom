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
