# The day runbook

The kickoff protocol in [project-kickoff.md](project-kickoff.md) starts a project. This is the loop
inside it: how a working session starts, how work goes out, how a delivery comes back, and when to
stop.

A session is one sitting. It ends with either a step merged or a question written down.

## 1. Start the session

Read four things, in this order, before you brief anyone:

| Read | For | File |
|---|---|---|
| The charter | the goal, the non-goals, the cut list | `projects/<name>/charter.md` |
| The org chart | who is active, the sequence, who is on the bench | `projects/<name>/org.md` |
| The last report | what shipped, what is open, what was next | the last report in the project folder |
| The plan | the status of each step: pending, active, done, blocked | the step list in `org.md`, or `plan-queue.md` |

Then write three lines before you start work:

```
Step:    <the step number we are on>
Worker:  <the role being briefed, or "none">
Check:   <the one check that must pass before this session ends>
```

If the charter does not exist, stop. No work starts before the charter is written. Take the gap to
the owner and write nothing else.
If the last report has an `OPEN` line, answer it first, or carry it forward into today's report.

## 2. Hand out work

One step, one worker, one brief.

1. Take the next step from the plan. If its input is not finished, take the step that produces it. In
   a queue-driven project the plan is `plan-queue.md`: the next step is `tools/queue.py <queue> --next`,
   and it is claimed (`--claim`) and pushed before the brief goes out — see [plan-queue.md](plan-queue.md).
2. Write the brief from [brief-template.md](brief-template.md). Paste the role file whole.
3. Fill the five blocks: `THE WORK` with a file per item, `THE SPEC` with the numbers and their
   units, `READ FIRST` with the files to open, `CONSTRAINTS` with the rules of the repo, `DO NOT`
   with the files another worker holds.
4. Read the brief back against this list. If any line is blank, the brief is not ready:
   - the role file is pasted, not named
   - every file to create or change is named
   - every number is given, with its unit, and its home in the config
   - the files to read first are named
   - the out-of-scope line names another worker's files where they overlap
   - the return shape is the report template's four blocks
5. Record it on the step: step number, owner, date out, the check.

Parallel: send a second brief in the same session only if the two file lists do not overlap and
neither needs the other's output. The rules are in
[project-kickoff.md](project-kickoff.md#two-workers-at-once).

## 3. Review a delivery

The review is the Tech Lead's. Run it in this order and do not skip a line.

| Check | Passes when |
|---|---|
| Read the diff | Every changed file was read. A summary is not a diff. |
| Tests | The suite ran in the target repo and the output is pasted, with counts |
| Build | The build ran and the output is pasted, with the bundle size |
| Numbers | No tunable number outside the config file |
| Size | No module over 200 lines, one system per file |
| Scope | Every file in the diff is named in the brief. Anything else is reverted or explained |
| Report shape | `DONE`, `CHANGED`, `CHECKED`, `NOT CHECKED`, `OPEN`, `NEXT` are all filled |
| Browser | For a milestone that ships, the thing was opened and played, console clean |

Then give one verdict:

| Verdict | When | Who does it |
|---|---|---|
| **Merge** | Every line above passes | Tech Lead |
| **Re-brief** | The work is the right shape but a rule is broken | Whoever wrote the brief, once, with the failing check quoted |
| **Split** | More than one worker's worth of files, or two systems in one delivery | Producer splits the step by file |
| **Do it yourself** | The fix is smaller than the brief that would describe it | Tech Lead, recorded on the step |

After the merge, update the plan: the step's status, the date, the check result. The review's
`CHANGED` and `CHECKED` lines are what the report is written from.

## 4. Write the report

The report goes to the owner at the end of a milestone, and at any point where a decision is needed.
Shape and worked examples: [report-template.md](report-template.md).

- Four blocks, one screen. `DONE`, `CHANGED`, `CHECKED`, `NOT CHECKED`, then `OPEN` and `NEXT`.
- Each `DONE` line: what exists now, and the check that proves it. Delete the adjectives.
- `NOT CHECKED` says what could not run and how the owner can check it themselves.
- `OPEN` is a question with a default, one sentence. Never a decision taken and mentioned after.
- `NEXT` is one line, and it answers the last report's `NEXT` line.
- Save the report in the project folder so the next session can read it.

## 5. The stop rule

Stop for the day when one of these is true:

- **The milestone's check passes** and the report is written. Mark the milestone shipped in `org.md`
  and write the next milestone's steps.
- **A step is blocked on a decision only the owner can make.** Write the question in `OPEN` with a
  default, and stop that step. Other steps with no dependency on it may continue.
- **The next step's input is not finished**, so nothing can start. Say so, and stop.

Do not stop with a step half-merged. Merge it or revert it, then stop.

At the end of the session, leave the plan in a state the next session can read:

```
STATUS   one line per step: pending · active · done · blocked
TODAY    what was merged, what was re-briefed, what was split
TOMORROW the one step to start with, and its check
OPEN     any question carried forward
```

## When the day goes badly

- **Two failed briefs on one step.** Stop re-briefing. Do it yourself, or cut the step from the
  milestone and record the cut.
- **The schedule slips.** Cut from the charter's cut list, in order, and say which item was cut.
  Never cut the quality bar. Never cut a check.
- **The design and the code disagree.** The document is the design. Write down which one is wrong in
  the report, and fix the other.
- **The milestone is too big for one session.** That is not a failure. Stop at a merged step, not at
  a half step, and write tomorrow's line.
