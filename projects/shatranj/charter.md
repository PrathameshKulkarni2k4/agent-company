# Project charter — Shatranj

| | |
|---|---|
| Owner | Prathamesh Kulkarni |
| Started | 2 January 2027 |
| Deadline | One item at a time; A11 next |
| Stack | React + Vite + TypeScript, chessground, chess.js, Stockfish 19 (WASM) |
| State | A1–A10 shipped. A11 (mobile, keyboard, accessibility) next. |
| Repo | https://github.com/PrathameshKulkarni2k4/shatranj |
| Live | https://prathameshkulkarni2k4.github.io/shatranj/ |

## The goal

A free chess analysis board that runs entirely in the visitor's browser: paste a PGN and get a
full game review — accuracy, every move classified, the critical moments — with no account, no
daily limit and no paywall. The engine is Stockfish 19 compiled to WebAssembly, so the analysis
costs the site nothing per user.

## Not in scope (v1)

- Accounts, a database, saved games, online play.
- Puzzles, lessons, an opening explorer, video.
- Playing against the engine (comes after v1).
- Languages other than English (the i18n scaffold is in, the strings are English only).

## Constraints

- No server: everything is computed in the browser; hosting is static.
- Licence GPL-3.0-or-later — Stockfish and chessground are GPL-3.0, so the source stays public.
- One string table for all UI text; no hardcoded text in a component.
- Hosting: GitHub Pages, deployed by `.github/workflows/deploy.yml` on every push to main.
  (Vercel can be added later; it needs the three Vercel secrets in the repo.)
- Budget: the page under 5 MB, and first paint does not wait for the engine.

## Where it stands

| Milestone | What it is | State |
|---|---|---|
| A1 | Repo, app shell, CI, first deploy | Shipped. Live on GitHub Pages. |
| A2 | Board and move list: chessground + chess.js, PGN paste, arrow-key stepping | Shipped. |
| A3–A5 | Position tools, the engine worker, live analysis | Shipped. |
| A6 | The scoring model | Shipped. |
| A7–A9 | Review screen, progress and cancel, share link | Shipped. |
| A10 | i18n scaffold | Shipped. |
| A11–A12 | Mobile, keyboard, accessibility; QA gate and v1.0.0 | Next: A11 |

The queue, with the check for each item, is in [plan-queue.md](plan-queue.md).

## The cut list, in order

1. The three-line MultiPV — keep one line.
2. The critical-moments list.
3. Eval comments on the exported PGN.
4. The share link in the URL hash.
5. The i18n table (the strings are English only anyway).
6. The deep-review setting — one review depth only.

## The design

The plan queue and the code comments are the design for now. Every number that matters
(review depth, move thresholds, engine path) lives in one place in `src/` when it is added.
