# The project kickoff protocol

Six steps, from a charter to a report. Steps 1 and 2 are management; steps 3 to 6 are the work.
Follow them in order. A step does not start until the step before it has met its exit condition.

## The six steps at a glance

| # | Step | Who | Input | File produced | Exit condition |
|---|---|---|---|---|---|
| 1 | Charter | Owner | the goal and the deadline | `projects/<name>/charter.md` | Goal, non-goals, deadline, constraints and an ordered cut list are all filled |
| 2 | Org | CEO | the charter | `projects/<name>/org.md` | Every active role has one deliverable and one check; the bench is named with a reason |
| 3 | Plan | Producer | the org chart | the numbered step list, in `org.md` or the milestone plan | Every step has one owner, one input, one output and a check that could fail; the critical path is one line |
| 4 | Brief | whoever delegates (usually Producer or Tech Lead) | the step and the design slice | the brief, pasted into the worker's session | The brief names the role file, the files to read first, the numbers, the constraints and the shape of the return |
| 5 | Delivery and review | Worker, then Tech Lead | the brief | the changed files and the review | The diff is read; tests and build pass in the target repo; both outputs are pasted |
| 6 | Report | CEO | the review | the report to the owner | Every "done" names its check; every open item is a question with a default |

## 1. Charter (owner)

The owner writes `projects/<name>/charter.md`. It answers: what is the goal, what is explicitly not in
scope, when is it due, what are the constraints (stack, budget, hosting), and what gets cut first if the
schedule slips. A charter without a cut list is not finished.

Exit: a manager can read the charter and say what the project is and what it is not, in one sentence each.

## 2. Org (CEO)

The CEO reads the charter and writes `projects/<name>/org.md`: the active roles, one deliverable per
role, the order they run in, and which roles cannot run in parallel because they touch the same files.

Rule: the smallest org that finishes the milestone. A role is active only if it has a deliverable that
someone else depends on.

Exit: every active role has one deliverable and one check that could fail. Every role not hired is on
the bench with a reason.

## 3. Plan (Producer)

The first milestone becomes numbered steps. Each step has one owner, an input, an output and a check
that could fail. The critical path is written on one line.

Exit: no step is waiting on an input that no earlier step produces.

## 4. Brief (whoever delegates)

Every worker gets: its role file, the slice of the design that covers the work, the files it needs,
the constraints (no new dependency, numbers in the config), and the exact shape of what to return.
A worker has no memory of the conversation; the brief is the whole world.

Template: [brief-template.md](brief-template.md).

Exit: the brief has been read back against the template's four blocks, and the DO NOT line names the
files another worker owns this round.

## 5. Delivery and review (Tech Lead)

The worker returns its files and a report. The Tech Lead reads the diff, runs the tests and the build,
and merges. A delivery is not merged on a summary: the summary is the worker's claim.

Exit: the diff is read line by line, the test and build output is pasted into the review, and every
file outside the brief has been reverted or explained.

## 6. Report (CEO)

The CEO reports to the owner in one short message: what shipped, what is blocked, what needs a
decision. Every "done" names its check. Every open question is a question, not a silent assumption.

Template: [report-template.md](report-template.md).

Exit: the report fits one screen and the owner can act on it without opening a file.

## When a delivery comes back partial or wrong

A bad delivery is usually a bad brief. Before you re-brief, find the line of the brief that was
missing: a file not named, a number not given, a boundary not drawn.

| What came back | First response | If the second attempt also fails |
|---|---|---|
| **Partial** — some of the brief is done | Re-brief for the missing part only. Name the files still to change and the check that has to pass. Keep the rest of the delivery. | Split the remaining work by file: one worker per file, one brief each. |
| **Wrong** — the code does the wrong thing | Re-brief with the failing check quoted in full, and the file and the rule it breaks. Do not describe the fix; state the rule. | Do it yourself, or split it if the step is more than one file. |
| **Wrong shape** — no test output, no file list, a summary instead of a diff | Return it unread. The return shape is part of the brief, so say which line of the brief it missed. | Do the review yourself from the diff, and fix the brief for next time. |
| **Out of scope** — it changed files outside the brief | Revert the out-of-scope files, keep the rest, and re-brief the boundary. | Split: give the out-of-scope files to the worker who owns them. |
| **Blocked** — it needs a decision it cannot make | Stop. Take the question to the owner with a default, and record it in OPEN. | — |
| **Silent** — nothing back, or a report with no files | Re-brief the same step to a second worker, or do it yourself. | Do it yourself and record the step as done by management. |

Rules for the response:

- Re-brief once with the failing check quoted. A second identical failure means the brief was wrong,
  not the worker.
- **Split** when the step is more than one worker's worth of files, when the module has crossed 200
  lines, or when the worker touched two systems in one delivery. A split means two briefs with
  disjoint file lists, not one brief with two problems.
- **Do it yourself** when the fix is smaller than the brief that would describe it: one file, one
  number, one line. Record in the plan that management did it.
- Every response is written down on the step: what came back, what you did, what changed in the brief.
  A step that failed twice and succeeded on the third try is a lesson for the template, not just a step.

## Two workers at once

Parallel work is allowed only when the two file lists do not overlap and neither worker needs the
other's output. The Producer marks those pairs in the plan before either brief is sent.

- **One file, one owner.** Write the file list into each brief before you brief either worker.
- **Shared files are the collision.** The config file, the string table, the entry module and the
  test runner are the usual ones. Give each shared file to one worker for the round, or have both
  workers list the keys they will add and let the Tech Lead apply both.
- **Separate copies, one merge order.** Each worker returns its own zip. The Tech Lead merges one,
  runs tests, then merges the other. Never merge both and then test.
- **Each worker is reviewed against its own brief**, not against the other's.
- **If the file lists overlap after all**, stop one worker, let the other finish, then re-brief the
  first against the merged result. Do not merge by hand.

In Overtime M2, the layout files and the sound list run together: they share no file. The
gameplay-engineer and the ui-engineer both edit the HUD, so they run one after the other.

The day-to-day loop around these steps is in [runbook.md](runbook.md).
