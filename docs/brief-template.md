# The brief template

A worker has no memory of the conversation it was hired for. This is the whole world it sees.

```
ROLE:            agents/<dept>/<name>/SKILL.md  (paste the file, or its path in the worker's copy)
PROJECT:         <name> — <one sentence from the charter>
MILESTONE:       <what must exist when this is done>

THE WORK:
  1. <file to add or change, and what it must do>
  2. ...

THE SPEC:        <the design chapter or numbers that cover this work>
READ FIRST:      <the files to open before writing anything>
CONSTRAINTS:     <no new dependency · numbers in config.js · module under 200 lines>

DELIVER:
  - the changed files, zipped
  - the test and build output, pasted
  - a list of every file added or changed and why
  - anything you could not do, said plainly

DO NOT:          <what is out of scope for this brief>
```

Rules for writing a brief:
- If the spec exists in the design book, paste the numbers into the brief; the worker may not have the book.
- Name the files to read first. A worker that reads the right file first is faster and makes fewer mistakes.
- Name what is out of scope. Scope creep in a brief is the most common cause of a wasted round.
