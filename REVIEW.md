# What a reviewer checks

Each rule matches one in AGENTS.md. Cite the rule you used.

1. **Tests first.** New behavior has a test, and no expected answer was changed to make a test pass. (AGENTS: tests first)
2. **No today's date in logic.** The run date is always passed in. (AGENTS: never read today's date)
3. **Practice only.** Nothing can send to a non-practice address or a non-local server; the guard is not weakened. (AGENTS: practice server only)
4. **Each HTTP status is handled on purpose.** No 4xx is retried; every send carries an idempotency key. (AGENTS: handle each status)
5. **Outside data goes through the model.** No raw rows or raw text passed around. (AGENTS: pass objects, data through the model)
6. **One module per job; only commands.py prints.** (AGENTS: one module per job)
7. **Errors:** every problem reported with its row; user mistakes are one sentence and exit 2, no traceback. (AGENTS: report every problem)
8. **The PR shows evidence:** real pytest, pyright and issue-check output, and says what, why, and how it was tested. (AGENTS: evidence)
9. **Judgment no test can catch:** is the explanation honest, is the subject something a reader would want, was any decision that was mine made for me?
