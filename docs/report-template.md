# The report template

The CEO's report to the owner, and the worker's report to the Tech Lead, use the same four blocks.

```
DONE        what exists now, in one line each, with the check that proves it
CHANGED     the files, grouped by what they are for
CHECKED     each check that ran and its result (tests, build, screenshot, measurement)
NOT CHECKED what could not run, why, and how the owner can check it

OPEN        questions that need a decision, each one sentence, with the default if there is no answer
NEXT        the next milestone or step, one line
```

Rules:
- A claim without a check is not "done". Say "not checked" instead.
- Every check names its evidence: `24/24 tests`, `build ok`, `console clean`, `16.4 ms`.
- Open questions are questions. Never decide for the owner and mention it afterwards.
- The whole report is one screen. Detail belongs in the files.
