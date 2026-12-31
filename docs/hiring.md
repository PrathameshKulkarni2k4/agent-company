# Hiring: adding a role or a department

A role is one folder with one `SKILL.md`. Nothing else in the company has to change for it to exist.

## Add a role

1. Create `agents/<dept>/<role-name>/SKILL.md`.
2. Write the frontmatter: `name` (kebab-case), `description` (when to use this role, written so that a
   delegate can tell it apart from the others), `allowed-tools`.
3. Fill the four sections: what the role owns, how it works, what brief it expects, what it delivers.
   Keep the checklist: it is what the reviewer checks.
4. Add a row to the department table in [ORG.md](../ORG.md).

## Add a department

1. Create `agents/<dept>/` with one role inside it.
2. Add the department to the tables in [ORG.md](../ORG.md) and the list in [COMPANY.md](../COMPANY.md).

## The rules of a good role file

- **One owner per subject.** If two roles own the same thing, the org chart will have two people
  disagreeing. Give the second role a different deliverable or drop it.
- **A description is a trigger.** It says when to hire this role, not what the role is. "Use when a
  delivery is merged and the build must pass" beats "quality assurance".
- **The checklist is the review.** Every item must be something a reviewer can check, not a virtue.
- **No role is a manager unless it also ships something.** The four management roles each produce a
  file: the org chart, the architecture note, the plan, the review.

## When to hire

Hire a role when a project needs the same kind of work twice and no existing role covers it. Until
then, the work belongs to an existing role.

| Signal | Role to add |
|---|---|
| Two deliveries in a row break the build, or a fixed bug comes back | QA Engineer |
| The milestone can be played but nobody can say whether it is fun | Playtest Lead |
| The frame rate or the render settings need a change, not a gameplay change | Engine Programmer |
| A new screen or panel is needed in two milestones running | UI Engineer |
| A build or asset script is edited by hand twice in one milestone | Tools Engineer |
| The deploy is done by hand and the live URL drifts from `main` | DevOps Engineer |
| Two documents give the same number and disagree | Technical Writer |
| The order a story is revealed in becomes a question in a review | Narrative Designer |
| The same shape of asset is authored twice — props, textures, effects | Environment Artist, Technical Artist or VFX Artist |
| The palette or the material list has to be set before a delivery can start | Art Director |
| Sound is the reason a milestone's feel is wrong | Audio Designer |
| A milestone has more than five steps and the order is unclear | Producer |
| Two workers both need to edit the same file | No new role. Split the brief, or serialise the two steps. |
| A worker's module has crossed 200 lines, or one file holds two systems | No new role. Split the brief. |

Two cautions:

- A role that exists and is not on the project's org chart costs nothing. The bench is in
  [ORG.md](../ORG.md) and in `projects/<name>/org.md`. Add the role, then leave it on the bench
  until a milestone needs it.
- If the same signal fires twice in one milestone, the brief is the problem. Read
  [project-kickoff.md](project-kickoff.md) before you hire.
