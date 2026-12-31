# The project kickoff protocol

Six steps. The first two are management; the last four are the work.

## 1. Charter (owner)

The owner writes `projects/<name>/charter.md`. It answers: what is the goal, what is explicitly not in
scope, when is it due, what are the constraints (stack, budget, hosting), and what gets cut first if the
schedule slips. A charter without a cut list is not finished.

## 2. Org (CEO)

The CEO reads the charter and writes `projects/<name>/org.md`: the active roles, one deliverable per
role, the order they run in, and which roles cannot run in parallel because they touch the same files.

Rule: the smallest org that finishes the milestone. A role is active only if it has a deliverable that
someone else depends on.

## 3. Plan (Producer)

The first milestone becomes numbered steps. Each step has one owner, an input, an output and a check
that could fail. The critical path is written on one line.

## 4. Brief (whoever delegates)

Every worker gets: its role file, the slice of the design that covers the work, the files it needs,
the constraints (no new dependency, numbers in the config), and the exact shape of what to return.
A worker has no memory of the conversation; the brief is the whole world.

Template: [brief-template.md](brief-template.md).

## 5. Delivery and review (Tech Lead)

The worker returns its files and a report. The Tech Lead reads the diff, runs the tests and the build,
and merges. A delivery is not merged on a summary: the summary is the worker's claim.

## 6. Report (CEO)

The CEO reports to the owner in one short message: what shipped, what is blocked, what needs a
decision. Every "done" names its check. Every open question is a question, not a silent assumption.

Template: [report-template.md](report-template.md).
