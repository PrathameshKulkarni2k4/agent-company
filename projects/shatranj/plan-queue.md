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

- [x] **A14 The eval bar at checkmate** — check: `npm test && npm run build` · files: src/lib/analysis.ts, tests/analysis.test.ts · done: 222 tests, build 318.78 kB (101.94 kB gzip); mate 0 shows M1/-M1 and 100%/0% · commit: dd22642
      After A13 the review is right, but the live eval bar still shows 50% and "M0" on a checkmated position: scoreToWhiteShare() and formatEval() in src/lib/analysis.ts read mate 0 as a draw. Show a mate for the side that delivered it (100% / "M1" or "#") there too, and update tests/analysis.test.ts.

## The review, made rigid (before anything else)

- [x] **A15 The review is deterministic** — check: `npm test && npm run build` · files: src/lib/engine.ts, src/lib/gameReview.ts, tests/gameReview.test.ts · done: 233 tests, build 319.62 kB (102.22 kB gzip); three browser runs byte-identical · commit: 09570f6
      Reviewing the same PGN twice must give the same labels, accuracies and evals: a fixed depth, one thread, a fixed hash, and no time-based limit anywhere in the review path. Pin it with a test, and diff two runs of the same game in the browser.
- [x] **A16 Best means the engine's move** — check: `npm test && npm run build` · files: src/lib/review.ts, src/lib/gameReview.ts, tests/review.test.ts · done: 272 tests, build 320.51 kB (102.50 kB gzip); best = the engine's own UCI pick · commit: c4bb2bb
      A move is labelled best only when it is the engine's own top choice for that position, not merely when the win% drop is 2 or less. Pass the engine's best move into the review input and use it; a move that keeps the win% but is not the engine's pick is good, not best.
- [x] **A17 Accuracy by the lichess formula** — check: `npm test && npm run build` · files: src/lib/review.ts, tests/review.test.ts · done: 282 tests, build 321.29 kB (102.80 kB gzip); lichess game accuracy (weighted mean + harmonic)/2 · commit: a2952ef
      A side's accuracy is a plain mean of its moves today. Use the published lichess accuracy: per-move accuracy from the win% drop, and a side's accuracy as the harmonic mean weighted by the volatility of the positions. Put the formula and its source in the module header, with a test on a known game.
- [x] **A18 Forced moves and dead positions** — check: `npm test && npm run build` · files: src/lib/review.ts, tests/review.test.ts · done: tests 319/319, build 322.86 kB; only-legal-move is best, decided positions (win% <5 or >95) never a blunder · commit: e27e754
      A move that is the only legal move, or the only move that does not lose at once, is best whatever the win% says. A move played in an already-decided position (win% under 5 or over 95) is never called a blunder. Test both.
- [x] **A19 A fixed corpus of known positions** — check: `npm test && npm run build` · files: tests/review-corpus.test.ts, tests/fixtures/ · done: tests 384/384 (41 new, 17 with the real Stockfish), build 324.03 kB; 8-case corpus · commit: 4b7acb3
      A table of hand-checked cases — mate in 1, a back-rank blunder, stalemate, promotion, en passant, castling, threefold repetition, a game that starts from a [FEN] header — each reviewed with the real engine and asserted, so a later change that breaks one is caught.
- [x] **A20 The review says how deep it looked** — check: `npm test && npm run build` · files: src/lib/gameReview.ts, src/components/ReviewPanel.tsx, src/App.tsx, src/i18n/en.ts · done: tests 319/319, build 322.86 kB; review shows Stockfish 19, depth 12 and says when the search stopped early · commit: 2862538
      Record the search depth and the engine name in the review result and show it ("Stockfish 19 · depth 12"); a review that ran at a lower depth says so instead of looking final.
- [x] **A21 The review survives an engine failure** — check: `npm test && npm run build` · files: src/lib/gameReview.ts, src/App.tsx, tests/gameReview.test.ts · done: tests 343/343, build 324.03 kB; retry once then fail the run, no partial review shown · commit: 4eff61f
      If the engine crashes, times out or returns a garbage line mid-review, the run shows an honest error and never presents a partial review as complete. Retry the position once, then fail the run.
- [x] **A22 A review QA harness in the repo** — check: `npm test && npm run build` · files: scripts/review-qa.mjs, .github/workflows/ci.yml · done: tests 343/343, build 324.03 kB (103.60 kB gzip); review-qa 21 checks over 3 games ALL PASS in CI · commit: 6243175
      A script that serves the built site, runs a set of real games through the review in headless Chromium and asserts the invariants: one label per move, accuracies 0-100, no NaN, critical moments only mistake or blunder, the same game twice gives the same numbers, a mating move is never a blunder. Run it in CI on every push.
- [x] **A23 PGN edge cases** — check: `npm test && npm run build` · files: src/lib/pgn.ts, tests/pgn.test.ts · done: tests 319/319, build 322.86 kB (103.23 kB gzip); FEN header game replays from its FEN · commit: 90a842f
      PGNs with comments, variations, NAGs, a [FEN] header (a game from a position), a game with no moves, and a 200-move game: parse and review without error; a bad one still shows the plain message.
- [x] **A24 Cross-check three games against lichess** — check: `npm test && npm run build` · files: scripts/lichess-check.mjs, docs/review-method.md · done: tests 389/389, build 324.14 kB; 11 lichess cloud-eval positions compared, docs/review-method.md · commit: 7f40b87
      Compare our review numbers for three public games against lichess's own analysis of the same games (its API is free), record the differences in docs/review-method.md, and fix what is plainly wrong. If the sandbox cannot reach lichess.org, say so and stop — do not fake a comparison.

- [x] **A25 A FEN game with Black to move is reviewed with the sides swapped** — check: `npm test && npm run build` · files: src/lib/gameReview.ts, src/lib/review.ts, tests/gameReview.test.ts, tests/review.test.ts · done: tests 389/389, build 324.14 kB (103.63 kB gzip); Rxb4 blunder for Black, Rd8# best for White · commit: f14ef4b
      inputsFromEvaluations and reviewGame both assume ply 0 is White's move (index % 2), so a game from a [FEN] header with Black to move gets both sides swapped: the blunder is called good and the game reads 100% / 100%. Read the side to move from the FEN (turnFromFen is already in hand) in both places. Test case from A19's report: [FEN "1r4k1/5ppp/8/8/1P6/8/5PPP/3R2K1 b - - 0 1"] 1... Rxb4 2. Rd8# — Rxb4 must be Black's blunder, Rd8# White's best.
- [x] **A26 Wire the forced-move flag into the review** — check: `npm test && npm run build` · files: src/lib/gameReview.ts, tests/gameReview.test.ts · done: tests 409/409, build 324.55 kB (103.74 kB gzip); onlyMove from the legal move count, ~0.17 ms a position · commit: 4ce71f7
      A18 added MoveInput.onlyMove but nothing sets it. buildMoveInputs holds the FEN and can count the legal moves (new Chess(fen).moves().length === 1); fill it in and test that a position with one legal move labels that move best.
- [x] **A27 The only move that does not lose at once** — check: `npm test && npm run build` · files: src/lib/engine.ts, src/lib/gameReview.ts, tests/gameReview.test.ts · done: tests 436/436, build 327.40 kB; multi-PV alternatives when a move would be a blunder or mistake · commit: 2d33a03
      A18's second half needs the engine's alternatives for the position before the move: a multi-PV search (MultiPV = the legal move count, capped) so every legal move has a score; then a move is best when every alternative also loses by the blunder margin. Do it in the review path only and keep it deterministic (A15: fixed depth, one thread, fixed hash) — say what the extra search costs.

- [x] **A28 The exported PGN of a Black-to-move game is numbered and signed wrong** — check: `npm test && npm run build` · files: src/lib/pgnExport.ts, tests/pgnExport.test.ts, src/App.tsx, src/components/MoveList.tsx · done: tests 409/409, build 324.43 kB; exported [FEN] game numbered 1... / 2., Result 1-0, mate #1 · commit: 374a5ce
      A25 fixed the review, but pgnExport.ts still reads the mover from ply parity: a [FEN] game with Black to move exports as "1. Rxb4 Rd8#" instead of "1… Rxb4 2. Rd8#", resultFromMoves returns 0-1 when White mates, and the mating move's comment is [%eval #-1] instead of [%eval #1]. Also App.tsx does not pass startSide to MoveList, so an unreviewed Black-to-move game shows "1." until the review lands.

## The look and the feel (UI/UX, after the review is rigid)

- [x] **A29 A design system in one place** — check: `npm test && npm run build` · files: src/styles.css, docs/design.md · done: tests 409/409, build 325.78 kB; 72 tokens, light theme, contrast 0 failures in both themes, docs/design.md · commit: 4ce73a2
      Colour, spacing, radius and type-scale tokens as CSS variables in one block; light and dark from prefers-color-scheme; docs/design.md records the tokens and the rules they follow (WCAG 2.2 AA is the floor). The page must look the same or better at 375 px and 1280 px.
- [x] **A30 A first screen that tells you what to do** — check: `npm test && npm run build` · files: src/App.tsx, src/components/EmptyState.tsx, src/lib/sampleGames.ts, tests/sampleGames.test.ts, src/i18n/en.ts, src/styles.css · done: tests 449/449 (run in two halves in the 1.6 GB sandbox), build 331.59 kB (106.27 kB gzip); empty state, 3 classics, file open and drop · commit: 1e1593f
      An empty state: "Paste a PGN, open a file, or start with a classic" — three built-in games as buttons (Opera Game 1858, Kasparov–Topalov 1999, Réti–Tartakower 1910), drag-and-drop a .pgn file anywhere on the page, and an Open file button.
- [x] **A31 One screen, three zones** — check: `npm test && npm run build` · files: src/App.tsx, src/styles.css, src/components/Tabs.tsx, src/i18n/en.ts · done: tests 465/465, build 337.48 kB (108.06 kB gzip); tabs Moves/Review/Engine, Import toggle, scrollHeight 971 -> 800 at 1280x800 · commit: 7e87e2f
      The side panel stops being one long stack: the board, the moves and the review each get their own zone (tabs or a clear order); the PGN and FEN boxes collapse behind an Import button once a game is loaded; the board and the stepper stay visible without scrolling at 1280x800.
- [x] **A32 A review card that reads like a report** — check: `npm test && npm run build` · files: src/components/ReviewPanel.tsx, src/i18n/en.ts · done: tests 409/409, build 325.78 kB (104.08 kB gzip); report card with accuracy bars, label-count chips, critical moments with eval · commit: 418ab7b
      Both accuracies as big numbers with a small bar, chips for the label counts (best 22, good 7, inaccuracy 2, mistake 1, blunder 1), the critical moments with the eval and the move, and the depth line.
- [x] **A33 The eval bar and the engine, made legible** — check: `npm test && npm run build` · files: src/components/EvalBar.tsx, src/components/EngineStatus.tsx, src/i18n/en.ts · done: tests 409/409, build 325.70 kB; wider eval bar, one engine line, quiet analysing indicator · commit: bff7ee1
      A wider bar with the number beside it (M3 for mate), the engine line cut to one honest sentence, and "analysing…" as a quiet indicator instead of text noise.
- [x] **A34 A move list that is easy to read** — check: `npm test && npm run build` · files: src/components/MoveList.tsx, src/styles.css · done: tests 482/482; one row per move pair, label colours, current move scrolled into view · commit: c858a0e
      One row per move pair (1. e4 e5), a coloured dot or symbol per label, the current move highlighted and scrolled into view, click and keyboard both work.
- [x] **A35 Mobile: the board first** — check: `npm test && npm run build` · files: src/App.tsx, src/styles.css · done: tests 513/513, build 342.08 kB (109.69 kB gzip); mobile board-first with a Review dock, no horizontal scroll at 375 · commit: 416414a
      Under 720 px the board fills the width with the stepper under it, the panel below, and a sticky Review game button; no horizontal scroll.
- [x] **A36 The finishing words** — check: `npm test && npm run build` · files: src/i18n/en.ts, index.html, README.md · done: tests 482/482, build 338.44 kB; microcopy pass, favicon, footer with licence and credits · commit: c8f6a9e
      A microcopy pass over every string, the page title and description, a favicon, and a footer with the licence and the source link.

- [x] **A37 Depth 12 is too shallow for tactics** — check: `npm test && npm run build` · files: src/lib/engine.ts, src/lib/gameReview.ts, tests/gameReview.test.ts · done: tests 482/482; depth 13 base, adaptive depth 22 for a move in doubt; 0 of 11 lichess positions disagree (9 agree, 2 tie) · commit: 7ff0168
      A24's lichess cross-check found two moves labelled wrong at the review's depth 12: Opera Game 15.Bxd7+ called a mistake (at depth 22 it is best, drop ~0) and Kasparov-Topalov 34.Qa1+ called a blunder (at depth 22 White is +3.66, best). Raise the review depth (or extend the search when the best move and the played move differ sharply) and re-measure against the same 11 lichess positions: the sign must agree on all of them, or say what still does not.

- [x] **A38 Style the review card with the new tokens** — check: `npm test && npm run build` · files: src/components/ReviewPanel.css, src/components/ReviewPanel.tsx · done: tests 436/436, build 327.40 kB; review card bars, chips and eval line styled from the A29 tokens, 0 contrast failures · commit: 784b8d6
      A32 added .accBar, .accBarFill, .chips, .chip, .chipName, .chipCount, .critMeta and .critEval to the review panel but the CSS for them never landed, so the accuracy bars render at zero height and the chips fall back to plain text. Style them from the token block in src/styles.css (A29), in the same component CSS file.

- [x] **A39 Wire A27's alternatives search into the app** — check: `npm test && npm run build` · files: src/App.tsx, tests/app.test.ts · done: tests 508/508, build 341.01 kB; alternatives search wired into the review run · commit: 6130284
      A27's alternatives search is inert: it only runs when reviewParsedGame is given an AlternativesEvaluator, and the production caller in App.tsx does not pass one. Add the fifth argument { evaluateAlternatives: (fen, multipv) => engine.analyseAlternativesForReview(fen, multipv).then((r) => r.lines) } and confirm on a game with a blunder that the label changes.

- [x] **A40 A shorter share link** — check: `npm test && npm run build` · files: src/lib/share.ts, tests/share.test.ts · done: tests 465/465, build 335.31 kB (107.34 kB gzip); Opera Game link 288 -> 42 chars, 100-move game 170 · commit: af9a572
      The hash carries the whole PGN, base64url'd: a 100-move game is about 800 characters. Encode the moves compactly instead (an index into the legal-move list per half-move, headers optional) and keep the current #pgn= links decodable. Target: a 100-move game under 250 characters.

- [x] **A41 Wire A37's deep extension into the app** — check: `npm test && npm run build` · files: src/App.tsx, tests/app.test.ts · done: tests 513/513, build 341.32 kB (109.50 kB gzip); deep extension wired: Napoleon 2.3 s -> 12.5 s, extendedDepth 22 · commit: 2aced27
      A37 raised the base depth to 13 (live), but its adaptive half is inert: reviewParsedGame only re-searches a move in doubt to depth 22 when options.evaluateDeep is passed, and App.tsx does not pass it. Add evaluateDeep: (fen) => engine.analyseForReview(fen, reviewSearchAt(REVIEW_EXTENSION.depth)) (see A37's report) and confirm on a game with a mistake that the move gets the deeper score.

- [x] **A42 Say which move is illegal** — check: `npm test && npm run build` · files: src/lib/pgn.ts, tests/pgn.test.ts, src/i18n/en.ts · done: tests 492/492, build 340.32 kB (109.18 kB gzip); says '2…Ne6 is not a legal move.' · commit: e71aacb
      A PGN with an impossible move (the owner pasted one: 1. Nf3 f6 2. b3 Ne6 ...) only says "That PGN could not be read." Say which move failed instead — the move number and the SAN, e.g. "2…Ne6 is not a legal move" — by replaying until the first illegal move and reporting it; keep the plain message for a file that is not a PGN at all.

- [x] **A43 Say when a game is Chess960** — check: `npm test && npm run build` · files: src/lib/pgn.ts, tests/pgn.test.ts, src/i18n/en.ts · done: tests 508/508, build 341.01 kB (109.41 kB gzip); Chess960 detected by Variant header or castling field, says so before the illegal-move path · commit: cbd63ef
      The owner's own chess.com game was a Chess960 game ([Variant "Chess960"], [FEN "bbrnkqnr/pppppppp/8/8/8/8/PPPPPPPP/BBRNKQNR w HChc - 0 1"]) and the site only said it could not be read: chess.js refuses a FEN whose castling field is not KQkq. Detect the variant (a Variant header, or a castling field that is not KQkq/-) and say plainly that Chess960 is not supported yet. Full Chess960 support would be its own, much bigger item (chess.js cannot play it).

## Repo hygiene and the next features (from the external review, 3 January)

- [x] **A44 A GitHub Release from the v1.0.0 tag, and the repo topics** — check: `gh release view v1.0.0 --repo PrathameshKulkarni2k4/shatranj && gh api repos/PrathameshKulkarni2k4/shatranj/topics` · files: CHANGELOG.md · done: release v1.0.0 published, 8 topics set, homepage set (topics + homepage done in the browser: the GitHub App cannot write repo settings) · commit: 27f023b
      v1.0.0 is tagged but there is no Release, so the sidebar counter is empty: create the Release from the tag with the CHANGELOG's v1 lines as the notes. Add the topics chess, stockfish, webassembly, react, typescript, pgn, chessground, chess-analysis.
- [x] **A45 CONTRIBUTING.md and issue templates** — check: `npm test && npm run build` · files: CONTRIBUTING.md, .github/ISSUE_TEMPLATE/ · done: tests 513/513, build 342.08 kB; CONTRIBUTING.md + bug_report / feature_request templates · commit: 84b54d6
      A short CONTRIBUTING (how to run, test and build; the GPL-3.0-or-later licence; what a good PR looks like) and two templates under .github/ISSUE_TEMPLATE/: bug report and feature request.
- [x] **A46 Screenshots in the README and a social preview** — check: `npm test && npm run build` · files: README.md, docs/screenshots/ · done: tests 527/527, build 492.23 kB; 4 screenshots in docs/screenshots, README images, 1280x640 social.png · commit: d260673
      A real screenshot at the top of the README: the board with the eval bar, the best-move arrow and the Review tab's badges. Plus a 1280x640 social preview image under docs/screenshots/social.png — upload it in the repo settings by hand, the API cannot.
- [x] **A47 Offline: a service worker and a manifest** — check: `npm test && npm run build` · files: vite.config.ts, index.html, public/, package.json · done: tests 527/527, build 492.23 kB (159.05 kB gzip); service worker cache shatranj-<hash>, offline reload 0 server requests, engine runs offline · commit: 405ba0c
      The app is 100% client-side, so a service worker caching the shell, the engine wasm and the hashed assets makes it work with no network at all. Cache-bust on each deploy (the hashed names make it easy); add a web manifest so it can be installed.
- [x] **A48 Opening name and ECO code** — check: `npm test && npm run build` · files: src/lib/opening.ts, tests/opening.test.ts, src/components/OpeningLine.tsx, src/i18n/en.ts · done: tests 527/527, build 492.23 kB; 3865 openings, OpeningLine above the move list, +49 kB gzip · commit: 6ab8d7b
      lichess's chess-openings list (CC0) as the data: the opening name and ECO code for the moves played, shown above the move list and in the review; "out of book" after the last book move.
- [x] **A49 The evaluation graph** — check: `npm test && npm run build` · files: src/components/EvalGraph.tsx, src/components/ReviewPanel.tsx, src/styles.css, src/i18n/en.ts · done: tests 553/553, build 497.01 kB (160.51 kB gzip); sparkline above the report card, critical dots, click to jump · commit: fc0d336
      A sparkline of the evaluation over the whole game in the Review tab (the win% per position the review already computes), with the critical moments marked; clicking a point jumps to that move.

- [x] **A50 The depth line says "depth 0 of 13" on a game that ends in mate** — check: `npm test && npm run build` · files: src/lib/gameReview.ts, src/components/ReviewPanel.tsx, tests/gameReview.test.ts · done: tests 558/558, build 497.04 kB (160.53 kB gzip); depth 0 (a finished position) left out of the reduction — mate games read depth 13 · commit: a29ebf1
      lowestDepthReached counts the checkmated position, whose search reports depth 0, so every game ending in mate shows "Stockfish 19 · depth 0 of 13 — the search stopped early". A mate score at depth 0 is a finished position, not a shallow search: leave it out of the lowest-depth reduction and say what the line shows then.
- [x] **A51 The review panel is cut off at 1280x800** — check: `npm test && npm run build` · files: src/components/ReviewPanel.tsx, src/components/ReviewPanel.css, src/styles.css · done: tests 558/558, build 497.18 kB (160.55 kB gzip); graph+cards side by side at >=1000px, critical list its own 3-row scroll box at >=721px · commit: 497800f
      At 1280x800 the review panel is about 308 px tall and the critical-moments list scrolls with only its first row visible (seen in docs/screenshots/review.png). Let the panel use the height the Review tab has, or make the critical list the scroll box with a visible first two or three rows.

## After v1

Playing against the engine · accounts and saved games (Supabase) · puzzles from lichess's CC0
database · online play.
