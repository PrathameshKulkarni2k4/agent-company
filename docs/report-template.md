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

The two reports differ in reach, not in shape. The worker reports to the Tech Lead at file level. The
CEO reports to the owner at milestone level: the same four blocks, with `DONE` cut down to what the
owner can see.

## A good report

This is the M1 delivery from the gameplay-engineer, and the CEO's version of it. The figures are
examples; the shape is the standard.

```
DONE
  The printer task — collect the page from the tray, carry it to the desk, stamp it — src/game/tasks/printer.js. Check: 6/6 tests in tests/printer.test.js.
  The interact system — one prompt on the nearest interactable within 2.0 m, none through a wall — src/game/interact.js. Check: 8/8 tests.
  The email panel — opens on E at a terminal, closes on Escape, text read from the string table — src/ui/emailPanel.js. Check: screenshot on floor 1, no text outside the string table.
  The caught screen — fades to black in 0.8 s and returns to the title — src/ui/caught.js. Check: screenshot, console clean.
CHANGED
  Gameplay: src/game/interact.js (new), src/game/tasks/printer.js (new), src/game/index.js (wiring, update order)
  UI: src/ui/emailPanel.js (new), src/ui/caught.js (new)
  Tests: tests/interact.test.js (new), tests/printer.test.js (new)
  Config: src/config.js — INTERACT_RANGE 2.0, CAUGHT_FADE_MS 800
CHECKED
  npm test — 24/24 passing
  npm run build — ok, 1.31 MB gzipped, under the 1.5 MB budget
  Browser, Chrome, 1280x720 — title, floor 1 and the caught screen, console clean
NOT CHECKED
  Floors 2 to 5 do not exist yet, so the task has not been walked on another floor. The owner can check by walking floor 1 to the printer.

OPEN
  The clock keeps running while the email panel is open; the book does not say either way. Default: keep it running.
NEXT
  M2 (the night): floors 2 to 5, the lift, keycards, the Manager's patrol.
```

The CEO's version of the same delivery, for the owner:

```
DONE
  M1 — the printer task, the interact system, the email panel and the caught screen exist and run in a browser tab. Check: 24/24 tests, build ok, console clean.
CHANGED
  projects/overtime/org.md — M1 marked shipped, M2 planned
CHECKED
  npm test — 24/24 passing
  npm run build — ok, 1.31 MB gzipped
  Browser — floor 1 played to the caught screen, console clean
NOT CHECKED
  Floors 2 to 5, the lift and the Manager's patrol are M2 and do not exist yet.

OPEN
  Does the clock keep running while an email panel is open? Default: it keeps running.
NEXT
  M2 (the night), starting with the floors 2 to 5 layout files.
```

## A bad report

```
DONE
  Worked on the printer task and the interaction system. Everything is working nicely and feels much better.
  Improved the UI significantly. Code is cleaner and more maintainable now.
CHANGED
  Lots of files in src/.
CHECKED
  Should be fine, tested locally.
NOT CHECKED
  -
OPEN
  -
NEXT
  Next milestone.
```

What is wrong with it, line by line:

| Line | Fault | Fix |
|---|---|---|
| "working nicely", "feels much better" | Adjective instead of a check. Nothing could fail here. | Name the test and its count: `24/24 tests`. |
| "the UI" | No file, so the reviewer cannot open it. | Name the file, and the one behaviour it now has. |
| "Lots of files in src/" | The reviewer cannot see the diff from this. | One line per group, with each file and why it changed. |
| "Should be fine, tested locally" | A claim, not a check. No output, no count. | Paste the command and its result, or say `not checked`. |
| "NOT CHECKED: -" | Nothing was unchecked, or nobody looked. Say which. | Name what could not run, and how the owner can check it. |
| "OPEN: -" | An open question was decided silently, or the worker hid one. | Ask it, one sentence, with the default. |
| "Next milestone." | The next step is not named. | One line naming the milestone and its first step. |

The test for a `DONE` line: what would fail if this line were false? If the line cannot answer that,
it is not done.

Two more rules that come from the bad example:
- Delete every adverb and every adjective from `DONE`. If a sentence survives the deletion and says
  less, it was never a result.
- A blank block is not an empty block. Write "none" and say why, or the reviewer will assume nobody
  looked.
