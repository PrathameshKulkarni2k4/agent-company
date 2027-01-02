# The Company

A company of AI agents that ships software projects. The company is a repository: one role file per
agent, a management layer that decides who works on what, and a project folder per job.

Nothing here runs by itself. The repository is the company's memory and its rulebook: when a project
starts, the management roles read the charter, pick the roles that project needs, and write an org
chart for it. Workers are then briefed from their role file, so every agent gets the same
instructions every time.

## The three levels

| Level | Who | Does |
|---|---|---|
| Owner | the human | Writes the charter, approves the milestone, takes the report |
| Management | CEO, CTO, Producer, Tech Lead | Chooses the org, splits the work, reviews, reports |
| Workers | every other role | Does one bounded piece of work and reports back |

## How a project starts

1. **Charter.** The owner writes `projects/<name>/charter.md`: goal, non-goals, deadline, constraints, the cut list.
2. **Org.** The CEO reads the charter and writes `projects/<name>/org.md`: which roles are active, what each delivers, in what order, and the milestones with the check for each.
3. **Plan.** The Producer turns the first milestone into numbered steps with an owner and a check each,
   in the project's plan queue (`docs/plan-queue.md` in the project repo, mirrored at
   `projects/<name>/plan-queue.md`). The loop that runs it is [docs/plan-queue.md](docs/plan-queue.md).
4. **Brief.** Each worker is briefed with its role file plus the slice of the design that covers its work.
5. **Delivery.** The worker returns its files and a report. The Tech Lead reviews the diff and runs the tests and the build.
6. **Report.** The CEO reports to the owner: what shipped, what is blocked, what needs a decision.

The protocol in full: [docs/project-kickoff.md](docs/project-kickoff.md).

## The rules that do not change between projects

- **Charter before org.** No work starts before the charter is written.
- **The smallest org that finishes the milestone.** Every active role has a named deliverable.
- **A claim is not a check.** "Done" means a test, a build, a screenshot or a measurement.
- **Numbers, not adjectives.** Every rule and every budget carries a unit.
- **The document is the design.** Where the document and the code disagree, one of them is wrong and the report says which.
- **Cut from the cut list.** Scope shrinks; the quality bar does not.

## The departments

See [ORG.md](ORG.md). Twenty-seven roles across seven departments: leadership, design, engineering,
art, audio, quality and writing. The engineering roles cover games, web and mobile; which ones a
project hires is in [docs/hiring.md](docs/hiring.md#which-roles-a-project-hires).

## Projects

| Project | Charter | Org | State |
|---|---|---|---|
| Overtime | [projects/overtime/charter.md](projects/overtime/charter.md) | [projects/overtime/org.md](projects/overtime/org.md) | M1 shipped, M2 next |
| Shatranj | [projects/shatranj/charter.md](projects/shatranj/charter.md) | — (the queue is the plan) | A1–A10 shipped, A11 next |

## The templates

- [docs/brief-template.md](docs/brief-template.md) — how a worker is briefed.
- [docs/report-template.md](docs/report-template.md) — how a worker reports.
- [docs/project-kickoff.md](docs/project-kickoff.md) — the six steps above, in detail.
- [docs/runbook.md](docs/runbook.md) — the day-to-day loop: start a session, hand out work, review a delivery, write the report, stop.
- [docs/plan-queue.md](docs/plan-queue.md) — the queue loop: the item format, the claim, the chain, the watchdog.
- [docs/hiring.md](docs/hiring.md) — how to add a role or a department, and the signals that say which role to add.
- [projects/_template/charter.md](projects/_template/charter.md), [projects/_template/org.md](projects/_template/org.md)
  and [projects/_template/plan-queue.md](projects/_template/plan-queue.md).
