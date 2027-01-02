# Shatranj — plan queue (the end-to-end loop)

This file drives the work, the same way `overtime/docs/plan-queue.md` drives that repo.
A run reads it, takes the **first unchecked item**, does it, ticks the box, commits and pushes.

## The loop runs on completion

The queue is chained, not ticked on a clock: **when an agent's result arrives, the same turn
verifies it, merges it, ticks the box and starts the next item immediately**.

The scheduled task is a watchdog, not the driver. It fires every two hours (`0 */2 * * *`,
Asia/Kolkata, cron name **shatranj queue watchdog**) and only does something when the chain
has stalled: it takes the first unchecked item and restarts the chain from there. If the
chain is healthy — the newest commit on `shatranj` main is under 45 minutes old — it says so
in one line and stops. When the last item is ticked, the watchdog deletes itself.

## How an item is done

1. The repo is `PrathameshKulkarni2k4/shatranj`, branch `main`. Every item lands on `main`
   (the Pages deploy runs on push: `.github/workflows/deploy.yml` runs `npm ci`, `npm test`,
   `npm run build`, then deploys `dist`).
2. Local check before pushing: `npm install`, `npm test`, `npm run build`. (Use npm 11 — npm 10
   crashes resolving the vitest 5 peer tree; the workflow installs npm 11 for the same reason.)
3. Verify the result: the build passes, the suite passes, and the change can be seen — a
   measured number or a screenshot, never "it looks fine".
4. Tick the box here, commit, push, report one line: what was done, what is next.

## Parallel work

An item runs alone only when it shares a file with another item. Two items that own disjoint
files may run at the same time, one agent per item, one owner per file: A4 owns
`src/lib/engine.ts`, the worker and `public/engine/`; A6 owns `src/lib/review.ts` and its
test. Items that both edit `src/App.tsx` or `src/styles.css` stay serial — that shared file is
the lock. When two agents push at once the second does `git pull --rebase` and pushes again.

## The build environment (read this first)

- The sandbox runs Node 20; CI runs Node 22 (`actions/setup-node`). Vitest 5 warns
  EBADENGINE on Node 20 but runs — do not try to upgrade Node.
- **npm 10 crashes** on the vitest 5 peer tree ("Cannot read properties of null (reading
  'edgesOut')"). Run `npm install -g npm@11` first; the workflows do the same.
- Check locally: `npm install` → `npm test` → `npm run build` (that is `tsc --noEmit && vite build`).
- The deploy is the workflow **Test, build and deploy to GitHub Pages**:
  `gh run list -R PrathameshKulkarni2k4/shatranj --limit 1`. Green means the live site has it.
- The GitHub app cannot create repos, enable Pages or re-run a workflow (403). Those are
  owner actions in the browser; a new push is the way to re-trigger.
- The sandbox cannot curl `*.github.io` (not on the egress allowlist) — check the live site
  with the browser tools.

## The rules every item keeps

- Everything runs in the visitor's browser: no server, no account, no database, no analytics.
- Licence GPL-3.0-or-later. Every new dependency must be GPL-compatible and named in the README.
- One string table for all UI text (`src/i18n/en.ts` from A10); no hardcoded text in a component.
- No new dependency without a reason written in the item.
- Numbers that a test depends on live in one module (`src/lib/constants.ts`), not inline.
- Never leave the site broken on main: the deploy runs on every push.

---

## The queue

- [x] **A1 Repo and first deploy** — done: tests 2/2, build 218.92 kB (68.61 kB gzip), live
      public repo under GPL-3.0, Vite + React + TS app shell (`src/App.tsx`, `src/lib/app.ts`, `src/styles.css`), vitest smoke test (`tests/app.test.ts`), CI and Pages workflows, live at https://prathameshkulkarni2k4.github.io/shatranj/. CI: tests 2/2, build 218.92 kB (68.61 kB gzip).

- [x] **A2 Board and move list** — done: tests 9/9, build 289.31 kB (92.51 kB gzip), live site checked
      `src/lib/pgn.ts` (parsePgn: one FEN per half-move, from/to per move, errors never thrown), `src/components/Board.tsx` (chessground, viewOnly, last-move highlight), `src/components/MoveList.tsx`, `src/App.tsx` (PGN box, Load game, ← → Home End, click a move). Tests 9/9, build 289.31 kB (92.51 kB gzip). Checked on the live site: a 4-move PGN loaded, click set ply 3, ArrowRight moved to 4.

- [x] **A3 Position tools** — done: suite 15/15, build 291.39 kB (93.07 kB gzip), deploy green · commit: 3225526
      `src/lib/fen.ts` (readFen / isValidFen, plain messages, never throws), FEN box with Load FEN (Enter loads), flip board via chessground orientation, copy FEN / copy PGN with a short Copied note, `tests/fen.test.ts` (6 tests). Suite 15/15, build 291.39 kB (93.07 kB gzip), deploy green on 3225526.

- [x] **A4 Engine in a worker** — done: suite 67/67, build 296.79 kB (94.96 kB gzip), boot 0.14-0.15 s · commit: 134122d
      `public/engine/stockfish-19-lite-single.js` + `.wasm` (1.85 MB), `src/lib/engine.ts` (Engine.boot/analyse/stop/destroy + pure helpers parseBestMove, parseInfo, formatScore, toWhitePerspective, turnFromFen, engineUrl), `src/components/EngineStatus.tsx`, `tests/engine.test.ts` (23 tests). Boot measured 0.14-0.15 s in headless Chromium on localhost; depth 12 from the start position gives bestmove e2e4, score cp 31, about 95 ms. Suite 67/67, build 296.79 kB (94.96 kB gzip), commit 134122d.

- [x] **A5 Live analysis** — done: 94 tests, build 300.74 kB (96.23 kB gzip), repaint 24-50 ms
      `src/lib/analysis.ts` (scoreToWhiteShare, formatEval, pvToSan, bestMoveArrow), `src/lib/useLiveAnalysis.ts` (one shared Engine for the page, restarts the MultiPV-3 search on every FEN change), `src/components/EvalBar.tsx`, `LinesPanel.tsx`, Board.tsx autoShapes arrow, EngineStatus.tsx now display-only. `engine.ts` gained setOption and analyseLines. 94 tests, build 300.74 kB (96.23 kB gzip). Measured in headless Chromium: a move click repaints the bar, arrow and lines in 24-50 ms, full depth-12 three-line search lands 0.2-0.3 s after the click; exactly one Worker.

- [x] **A6 The scoring model** — done: tests 29/29, build ok · commit: c510dc3
      `src/lib/review.ts` (winPercent on the lichess logistic curve, classify by win% drop: best ≤ 2, inaccuracy ≥ 10, mistake ≥ 20, blunder ≥ 30, moveAccuracy, reviewGame, winDrop), `tests/review.test.ts` (29 tests). Every number is from the mover's point of view. Commit c510dc3.

- [x] **A7 The review screen** — done: 114 tests, build 305.88 kB (97.83 kB gzip), 60-move review 3.6 s
      `src/lib/gameReview.ts` (toMoverPerspective, buildMoveInputs, reviewParsedGame, criticalMoments), `src/lib/reviewLabels.ts`, `src/components/ReviewPanel.tsx` (both accuracy % big, legend, critical-moments list that jumps), MoveList badges, a Review game button that runs a second Engine over every position at depth 12 and destroys it afterwards. 114 tests, build 305.88 kB (97.83 kB gzip). Measured: 60-move game reviewed in 3.6 s, 10-move in 1.5 s.

- [x] **A8 Progress and cancel** — done: 138 tests, build 308.14 kB (98.39 kB gzip), cancel 65 ms
      `src/lib/reviewProgress.ts` (reviewRunReducer with a runId token, reviewPercent, reviewProgressText), `<progress>` bar + "reviewing position 34 of 121 · 28%" + Cancel button; cancel destroys the review Worker and clears the state. 138 tests, build 308.14 kB (98.39 kB gzip). Measured: the bar advanced through 35 values over a 60-move game, 3.93 s total, cancel cleared the UI in 65 ms and the page kept working.

- [x] **A9 Share link and export** — done: 179 tests, build 312.44 kB (100.12 kB gzip), shared link loads at its ply
      `src/lib/share.ts` (encodeShare/decodeShare, base64url `#pgn=<b64url>&ply=N`, junk returns null), `src/lib/pgnExport.ts` (buildPgn, evalComment, evalAfterEachMove, readPgnHeaders), Copy link and Download PGN buttons, the hash kept current with replaceState. 179 tests, build 312.44 kB (100.12 kB gzip). Measured: a shared link loads at its ply, ArrowRight rewrites the hash without growing history, a reviewed game downloads with `[%eval 0.28]` / `[%eval #1]` and accuracy headers.

- [x] **A10 i18n scaffold** — done: 194 tests, build 315.89 kB (101.23 kB gzip), 73 keys, HTML identical
      `src/i18n/en.ts` (73 keys), `src/i18n/index.ts` (t, setLanguage, getLanguage, tableKeys), every literal in App.tsx, the six components and the lib modules that produce text now goes through t(); rendered HTML diffed identical to the previous commit. `tests/i18n.test.ts` (15 tests, incl. no key unused, no English text node left in a .tsx). 194 tests, build 315.89 kB (101.23 kB gzip). index.html title and meta description stay static English.

- [x] **A11 Mobile, keyboard, accessibility** — done: 211 tests, build 318.36 kB (101.82 kB gzip), Lighthouse accessibility 100 / performance 94, axe 0 violations, scrollWidth 375 in every state · commit: 732c67e
      `src/lib/keyboard.ts` (stepForEvent, isTypingTarget — arrow keys no longer move the board while typing in the PGN/FEN box), `src/lib/a11y.ts` (boardLabel), First/Previous/Next/Last stepper buttons, skip link, landmarks and h2 headings, aria-live engine status, 44 px tap targets, focus-visible ring, chessground coordinates pulled inside the board.

- [ ] **A12 QA gate and v1 tag** — check: `npm test && npm run build` · files: tests/, .github/workflows/deploy.yml
      three browsers, suite green, one real game reviewed end to end, then tag v1.0.0.

## After v1

Playing against the engine · accounts and saved games (Supabase) · puzzles from lichess's CC0
database · online play.
