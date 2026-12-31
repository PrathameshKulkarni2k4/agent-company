# Org chart — Overtime, milestone M2 (the night)

## Active roles

| Role | Deliverable | Depends on | Check |
|---|---|---|---|
| CEO | Org chart and milestone plan for M2 | charter | every role has a deliverable and a check |
| Producer | The step list and the critical path | CEO | every step has one owner and one check |
| Game-designer | The five tasks' numbers and states, confirmed against the book | charter | every number has a unit |
| Level-designer | Floors 2 to 5 as layout files, with patrol routes | the book's maps | every map 16 rows of 24 characters |
| Gameplay-engineer | Lifts, keycards, tasks, the rearrangement rule | level layouts | tests for each system |
| UI-engineer | The task flow in the HUD: email, objective, keycard level | task system | no text outside the string table |
| Audio-designer | The synthesised sound set: lift, phone, stamp, footstep | the sound list | every sound has a subtitle string |
| QA-engineer | The suite, the browser smoke test, the regression list | the merge | console clean, 60 fps |
| DevOps-engineer | The deploy of M2 | the merge | the live URL shows the new version |
| Tech-lead | The review and the merge | every delivery | tests and build output quoted |

## Sequence

1. Floors 2 to 5 as layout files — level-designer — the map validator passes.
2. Lifts, keycards and the five tasks — gameplay-engineer — tests pass.
3. The task flow in the HUD — ui-engineer — the email panel and the objective line work on every floor.
4. The sound set — audio-designer — every cue has a recipe and a subtitle string.
5. The merge and the deploy — tech-lead, QA-engineer, DevOps-engineer — the suite is green and the live URL shows the new build.

## What is on the bench

- **Art director, environment artist, technical artist, vfx artist** — the look is milestone M4; M2 is still a grey box.
- **Narrative designer** — the five emails are already written in the book, chapter 22.
- **Playtest lead** — hired after M3, when the night can be played end to end.
- **Technical writer** — the book is current; hired again when the build and the book disagree.
