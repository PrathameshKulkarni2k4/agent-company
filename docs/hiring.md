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
