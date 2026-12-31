# Project charter — Overtime

| | |
|---|---|
| Owner | Prathamesh Kulkarni |
| Started | 31 December 2026 |
| Deadline | One night per milestone; M2 next |
| Stack | three.js, Vite, plain ES modules |

## The goal

A first-person stealth horror game set in an office at night, playable in a browser tab: five floors,
five tasks, one clock from 8:14 pm to 9:00 am, and one figure who walks the corridors and hears
everything the player does.

## Not in scope

- Multiplayer, mobile touch controls, gamepad.
- Combat, a weapon, or any way to hurt the Manager.
- A level editor, procedural floors, voice acting.

## Constraints

- Stack: three.js on Vite, no framework, no new dependency without a decision.
- Budget: 60 fps at 1080p on a laptop with integrated graphics, under 1.5 MB gzipped.
- Hosting: GitHub Pages, deployed by the workflow on every push to main.

## The cut list, in order

1. The optional noise ripple in the tutorial.
2. The dust motes and the light shafts.
3. The three quality presets, leaving only Medium.
4. The rearrangement rule, leaving the building static.
5. The second phone on floor 3.
6. The spare key and the locked door it opens.
7. The torch, leaving the lamps as the only light.

## The design

The 100-page design bible is in the game repository at `docs/overtime-game-design-bible.pdf`; its
source is `docs/book/`. Every number in the game lives in `src/config.js`.
