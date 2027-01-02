# <name> — plan queue

<One line: this file drives the work, and the cron watchdog's name and schedule.>

## The build environment

- Node <version>; the local check: `<install>` → `<test>` → `<build>`.
- Traps met so far: <a package manager version that crashes, a step CI runs and the sandbox cannot>.
- The deploy: workflow `<name>`; `gh run list -R <owner>/<repo> --limit 1`; live at <url>.

## The rules every item keeps

- <a rule a reviewer can check>

## The queue

- [ ] **A1 <title>** — check: `<command>` · files: <path>, <path>
      <what it must do, in one or two lines>
- [ ] **A2 <title>** — check: manual: <what to look at, with its number> · files: <path> · needs: A1
      <what it must do>
