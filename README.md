# agent-company

A scalable company of AI agents: departments, one skill file per role, and a kickoff protocol that
decides who works on a project.

- [COMPANY.md](COMPANY.md) — how the company works and how a project starts.
- [ORG.md](ORG.md) — the departments and the twenty roles.
- [docs/project-kickoff.md](docs/project-kickoff.md) — the six steps from charter to report.
- [projects/overtime/](projects/overtime/) — the first project using the company.

## Using it

1. Write `projects/<name>/charter.md` from the template.
2. The CEO writes `projects/<name>/org.md`: active roles, deliverables, sequence.
3. Brief each worker with its role file (`agents/<dept>/<role>/SKILL.md`) and the slice of the design it needs.
4. Merge, check, report.

## Adding a role

One folder, one `SKILL.md`, one row in [ORG.md](ORG.md). See [docs/hiring.md](docs/hiring.md).
