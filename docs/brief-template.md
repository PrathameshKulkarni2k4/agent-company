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

## A filled-in brief

A gameplay task from Overtime, M2. The numbers are examples of the shape; the real ones come from the
design book and go into the config file.

```
ROLE:            agents/engineering/gameplay-engineer/SKILL.md  (the file, pasted whole)

PROJECT:         Overtime — a first-person stealth horror game in an office at night: five floors,
                 five tasks, one clock, one figure who walks the corridors.
MILESTONE:       M2 (the night) — floors 2 to 5 are walkable, the lift works, a keycard opens the
                 door it is for, and the Manager walks his patrol.

THE WORK:
  1. src/game/lift.js — the lift answers a call from the floor the player is on; the doors open
     after 1.2 s, the ride takes 4.0 s, and the player cannot move while the doors are open.
  2. src/game/keycard.js — the player holds one keycard level. A door opens when the held level is
     equal or higher than the door's level. A refused door plays no sound and writes one line in
     the objective area.
  3. tests/lift.test.js and tests/keycard.test.js — one test per rule above, written so that it
     fails if the rule is broken.
  4. Wire both into the update loop in src/game/index.js. Update order: input, interact, lift,
     tasks, Manager.

THE SPEC:        Design book chapter 14 (the lift) and chapter 16 (keycards).
                 Numbers: LIFT_DOOR_MS 1200 · LIFT_RIDE_MS 4000 · LIFT_FLOORS [1,2,3,4,5] ·
                 KEYCARD_LEVELS 3. These go into src/config.js, not into a module.
READ FIRST:      src/config.js · src/game/interact.js · src/game/index.js · tests/interact.test.js.
                 The interact system is already written and tested; reuse it for the lift call
                 button rather than writing a second one.
CONSTRAINTS:     no new dependency · every tunable number in src/config.js · one system per file,
                 under 200 lines · no user-facing text in a module, it goes in src/strings.js.

DELIVER:
  - the changed files, zipped, without node_modules
  - the npm test and npm run build output, pasted
  - a list of every file added or changed and why
  - anything you could not do, said plainly

DO NOT:          the floors 2 to 5 layout files (the level-designer owns them) · the Manager's
                 patrol path (it comes from the layout files) · anything under src/ui/ (the
                 ui-engineer owns the HUD this round) · the sound files · a new dependency.
```

Why this brief works:
- `THE WORK` names a file per item, so the worker knows what to create before it opens the repo.
- Every number carries a unit and a home. Nothing is left for the worker to choose.
- `READ FIRST` names the one existing file to reuse. That is what stops a second interact system.
- `DO NOT` names the files another worker holds this round. That is the boundary that keeps two
  briefs from colliding on the same file.
- `DELIVER` is the report's shape. The worker that follows it hands back something the Tech Lead can
  review without asking a question.
- Nothing in the brief asks for an opinion. If a rule in the spec looks wrong, the worker says so in
  its report rather than changing the rule.
