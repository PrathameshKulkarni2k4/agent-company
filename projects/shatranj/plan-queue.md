# Shatranj — plan queue (the end-to-end loop)

This file drives the work, the same way `overtime/docs/plan-queue.md` drives that repo. It is the
driving copy; the mirror is `agent-company/projects/shatranj/plan-queue.md`. A run reads it, takes
the first claimable item, does it, ticks the box, commits and pushes.

## The loop runs on completion

The queue is chained, not ticked on a clock: **when a worker's result arrives, the same turn
verifies it, merges it, ticks the box and starts the next item immediately**.

The scheduled task is a watchdog, not the driver. It fires every two hours (`0 */2 * * *`,
Asia/Kolkata, cron name **shatranj queue watchdog**) and runs `python3 tools/watchdog.py
projects/shatranj/plan-queue.md --apply` from the agent-company repo: a stale claim is released, a
stalled chain (newest commit on main over 45 minutes old, no claim) is restarted on the first open
item, and a finished queue makes it delete its own schedule.

## How an item is done

1. The repo is `PrathameshKulkarni2k4/shatranj`, branch `main`. Every item lands on `main` (the
   Pages deploy runs on push: `.github/workflows/deploy.yml` runs `npm ci`, `npm test`,
   `npm run build`, then deploys `dist`).
2. Claim the item before the first line of work:
   `python3 tools/queue.py projects/shatranj/plan-queue.md --claim A7 --worker <name>`, commit and
   push the claim. `--next` shows the first claimable item.
3. Verify: `npm test` and `npm run build`, and the change can be seen — a measured number or a
   screenshot, never "it looks fine".
4. Tick it: `python3 tools/queue.py ... --done A12 --evidence "<the check's result>" --commit <sha>`,
   mirror the file, commit, push, report one line: what was done, what is next.

## Parallel work

An item runs alone only when it shares a file with another item. Two items that own disjoint
files may run at the same time, one agent per item, one owner per file: A4 owned
`src/lib/engine.ts`, the worker and `public/engine/`; A6 owned `src/lib/review.ts` and its
test. Items that both edit `src/App.tsx` or `src/styles.css` stay serial — that shared file is
the lock. When two agents push at once the second does `git pull --rebase` and pushes again.

## The build environment (read this first)

- The sandbox runs Node 20; CI runs Node 22 (`actions/setup-node`). Vitest 5 warns EBADENGINE on
  Node 20 but runs — do not try to upgrade Node.
- **npm 10 crashes** on the vitest 5 peer tree ("Cannot read properties of null (reading
  'edgesOut')"). Run `npm install -g npm@11` first; the workflows do the same.
- Check locally: `npm install` → `npm test` → `npm run build` (that is `tsc --noEmit && vite build`).
- On Node 20 a FAILING vitest run makes vitest's own reporter crash on `Map.groupBy` — read the
  failure with `--reporter=json`.
- The deploy is the workflow **Test, build and deploy to GitHub Pages**:
  `gh run list -R PrathameshKulkarni2k4/shatranj --limit 1`. Green means the live site has it.
- The GitHub app cannot create repos, enable Pages or re-run a workflow (403). Those are owner
  actions in the browser; a new push is the way to re-trigger.
- The sandbox cannot curl `*.github.io` (not on the egress allowlist) — check the live site with
  the browser tools, or serve `dist/` locally under `/shatranj/`.

## The rules every item keeps

- Everything runs in the visitor's browser: no server, no account, no database, no analytics.
- Licence GPL-3.0-or-later. Every new dependency must be GPL-compatible and named in the README.
- One string table for all UI text (`src/i18n/en.ts`); no hardcoded text in a component.
- No new dependency without a reason written in the item.
- Never leave the site broken on main: the deploy runs on every push.

## The queue

- [x] **A1 Repo and first deploy** — done: tests 2/2, build 218.92 kB (68.61 kB gzip), live on GitHub Pages · commit: acff8d0
      Public repo under GPL-3.0, Vite + React + TS app shell, vitest smoke test, CI and Pages workflows, live at https://prathameshkulkarni2k4.github.io/shatranj/.
- [x] **A2 Board and move list** — done: tests 9/9, build 289.31 kB (92.51 kB gzip), 4-move PGN loaded on the live site · commit: 5697e06
      `src/lib/pgn.ts` (parsePgn: one FEN per half-move, from/to per move, never throws), `src/components/Board.tsx` (chessground, viewOnly, last-move highlight), `src/components/MoveList.tsx`, `src/App.tsx` (PGN box, Load game, ← → Home End, click a move).
- [x] **A3 Position tools** — done: tests 15/15, build 291.39 kB (93.07 kB gzip) · commit: 3225526
      `src/lib/fen.ts` (readFen / isValidFen, plain messages, never throws), FEN box with Load FEN (Enter loads), flip board via chessground orientation, copy FEN / copy PGN with a short Copied note, `tests/fen.test.ts`.
- [x] **A4 Engine in a worker** — done: tests 67/67, build 296.79 kB (94.96 kB gzip), boot 0.14-0.15 s · commit: 134122d
      `public/engine/stockfish-19-lite-single.js` + `.wasm` (1.85 MB), `src/lib/engine.ts` (Engine.boot/analyse/stop/destroy + pure helpers), `src/components/EngineStatus.tsx`, `tests/engine.test.ts`. Depth 12 from the start position: bestmove e2e4, score cp 31, about 95 ms.
- [x] **A5 Live analysis** — done: tests 94/94, build 300.74 kB (96.23 kB gzip), repaint 24-50 ms · commit: 851e939
      `src/lib/analysis.ts` (scoreToWhiteShare, formatEval, pvToSan, bestMoveArrow), `src/lib/useLiveAnalysis.ts` (one shared Engine, restarts the MultiPV-3 search on every FEN change), `src/components/EvalBar.tsx`, `LinesPanel.tsx`, Board.tsx autoShapes arrow.
- [x] **A6 The scoring model** — done: tests 29/29, build ok · commit: c510dc3
      `src/lib/review.ts` (winPercent on the lichess logistic curve, classify by win% drop: best ≤ 2, inaccuracy ≥ 10, mistake ≥ 20, blunder ≥ 30, moveAccuracy, reviewGame, winDrop), `tests/review.test.ts`. Every number is from the mover's point of view.
- [x] **A7 The review screen** — done: tests 114/114, build 305.88 kB (97.83 kB gzip), 60-move review 3.6 s · commit: 111548e
      `src/lib/gameReview.ts` (toMoverPerspective, buildMoveInputs, reviewParsedGame, criticalMoments), `src/lib/reviewLabels.ts`, `src/components/ReviewPanel.tsx`, MoveList badges, a Review game button that runs a second Engine over every position at depth 12 and destroys it afterwards.
- [x] **A8 Progress and cancel** — done: tests 138/138, build 308.14 kB (98.39 kB gzip), cancel 65 ms · commit: 0c6171f
      `src/lib/reviewProgress.ts` (reviewRunReducer with a runId token, reviewPercent, reviewProgressText), a `<progress>` bar, "reviewing position 34 of 121 · 28%" and a Cancel button that destroys the review Worker.
- [x] **A9 Share link and export** — done: tests 179/179, build 312.44 kB (100.12 kB gzip) · commit: 5807ebf
      `src/lib/share.ts` (encodeShare/decodeShare, base64url `#pgn=<b64url>&ply=N`, junk returns null), `src/lib/pgnExport.ts` (buildPgn, evalComment, evalAfterEachMove, readPgnHeaders), Copy link and Download PGN buttons, the hash kept current with replaceState.
- [x] **A10 i18n scaffold** — done: tests 194/194, build 315.89 kB (101.23 kB gzip), 73 keys, HTML identical · commit: e586617
      `src/i18n/en.ts` (73 keys), `src/i18n/index.ts` (t, setLanguage, getLanguage, tableKeys), every literal goes through t(); `tests/i18n.test.ts` (no key unused, no English text node left in a .tsx).
- [x] **A11 Mobile, keyboard, accessibility** — done: tests 211/211, Lighthouse accessibility 100 / performance 94, axe 0 violations, scrollWidth 375 at 375 px · commit: 732c67e
      `src/lib/keyboard.ts` (stepForEvent, isTypingTarget — arrow keys no longer move the board while typing in the PGN/FEN box), `src/lib/a11y.ts` (boardLabel), First/Previous/Next/Last stepper buttons, skip link, landmarks and h2 headings, aria-live engine status, 44 px tap targets, focus-visible ring, chessground coordinates pulled inside the board.
- [x] **A12 QA gate and v1 tag** — check: `npm test && npm run build` · files: README.md, CHANGELOG.md, package.json, tests/ · done: 211 tests, build 318.36 kB (101.82 kB gzip), Chromium/Firefox/WebKit smoke pass, Opera Game reviewed (88.1% / 83.9%), v1.0.0 tagged · commit: 655d18a
      Smoke-test the built site in Chromium, Firefox and WebKit, review one real game end to end, bump to 1.0.0, write the v1 README and a CHANGELOG, push main, tag v1.0.0.

- [x] **A13 Mate score is a win** — check: `npm test && npm run build` · files: src/lib/review.ts, tests/review.test.ts, src/lib/pgnExport.ts, tests/pgnExport.test.ts · done: 219 tests, build 318.63 kB (101.91 kB gzip), Opera Game Rd8# now best, White accuracy 93.5% · commit: 63debbe
      The mating move is scored as a blunder: the engine reports `mate 0` for the checkmated position, and winPercent() only treats a non-zero mate as decisive, so the win% drops to 50% after the move that ends the game. Treat a mate score for the side that just moved as a win (mate 0 included) and give the mating move a decisive eval comment in the exported PGN.

- [~] **A14 The eval bar at checkmate** — check: `npm test && npm run build` · files: src/lib/analysis.ts, tests/analysis.test.ts · claimed: chain 2027-01-02T17:25Z · branch: item/a14
      After A13 the review is right, but the live eval bar still shows 50% and "M0" on a checkmated position: scoreToWhiteShare() and formatEval() in src/lib/analysis.ts read mate 0 as a draw. Show a mate for the side that delivered it (100% / "M1" or "#") there too, and update tests/analysis.test.ts.

## After v1

Playing against the engine · accounts and saved games (Supabase) · puzzles from lichess's CC0
database · online play.
