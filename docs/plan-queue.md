# The plan queue

The queue is the plan a project runs on: one file of numbered items, each with a check, taken in
order. It is the loop between the sessions of [runbook.md](runbook.md): a session ends with a step
merged, and the queue says which step is next.

## Where the queue lives

| Copy | Path | Who reads it |
|---|---|---|
| The driving copy | `<project repo>/docs/plan-queue.md` | every worker and every watchdog |
| The mirror | `projects/<name>/plan-queue.md` in this repo | the CEO's report and the next session |

The two copies hold the same text. The loop ticks the driving copy and copies the file into the
mirror in the same commit. The Producer writes the queue from the milestone's steps, in the item
format below. The template is [projects/_template/plan-queue.md](../projects/_template/plan-queue.md).

## The item

```markdown
- [ ] **A7 The review screen** — check: `npm test && npm run build` · files: src/components/Review.tsx, src/App.tsx · needs: A6
      Both accuracy scores, per-move badges, a critical-moments list, click any move to jump to it.
- [~] **A8 Progress and cancel** — check: `npm test && npm run build` · files: src/components/Progress.tsx, src/App.tsx · claimed: worker-3 2027-01-02T18:05Z · branch: item/a8
      A progress bar over the game; a 60-move review finishes under 2 minutes.
- [!] **A9 Share link** — blocked: the hash format needs the owner's answer on the last report's OPEN line · attempts: 2
- [x] **A6 The scoring model** — done: tests 29/29, build ok · commit: c510dc3
      src/lib/review.ts — winPercent, classify, moveAccuracy, reviewGame.
```

The headline line carries the state mark, the id and the title, then the fields after an em dash,
separated by ` · `:

| Field | On | What it says |
|---|---|---|
| `check:` | every open or claimed item | the command that must exit 0, in backticks; or `manual:` and the thing to look at, with its number |
| `files:` | every open or claimed item | the paths the item owns — this is the lock. A folder path ending in `/` covers every file under it |
| `needs:` | an open item | the ids that must be `[x]` first: `needs: A6, A7` |
| `claimed:` | a `[~]` item | `<worker> <UTC time>`: who holds it, since when |
| `branch:` | a `[~]` item | the branch the work is on; the watchdog looks for commits there |
| `attempts:` | a blocked or re-opened item | failed tries so far; the second one blocks it |
| `done:` | a `[x]` item | the check's result: `tests 31/31, build ok` |
| `commit:` | a `[x]` item | the sha the result is in |
| `blocked:` | a `[!]` item | why it stopped, and who can clear it |

The description sits under the headline, indented, and is never parsed. One item, one check: a check
that cannot fail is not a check, and an item with two checks is two items. No field value may contain
` · `. Items are every `- [ ]` / `- [x]` line in the file, whatever section it sits under — a queue
groups its items by theme — and fenced code blocks are skipped.

## The four states

| Mark | State | Set by | Cleared by |
|---|---|---|---|
| `[ ]` | open | the Producer | — |
| `[~]` | claimed | the worker, in its first push | the verifier's `done:`, or the watchdog when the claim is stale |
| `[!]` | blocked | the verifier, after two failed attempts | the owner's answer |
| `[x]` | done | the verifier, after the check passed | never |

An item is never deleted and never renumbered. An item cut by the charter's cut list is ticked with
`done: cut — cut-list item 3` (no commit).

## Claim before you work

Two workers must never take the same item. The claim is the lock, and the claim is a commit.

1. Take the first claimable item — open, its `needs:` done, and its `files:` overlapping no claimed
   item's `files:`: `python3 tools/queue.py <queue> --next`. `--next --all` lists the items that can
   be claimed together right now — no two of them share a file — so two or three workers can start in
   one turn; claim each one separately, then brief each worker.
2. Claim it: `python3 tools/queue.py <queue> --claim A7 --worker <name> [--branch fix/a7]`. That sets
   `[~]` and writes `claimed: <name> <time>` and `branch:` (default `item/<id>`).
3. Commit and push the claim before the first line of work. A claim that is not pushed is not a claim.
4. Work on the branch, push it, and return the report. A job that runs long is kept alive with
   `--renew A7` (it bumps the claim time) or simply by pushing to the branch.

`tools/queue.py --check` refuses two claims whose file lists overlap (a folder path counts for the
files under it), a claim on an item that is already held, and a claim on an item whose `needs:` are not
done. When two workers claim in the same minute, the queue file itself is the shared file: the second
push does `git pull --rebase` and claims again.

## The chain: the loop runs on completion

The queue is chained, not ticked on a clock. **When a worker's result arrives, the same turn verifies
it, merges it, ticks the box and starts the next item.**

1. The worker pushes its branch and returns its report.
2. The verifier — a different agent from the implementer — runs the item's `check:` on the merged
   result and reads the diff. Its output is what goes into `done:`.
3. Merge, then tick:
   `python3 tools/queue.py <queue> --done A7 --evidence "tests 31/31, build ok" --commit <sha>`.
   `--run-check A7` runs the item's `check:` for you, prints its output and the `--done` line ready
   with the current commit. A check that fails: `--fail A7 --reason "<the failing output>"` counts the
   try and puts the item back to open; the second `--fail` blocks it.
4. In the same turn, claim the next item and brief its worker.
5. Report one line: what was done, what is next.

Never end a turn with a claimed item and no worker on it. Never tick an item you implemented
yourself without a second agent having run its check.

## The watchdog

The watchdog is not the driver. It is a scheduled task (every two hours, `0 */2 * * *`, in the
owner's timezone) that runs one command — `python3 tools/watchdog.py <queue> --apply` — and acts only
when the chain has stalled. It reads the queue first, never the last commit alone: a claim is alive
while its branch has a commit newer than the claim time.

| The queue says | The watchdog does |
|---|---|
| a `[~]` claim older than 120 minutes, with no commit on its `branch:` since the claim | release it, back to `[ ]`, and say so in the commit |
| no claim, and the newest commit on the default branch is older than 45 minutes | claim the first open item, start a worker, continue the chain |
| every item is `[x]` or `[!]` | report to the owner, then delete its own schedule |
| anything else | print one line and stop |

A commit that ticks nothing does not make the chain healthy.

## Two workers at once

- The file lists are disjoint: `files:` is the lock, and `tools/queue.py --check` compares them.
- `--next --all` gives the widest set that can run together: it takes items in queue order and skips
  any that shares a file with one already in the set. Claim each, then brief one worker per item.
- One worker per item, one claim per item.
- The second worker to push runs `git pull --rebase` and pushes again.
- If the lists overlap after all, release the later claim and re-brief it against the merged result.
- Each worker is reviewed against its own brief.

## When an item goes badly

| What happened | The response |
|---|---|
| The check fails once | `--fail` with the output quoted: the item goes back to open, `attempts: 1` |
| The check fails twice | `--fail` again: `[!] blocked:` with the output and `attempts: 2`; only the owner clears it (`--unblock`) |
| The worker is silent | its claim goes stale; the watchdog releases it and the next worker takes it |
| The item is bigger than its `files:` | the Producer splits it into two items with disjoint file lists |
| The owner must decide | `[!] blocked:` with the question and its default; the rest of the queue keeps moving |

The full response table for a bad delivery is in [project-kickoff.md](project-kickoff.md).

## The build environment

Every queue carries a `## The build environment` section, because a worker's sandbox is fresh and the
next one pays for every rediscovered fact. It records:

- the tool versions the repo needs, and the one command that installs them;
- the local check, in order: install, test, build;
- the traps already met: a package manager version that crashes, a Node version that warns, a step CI
  runs and the sandbox cannot;
- what the sandbox cannot reach, and the way round it;
- how to see the deploy: the workflow name, the command that lists its last run, the live URL.

The facts that hold for every project run in Indus Cowork:

- The GitHub app can push and open a pull request; it cannot create a repository, enable Pages or
  re-run a workflow (403). Those are owner actions in the browser, and a new push is the way to
  re-trigger a deploy.
- The sandbox cannot fetch `*.github.io`: check the live site with the browser tools.
- A foreground command runs for at most 300 seconds; a longer one runs in the background.

## The tools

| Command | What it does |
|---|---|
| `queue.py <queue> --check` | CI: fails on a broken queue; prints the state of every item |
| `queue.py <queue> --next [--all]` | the first claimable item, or the set that can run together |
| `queue.py <queue> --claim A11 --worker w3 [--branch fix/a11]` | claim it |
| `queue.py <queue> --renew A11` | bump the claim time of a long job |
| `queue.py <queue> --run-check A11 [--cwd DIR]` | run the item's check, print its output and the `--done` line |
| `queue.py <queue> --done A11 --evidence "…" --commit <sha>` | tick it after the check passed |
| `queue.py <queue> --fail A11 --reason "…"` | count a failed try; the second one blocks the item |
| `queue.py <queue> --block A11 --reason "…"` / `--unblock A11` | block it / the owner clears it |
| `queue.py <queue> --release A11` | free a claim |
| `watchdog.py <queue> [--apply]` | one watchdog run: healthy, release, claim, or finished |
| `sync_queue.py --project shatranj --from <path>` | copy the driving queue into the mirror and stamp its hash |
| `sync_queue.py --check` | CI: a mirror edited after its sync fails |

## Keeping the mirror honest

The driving copy and the mirror are two files, so they can drift. `tools/sync_queue.py --project
<name> --from <path to the driving docs/plan-queue.md>` copies the driving file into
`projects/<name>/plan-queue.md` and writes `projects/<name>/queue-sync.json`: the source, the commit
it came from and the sha256 of the text. CI runs `sync_queue.py --check` and fails when a mirror was
edited after its sync. `queue.py` updates the stamp itself when it moves a mirror (a claim, a
tick), so the loop does not turn CI red; a hand edit still does. Never edit the mirror by hand — run
the sync.

## The queue, checked

`python3 tools/queue.py <queue> --check` runs in CI on every `projects/*/plan-queue.md`. It fails on
a duplicate id, an open or claimed item with no `check:` or `files:`, two claims that share a file, a
claim with no time or no `branch:`, a `needs:` that names no item, a done item with no evidence, a
blocked item with no reason, and a queue with no `## The build environment` section. A done item with
no `commit:`, and an item waiting on a `needs:` that is not done, are warnings.
