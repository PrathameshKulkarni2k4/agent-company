# agent-company

A scalable company of AI agents: departments, one skill file per role, and a kickoff protocol that
decides who works on a project.

- [COMPANY.md](COMPANY.md) — how the company works and how a project starts.
- [ORG.md](ORG.md) — the departments and the twenty-seven roles.
- [docs/project-kickoff.md](docs/project-kickoff.md) — the six steps from charter to report.
- [docs/runbook.md](docs/runbook.md) — the day-to-day loop: start a session, hand out work, review, report, stop.
- [docs/plan-queue.md](docs/plan-queue.md) — the queue loop: item format, claim, chain, watchdog.
- [projects/overtime/](projects/overtime/) — the first project using the company. M1 shipped, M2 next.

## Using it

1. Write `projects/<name>/charter.md` from the template.
2. The CEO writes `projects/<name>/org.md`: active roles, deliverables, sequence, the milestones and their checks.
3. Brief each worker with its role file (`agents/<dept>/<role>/SKILL.md`) and the slice of the design it needs.
4. Run the work from the project's plan queue (`projects/<name>/plan-queue.md`, checked by `tools/queue.py`).
5. Merge, check, report.

For a working session, follow [docs/runbook.md](docs/runbook.md) from the top.

## Adding a role

One folder, one `SKILL.md`, one row in [ORG.md](ORG.md). See [docs/hiring.md](docs/hiring.md).
