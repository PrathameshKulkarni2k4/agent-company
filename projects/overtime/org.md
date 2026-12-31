# Org chart — Overtime

M1 is shipped: the printer task, the interact system, the email panel and the caught screen, with 24
tests passing. This chart is for **M2 (the night)**, the next milestone. The charter is in
[charter.md](charter.md).

## The milestones

| Milestone | What it is | The check |
|---|---|---|
| M1 | The first floor: the printer task, the interact system, the email panel, the caught screen | **Shipped.** 24 tests passing; floor 1 plays in a browser tab; console clean. |
| M2 | The night: floors 2 to 5, the lift, keycards, the five tasks, the Manager's patrol | Five floors walkable; the map validator passes on every floor; the suite is green; the live URL shows the new build. |
| M3 | The feel: the Manager's hearing, footsteps, the sound set, the tension | The night plays end to end; every cue has a recipe and a subtitle string; 60 fps at 1080p on integrated graphics. |
| M4 | The look: palette, props, lighting, the dust motes, the quality presets | Screenshots match the book's plates; the bundle stays under 1.5 MB gzipped; still 60 fps. |
| M5 | The finish: the morning, the caught screen, the cut list settled, the deploy | The night runs from 8:14 pm to 9:00 am and ends at either the morning or the caught screen; the regression list is green; every cut-list item is shipped or cut, and the report says which; the live URL on `main` shows M5. |

A milestone starts only when the one before it has passed its check. If a check cannot be met, cut
from the charter's cut list, in order, and say which item was cut.

## Active roles, M2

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

Parallel work: the layout files (step 1) and the sound set (step 4) share no file and can run
together. The gameplay-engineer and the ui-engineer both touch the HUD, so steps 2 and 3 run one
after the other, not side by side.

## What is on the bench

- **Art director, environment artist, technical artist, vfx artist** — the look is milestone M4; M2 is still a grey box.
- **Narrative designer** — the five emails are already written in the book, chapter 22.
- **Playtest lead** — hired after M3, when the night can be played end to end.
- **Technical writer** — the book is current; hired again when the build and the book disagree.
