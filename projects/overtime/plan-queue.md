# Overtime — plan queue (the end-to-end loop)

This file drives the work, the same way `portfolio-3d/docs/plan-queue.md` drives that repo.
A scheduled run reads it, takes the **first unchecked item**, does it with sub-agents, ticks
the box, commits and pushes.

The rulebook is `agent-company/docs/plan-queue.md`; the queue is checked and moved by
`tools/queue.py` from that repo (`--next`, `--claim`, `--run-check`, `--done`, `--fail`).

## The loop runs on completion

The queue is chained, not ticked on a clock: **when a sub-agent's result arrives, the same
turn verifies it, merges it, ticks the box and starts the next item immediately** — no
waiting for the next schedule.

The scheduled task is a watchdog, not the driver. It fires every two hours and only does
something when the chain has stalled (a result never arrived, an agent failed, a run was
cut short): it takes the first unchecked item and restarts the chain from there. If the
chain is healthy it says so in one line and stops.

## How an item is done

1. The repo is `PrathameshKulkarni2k4/overtime`, branch `main`. Every item lands on `main`
   (the Pages deploy runs on push: `.github/workflows/deploy.yml` runs `npm test` then
   `npm run build`).
2. Hand the item to one to three background sub-agents, one owner per file. Every brief says:
   unzip the repo, **commit and push early**, commit after every passing step, never end
   with uncommitted work.
3. Verify: `npm run build`, then the suite. **The suite is run in batches** — the sandbox
   has a 1.6 GB limit and one process over ~16 files aborts with a V8 heap error:
   `NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism <files>`
4. Tick the box here, commit, push, report one line: what was done, what is next.

Acceptance for every item: it builds, the suite passes, and the change can be seen in the
game (a screenshot or a measured number — never "it looks fine").

## The build environment (read this first)

- Node 20 in the sandbox, Node 22 in CI. Check locally: `npm run build`, then the suite.
- **The suite is run in batches** — the sandbox has a 1.6 GB limit and one process over ~16 files
  aborts with a V8 heap error:
  `NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism <files>`
- The deploy: `.github/workflows/deploy.yml` (`npm test` then `npm run build`);
  `gh run list -R PrathameshKulkarni2k4/overtime --limit 1`.
- The GitHub app cannot create repos, enable Pages or re-run a workflow (403) — a new push
  re-triggers the deploy.
- The sandbox cannot fetch `*.github.io`: check the live site with the browser tools.
- A foreground command runs for at most 300 seconds.

## The rules every item keeps

- The story bible (`docs/story/twists.md`) and the roadmap (`docs/ROADMAP.md`) are the plan;
  an item may not contradict them.
- Nothing moves the numbers the game depends on: the lift panel stays where E is held, the
  printer and terminal stay on their cells, the task object stays inside one cell, the patrol
  corridor, spawn, lift, task and hides stay reachable.
- Budget: under 120 draw calls and about 20k triangles a floor; the frame budget is 16.6 ms.
- One string table (`src/ui/strings.js`); no hardcoded text in the UI.

---

## Code work — the queue

- [x] **Q1 Fix the five `regressions.mjs` failures** — done: 40 passed, 0 failed, 3 noted. There were six, not five, and none was a live bug: BUG-03 and BUG-04 were already fixed, and the checks had been written the wrong way up (they asserted the bug was still present). All six rewritten to assert the rule, each mutation-proved. `scripts/qa/regressions.mjs`, `tests/qa-regressions.test.js`.

- [x] **Q2 Key rebinding** — done: `src/ui/Bindings.js` (the table, defaults from CONFIG, storage, swap on conflict), `src/ui/ControlsPanel.js` (the screen, off the pause card — the ten-option table is untouched), `Input.js` reads the bound codes, `Tab` and the interact/hide pair follow the rebind. 110 new tests.

- [x] **Q3 Gamepad support** — done: `src/core/Gamepad.js`, a pure reader of the Gamepad API (standard layout, radial dead zone 0.2), merged into `Input` as a third device beside the keyboard and the touch layer. Left stick moves, right stick looks, A interact, B crouch, X torch, Start pause; no pad = unchanged. 31 new tests.

- [x] **Q4 Subtitles to 13 of 13** — done: all 13 recipes carry a `subtitleKey` into `src/ui/strings.js` (13 `sub.*` keys + 3 footstep variants), `subtitleText()` resolves through the string table, the quiet-cue rule still holds, and the call sites were already all present. 19 new tests (`tests/audio-subtitles.test.js`).

- [x] **Q5 A local speedrun timer and a reduce-motion mode** — done: `NightTimer` in `src/systems/Clock.js` (wall-clock from startNight to endNight), the ending shows "Night time 12:34, Best 11:02" (best in localStorage, corrupt reads as no best); a new `reduceMotion` checkbox turns off the caught cut and the respawn fade together. The option table is now eleven — the ten-option pin was updated with the reason. 53 tests.

- [x] **Q6 The Manager off his patrol** — done: a greedy side-step in `src/entities/ManagerStep.js` for CHASE and INVESTIGATE only (PATROL is unchanged): when a furniture cell blocks the straight step he takes the free perpendicular side and holds it for 0.75 s, so he no longer sticks dead on a desk. Walls still stop him as before; multi-cell clusters (the floor-1 reception desk) still need a real path — a separate item if it matters. 15 tests.

- [x] **Q7 The note card on a phone** — done: the overlap was landscape-only (#note met #touch-torch by 4 × 49 px at 740 × 360). A new landscape rule anchors the card left and caps its width to clear the 172 px button cluster; measured clear at 740 × 360, 667 × 375, 844 × 390 and 568 × 320, portrait unchanged. 10 tests + a mobile.mjs check.

- [x] **Q8 A second night — the five layouts** — done: a hospital wing, "The Annexe" — Triage, Ward, Theatre, Pharmacy, Records. Five 16 × 24 maps in `src/world/layouts/night2/` with their own dressing, a NIGHT_2 export, and 28 validator tests (reachability with prop collision, lamps off walls, patrol corridor clear, 6–8 waypoints, 3–5 hides, 62–66 draw calls a floor). `World.js` now resolves a night-2 map through FLOORS_NIGHT_2; night 1's FLOORS stays keys 1–5.

- [x] **Q9 A second night — the task chain and the email script** — done: the Annexe's five tasks (triage desk, drug trolley, theatre table, dispensary counter, records shelf) in a new order reusing the same five interaction types; eight new emails in the same dry voice; a night picker at the title (own localStorage key, default night 1); the Manager waits at a lift once per night on night 2; the guide card is per night. 99 new tests. `Lift.shaftPosition` is still night-1's floors — a small follow-up.

- [x] **Q21 The browser smoke script is stale** — done: green against v1.0.0 — 27 passed, 0 failed, 10 noted. It closes the how-to-play card, starts the night with Enter, waits on the clock, and reads the build stamp from package.json. `scripts/qa/smoke.mjs`.

- [!] **Q10 The leaderboard and the daily seed** — blocked: the owner — it needs the owner's Supabase project (a table, a submit on the ending screen, a top-20 list; offline play still works and submits nothing)
      The queue skips it and asks before
      building.


## The office tension — make it feel like a corporate building after hours

The owner's words: "i want to feel like i am in corporate office when playing. i want to
have that type of tension also there." These items are the difference between a level that
looks like an office and a night that feels like one: the hum, the lights, the small sounds
of a building that has emptied out, and the things in it that should not be doing anything
at this hour.

- [x] **Q11 The fluorescent lights** — done: every ceiling panel has its own state (lit → flickering → dead) and its own flicker phase; a seeded shutdown schedule kills them one at a time (floor 1: two deaths ≈ 23:18 and ≈ 07:07) and the room's ambient level steps down 0.9 → 0.53 → 0.19 with them. A dead panel's light is 0, its diffuser instance colour is black and its light shaft goes dark. The buzz is a positional loop keyed on the nearest lit panel in bands (2 / 2.8 / 4 m) and stops when it dies. 30 tests. `src/systems/Lighting.js`, `src/vfx/lightShaft.js`, `src/config.js` (`shutdown`, `buzz`).

- [x] **Q12 The building's night sounds** — done: five new synthesised recipes — `hvac_hum`, `rain_glass`, `printer_far`, `door_far`, `lift_ding_far` — on their own `night` bus (−26 dB, under the Manager's footstep at any distance). Timers in night seconds: printer 41 s, rain 47 s for a 14 s spell, door 53 s, far ding 67 s; the HVAC loops from the start. The power drop (first panel death) stops the bed and the HVAC for 0.9 s. All positional, all captioned, and they wait rather than talk over a footstep or a lift you are standing at. 33 new tests. `src/audio/voices.js`, `src/audio/recipes.js`, `src/core/Game.js` (`NIGHT_CUE_TIMERS`).

- [x] **Q13 The camera that follows you** — done: four ceiling domes a floor (flange + skirt + lens ball + barrel + LED, 148 tris each, two InstancedMeshes = 2 draw calls). Every head eases onto the player's eye (yaw + pitch clamped to ±1.2 rad) and the LED is red while `manager.floor === floorNumber`, amber when it is not. No collision, no noise, no Manager contact. +2 draw calls and +592 triangles a floor (69 / 16.4k at most). 14 tests.

- [x] **Q14 Open-plan cubicles** — done: a fabric partition screen (60 tris) in `Kit.js`, one InstancedMesh a floor (1 draw call), 3–4 placed per floor on both buildings and refused on any reserved cell, the patrol corridor or an escalated loop leg. They are solid cells, and `Manager.canSee` now runs a grid DDA: the partition and only the partition blocks his sight (furniture stays see-through). 29 new tests; the dressing draw-call pin moved 70 → 71.

- [x] **Q15 The inbox is the tension** — done: a new `new_mail` recipe (interface bus, −12 dB, 0.18 s, caption `sub.new_mail`) plays from `Game.deliverEmail` on every task-chain arrival; an `#unread` counter in the HUD top strip rises on arrival and clears when the panel is held open; the sender line was already on the panel and is now pinned by tests; `#deadline` beside the clock reads the real night clock (endMinutes − minutes, clamped at 0, "to 9:00 am, N min") so it stops when the night is paused. 21 new tests (`tests/ui-inbox.test.js`); 1505 tests. The sound count pins moved 18 → 19.

- [x] **Q16 The lift as a set piece** — done: the counter is derived from the ride clock (`Lift.counterFloor` / `floorsPassed`, a `floorTick` per boundary) and shown in the HUD (`#lift-counter`, `hud.lift.counter`) and on the door panel; `CONFIG.lift.doorHoldSeconds` = 0.8 adds a `DOORS_SHUT` state after the doors open (the car stays parked via `isParkedAt`); `src/vfx/liftLight.js` flickers the car's light once per floor, seeded; the ding plays at the departure floor's shaft (`shaftPosition` now takes the night's own floor table). `secondsPerFloor` is still 4. 34 new tests (`tests/lift-setpiece.test.js`).

- [x] **Q17 The building's own paperwork** — done: every desk monitor already in the dressing now shows a session line from `src/ui/strings.js` (`screen.session.*`), one canvas atlas and one `InstancedMesh` a floor (1 draw call, per-instance UV via `aPanel`); a badge reader by the lift beeps through a new `badge_beep` recipe at the reader's own position (`src/world/BadgeReader.js`, edge-triggered + 3 s cooldown, 2.2 m radius); a noticeboard with the building's five rules, one draw call. 3–7 monitors a floor on both nights. +3 draw calls a floor (pin 71 → 74 in node). 39 new tests (`tests/paperwork-q17.test.js`); sound count pins 19 → 20.

- [x] **Q18 The first minute** — done: the title fades while the camera eases from 2.6 m up and 2.4 m behind the eye down into the seat over 1.8 s (cubic ease, following the live eye pose). The clock is held at 8:14 pm through the move; on the landing frame it starts, the first email arrives (chime + badge) and the first panel is armed to die ~11 s later. Any movement key skips it; reduce-motion makes it a cut. 35 tests. `src/vfx/openMove.js`, `src/systems/Lighting.js` (`planFirstPanel`).

- [x] **Q19 Save and resume a night** — done: `src/systems/NightSave.js` writes one object under `overtime.save.v1` (night, floor, task id, filed count, keycard, clock minutes, flags, notes read, remember count, run seconds) from six triggers — never per frame. A "Continue — floor N" line on the title resumes it (task chain, keycard, clock, flags, notes, run timer, at the floor's lift); a fresh start clears it; the ending deletes it. Corrupt, missing or wrong-version reads as no save. 36 new tests.

- [x] **Q20 The night's record** — done: `src/systems/NightRecord.js` counts what the run did — fields filed, times caught, minutes lost (the caught penalty, clamped by 9:00 am), the loudest thing you did with its cause (sprint, phone, printer, lift, reply…) — and the ending screen shows five rows under the card. Untouched counters read their honest zeros. 48 new tests.


## Queue 2 — the seams, the look, the next act

Queue 1 (Q1–Q21) closed on 2027-01-02: 20 items ticked, 1697 tests, live. This is the next
round. It runs the same way — chained on completion, first unchecked item first, the two-hour
watchdog as a safety net.

The order is deliberate: **first the seams Queue 1 left behind** (each one is a known gap a
worker named in a report, not a guess), **then Queue 3, the hooks** (inserted right after
Part 1 — a building that looks better is still a chore if nothing pays you for the night),
**then the look of the second building**, **then the next act** (a third night and the
rearrangement made felt), **then performance and access**. New content only after the seams
are closed.

### Part 1 — the seams Queue 1 left (small, each one a test)

- [x] **R1 The shaft ding on the second night** — done: the bug was narrower than the row said — Lift already took a floor table and `loadFloor` passed it; only the boot construction (`new Lift(...)` in Game) had no table, so a night-2 boot dinged night 1's lift cell (23, 15) instead of the Annexe's (7, 5). One line after the construction hands it `this.floors()`. 19 new tests (`tests/lift-night2.test.js`).

- [x] **R2 The Annexe's own notes** — done: five new night-2 notes, not gating. Gating would fail the acceptance ("night-2 note text names the Annexe"), drop the five-beat chain and leave `flags.readRecord` (Ending D's only way in) unset on the Annexe. Seven new strings under `note.night2.` — `triage` (floor 1), `trolley` / `trolley.back` / `trolley.again` (floor 2), `theatre` (floor 3), `dispensary` (floor 4), `records` (floor 5) — each names the Annexe, same voice, same card limits. `createNoteSystem` takes `nightId` and picks `NOTE_KEYS_NIGHT_2`; night 1's strings are untouched. The Annexe's floor-1 notice also had to move to the triage desk (the office's `receptionCell` is a wall on that map, so the note was unreachable). 15 new tests (`tests/night2-notes.test.js`).

- [x] **R3 A badge beep of its own** — done: `badge_beep` recipe (two 1.9 kHz square blips, 90 ms apart) with its own voice, `sub.badge_beep` = "a badge reader beeps", and a pilot light that blinks on the beep (`src/world/BadgeReader.js`, 17 tests). Ticked after the chain stalled mid-item — the work was pushed, the box was not.

- [x] **R4 The arrow out of the opening move** — done: `guideVisible` now returns false while `game.opening` is true, and the update loop asks again after the move steps so the arrow is back on the landing frame. A skipped move and a reduce-motion cut both count as ended. One pinned line in tests/guide.test.js re-pinned with the reason. 17 new tests.

- [x] **R5 The record across a resume** — done: the save gains one field, `record` (caught, minutesLost, peakNoise, loudest), read defensively — a v1 save with no record still reads whole, and out-of-range values are clamped. Version stays 1 (a bump would throw away every save on a device). A continued night's ending now shows the whole night. 15 tests.

- [x] **R6 Silence on pause** — done: `Sound.setPaused(on)` fades the ambient bed, the HVAC and the rain to zero on their own gain nodes (ducked, not stopped, so a loop resumes mid-cycle) and restores each to exactly its prior level. One call in `hud.onPause` and one in `hud.onResume`, so Esc, Start and the touch button all get it. Footsteps and one-shots untouched. 22 new tests.

- [x] **R7 The Manager round a cluster** — done: when the straight step and the greedy side-step both fail he plans a 4-connected BFS (`src/entities/ManagerPath.js`, cap 48 cells, one search per 0.35 s) and walks the first step. Measured: (8,6)→(12,6) was never caught (stuck 4.31 m away in a corner), now caught in 8.83 s after 36 expansions. A wall still stops him (the search only plans around furniture). `CONFIG.manager` gained `sideStepSeconds`, `pathBudgetCells`, `pathReplanSeconds`. 25 tests.

- [x] **R8 Walls occlude his sight** — done: the same grid DDA that handles the partitions now stops at a `#` cell (proved first: (5,4)→(9,4) on floor 1 saw through the wall at (7,4)). Walls take 14.3 % of his cone on night 1 and 19.3 % on night 2; the chase ends the frame a wall comes between (he still finds you by ear inside 6 m). The R7 desk chase now breaks at the wall pillar — its four catch pins rewritten with the reason. 14 new tests.


## Queue 3 — the hooks (why anyone plays a second night)

The owner's words: "what we are doing feels more like a boring work — who will do it. we have
to add some new interesting things there. why would one play the game." The research is
consistent: a game hooks people when it runs a tight loop — you act, you get feedback, you
get a reward, a new possibility opens — and when the reward is not the same every time.

This queue sits between Queue 2's seams and its look pass on purpose: a building that looks
better is still a chore if nothing pays you for the night. These are the items that make the
night worth playing twice.

- [x] **S1 Pay off every field filed** — done: filing a task now changes the building on the same frame. Lights step down 0.06 per filed field to a 0.70 floor (`CONFIG.lighting.filing`, `Lighting.setFiledFields`, applied to lamps, panel glow and room light, re-applied on resume); a new email lands through `deliverEmail(filedEmailKey(n))` with 15 strings in `src/ui/strings.js`; the Manager takes a 12 s filed shift — patrol speed ×1.05–1.25 and hearing +0.6–2.4 m (`CONFIG.manager.filing`, `Manager.startFiledShift`, `NoiseField.heardAt` bonus) — and leaves it. Chase/investigate speeds, route and corridor untouched. 12 tests in `tests/filing-payoff-s1.test.js`.

- [x] **S2 Something random in the desks** — done: `src/systems/DrawerLoot.js` (pure, on `hash2i`): `runSeed({night, run})`, `drawerIndex(floor, ordinal)`, `drawerLoot(seed, index)` — battery 40 / keycard 20 / note 30 / phone 10. `Game.drawerSeed` per run (re-derived on save restore and night change), one drawer interactable per desk/filing-cabinet placement clear of the task, lift, note and printer cells (7 on floor 1, no new prop); `openDrawer()` gives the battery (+1 torch spare), the keycard (+1 level, capped), the note card, or rings the phone through `ringPhoneAt` — `noise.emit(18, x, z)` and `noteNoise(18, 'phone')`, the scripted phone's own path. 4 `loot.*` keys in the one string table; 18 tests in `tests/drawer-loot-s2.test.js`.

- [x] **S3 A grade and a best time** — done: pure `gradeNight(record, runSeconds, thresholds)` in `src/systems/NightRecord.js`, thresholds in `CONFIG.grade` — time S <9:00 / A ≥9:00 / B ≥12:00 / C ≥16:00, caught S 0 / A 1 / B 2–3 / C ≥4, noise S <8 m / A ≥8 / B ≥14 / C ≥18 (the game's own noise radii); the night's grade is the worst of the three. The ending shows "Grade {grade}" from the one string table; the best time is now kept per night under the same `overtime.bestTime.v1` key (a pre-S3 store reads as night 1's), and the title shows one "Night n best m:ss" line per night, hidden when there is no best. 40 tests in `tests/grade-s3.test.js`.

- [x] **S4 The threat must climb** — done: after the third filed field `Game.applyFilingPayoff` calls `Manager.startHunt(30, filed)` — a new `hunt` state: target is the player's position, patrol waypoint index frozen, speed the existing investigate 2.2, side-step and path as before; he leaves it when the 30 s timer runs out, when he is no longer on the floor he was hunting, when the player is on another floor, and when the night ends or another is picked (`shouldHunt(filed)` = filed ≥ 3, so fields 1 and 2 are unchanged). The building locks at 8:50 (`CONFIG.clock.lockLeadMinutes` 10 → `Clock.locked`, `Lift.setLocked` makes the lift's call button refuse — no ride, no ding, no noise). HUD words from the one string table; 21 tests in `tests/escalation-s4.test.js`.

- [x] **S5 A risk you choose to take** — done: `CONFIG.lift.beat` {chance 0.3, seconds 2.5, afterFraction 0.5} — one roll per ride in `Lift.press()`, the car stalls mid-shaft for 2.5 s (floor counter holds, doors shut, ride = 8 s + 2.5 s), ends on its own and always arrives; the 8:50 lock still wins. The phone ring (S2's `ringPhoneAt`) offers a `phone-answer` interactable only while it rings and only clear of the job cells; answering emits 18 m into `NoiseField` at the desk (`noteNoise(18,'phone')`) and the switchboard says which floor the Manager is on (`cue.phone.answer`); ignoring it fades in 3 s at no cost. 5 keys in the one string table; 30 tests in `tests/risk-s5.test.js`.

- [x] **S6 A mystery that pulls** — done: the night-1 opening (printer) mail gains one wrong line — "The paper stock is on floor 6." (the building has five); a new earlier-person note (`note.before`, "I filed four and went home. / I was still here on Monday.") on the reception desk's own cell, read once through the existing note card, office floor 1 only, no flag an ending reads; the title shows "The building remembers {n} nights" from `Remember.js` (`title.remember.one/.many`), hidden at count 0. 24 tests in `tests/mystery-s6.test.js`.

- [x] **S7 Juice on every action** — done: four effects in the vfx registry (EFFECT_LIST now 15 rows): `stampThud` on `fileTask()` (dip 0.022 m, shiver 6 mm @22 Hz, 0.3 s), `printerSheet` on the printer interact (a page 0.21×0.297 m slides 0.09 m and sags, 0.5 s), `sprintDust` on a sprinting footstep (12 points, 0.24 m reach, 0.4 s, reuses dustMotes' look), `liftShudder` (the two existing door leaves bump 9 mm @30 Hz in the last 0.3 s of the close — no draw call, no triangle). Measured delta +3 draw calls, +4 triangles, +12 points, and only while they run; all four are in `MOTION_VFX` and go through `triggerVfx`, so reduceMotion turns them off. 21 tests in `tests/juice-s7.test.js`.

- [x] **S8 The graphics pass** — done: a contact shadow under the Manager (one unlit quad, 2 triangles, +1 draw call, parented to his group); dust in the torch beam (`buildBeamDust` in dustMotes.js, 56 points inside the beam cone, parented to the beam, +1 draw call while the torch is on, off under reduceMotion); a little bloom on the lit panels (`CONFIG.render.bloom.panelGain` 1.25 lifts the diffuser's luminance 0.795 → 0.994 over the 0.8 threshold, 0/0); fabric texture on the cubicle screens (a woven `fabric` sampler + the palette's twelfth material, vertex-coloured, 60 tris / 1 call unchanged). World.stats() floors 1–5 unchanged (72/72/72/68/72 calls); one frame on floor 1 90 calls, ~16.6k triangles. No frame was rendered (no WebGL in the sandbox) — the checks are the measured numbers. 18 tests in `tests/graphics-s8.test.js`.


## Queue 4 — the horror pass (the look, the dark and the feel)

The owner's words: "make the graphics feel more horror and fun ... improving the graphics of the
game is my more focus."

Eight items, one read each. Every one is measured with a number or a named property (the sandbox
has no WebGL, so a frame is never claimed), every one obeys reduceMotion, and every one stays
inside the budget: under 120 draw calls and about 20k triangles a floor, 16.6 ms a frame.

- [x] **G1 A pool of light under every lamp** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/pool-light-g1.test.js tests/lighting-q11.test.js` · files: src/world/World.js, src/systems/Lighting.js, src/vfx/lightShaft.js, tests/pool-light-g1.test.js · done: tests 48/48 (check), suite 95/95, build ok · commit: 954bb41
      every ceiling lamp throws a pool of light on the floor and a soft wash up the walls, one
      instanced mesh for the whole floor (one draw call), sized from the lamp's own height and
      cone. A dead panel's pool is dark and a lit one's follows the lamp's own intensity, so the
      dark between the lamps reads. Test the pool's radius and its brightness at lit, flickering
      and dead, and that the floor gains no more than one draw call.

- [x] **G2 Noise you can see** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/noise-visible-g2.test.js tests/noise.test.js` · files: src/vfx/noiseRipple.js, src/player/NoiseField.js, src/core/Game.js, tests/noise-visible-g2.test.js · done: tests 29/29 (check), suite 96/96, build ok · commit: 40942b6
      the noise you make draws on the floor: a ring at the source whose radius is the radius that
      was emitted (the ripple that already exists), and, while he is in hearing, a faint red arc
      at his hearing edge — the mechanic learned by looking. Nothing is drawn while you are
      quiet, it obeys reduceMotion, and the ring is one draw call while it lives.

- [x] **G3 The Manager reads in the dark** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/manager-dark-g3.test.js tests/manager-model.test.js` · files: src/entities/ManagerModel.js, src/entities/Manager.js, src/art/materials.js, tests/manager-dark-g3.test.js · done: tests 31/31 (check), suite 97/97, build ok · commit: dc52f88
      his silhouette reads before his face: a red rim on the edges of the coat and two eye
      glints, both driven by how close he is and brighter in the hunt state (S4). Measured
      emissive values at 0 and at 1, no new draw call (his own material), and no flicker under
      reduceMotion.

- [x] **G4 The frame goes loud with you** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/loud-frame-g4.test.js tests/render.test.js` · files: src/render/post.js, src/config.js, src/core/Game.js, tests/loud-frame-g4.test.js · done: tests 69/69 (check), suite 98/98, build ok · commit: 7ac8dde
      the film pass follows your own noise: grain and vignette rise with the noise field and
      settle back, and a noise ripple gives one frame's jolt. The amounts live in CONFIG and are
      measured at 0 and at the loudest noise; reduceMotion pins the frame at its base.

- [x] **G5 The night gets colder** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/cold-night-g5.test.js tests/fog-config.test.js` · files: src/render/shaders.js, src/render/post.js, src/vfx/fog.js, src/config.js, tests/cold-night-g5.test.js · done: tests 36/36 (check), suite 99/99, build ok · commit: 35a093c
      the colour grade steps through the night: sodium-warm at 8:14 pm to a cold blue-grey by
      9:00 am, with the fog thickening under it. Three clock points asserted (start, middle,
      end); the grade stays on in every preset, and the low preset keeps its one multiply.

- [x] **G6 One living thing in every room** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/living-room-g6.test.js tests/vfx.test.js` · files: src/world/World.js, src/vfx/index.js, src/vfx/defaults.js, src/vfx/livingRoom.js, tests/living-room-g6.test.js · done: tests 46/46 (check), suite 100/100, build ok · commit: cd6a8cb
      the design book's own line: a single animated element per room — a blinking LED, a swinging
      lamp, a slowly closing door, a monitor's cursor, a ticking clock. A test names the one thing
      in each room of floors 1 to 5 and the night-2 layouts; no new geometry (the room's own
      meshes move), and off under reduceMotion.

- [x] **G7 The caught cut** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/caught-cut-g7.test.js tests/endings.test.js` · files: src/systems/Endings.js, src/vfx/overlays.js, src/config.js, src/ui/strings.js, tests/caught-cut-g7.test.js · done: tests 37/37 (check), suite 101/101, build ok · commit: a73646d
      the horror beat when he catches you: the camera snaps to him, one flash frame of his face,
      the sound cut, then the caught screen — 0.4 s in all, the length and the frames in CONFIG.
      reduceMotion goes straight to the caught screen, and the caught lines are unchanged word
      for word.

- [x] **G8 The camera breathes** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/camera-breath-g8.test.js tests/torch.test.js` · files: src/player/Player.js, src/core/Game.js, src/config.js, tests/camera-breath-g8.test.js · done: tests 34/34 (check), suite 102/102, build ok · commit: bf4bf8f
      a small FOV kick at a sprint, a walk bob, a shake on the lift stall (S5) and a tremble
      while he hunts (S4) — each a number in CONFIG, each measured, all off under reduceMotion.

### Part 2 — the second building's look

- [x] **R9 The Annexe's prop kit** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/props.test.js tests/dressing.test.js` · files: src/world/Kit.js, src/world/Props.js, tests/props.test.js · done: tests 49/49 (check), suite 102/102, build ok · commit: e53fdaf
      beds, a drug trolley, a gurney, an IV stand, a ward curtain: five or six cheap props in `Kit.js` (one instanced mesh each), used by the night-2 dressing. Today the ward is dressed with office furniture.

- [ ] **R10 The office's small things** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/props.test.js tests/office-look.test.js` · files: src/world/Kit.js, src/world/Props.js, tests/props.test.js
      a water cooler, a vending machine, a wall clock that shows the game clock, a plant, a copier. Props that make floors 1–5 read as lived-in.

- [ ] **R11 The ceiling at both ends of the night** — check: manual: a frame at 8:14 pm and one at 8:50 am — the panels dead, the ambient step tuned · files: src/render/, src/world/World.js
      the grid and the light panels are the strongest read in the game. Look at a frame at 8:14 pm and one at 8:50 am (dead panels, the stepped ambient) and tune the step if the room goes flat.


### Part 3 — the next act

- [ ] **R12 The third night** — check: manual: the third night plays from the title to an ending; its eight emails read · files: src/world/layouts/, src/systems/, src/ui/strings.js
      pick the third building (a lab? a warehouse?), five floors, its own task chain and eight emails, its own Manager variant, its own guide card.

- [ ] **R13 The building rearranges, for real** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/rearrange.test.js tests/rearrange-live.test.js` · files: src/world/Rearrange.js, src/world/RearrangeGuard.js, src/world/World.js
      the hook the game is named for: rooms move while you are away (`RearrangeGuard` exists). Make it felt: a wall that is not where it was, a door that is now a wall, a corridor that loops. Say what changed in the HUD.

- [ ] **R14 The run card** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/endings.test.js` · files: src/systems/Endings.js, src/ui/Hud.js
      a shareable summary of the night (the record + the ending) as text to the clipboard, with a button on the ending screen.


### Part 4 — performance and access

- [ ] **R15 Cut the draw calls again** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/render.test.js tests/graphics-s8.test.js` · files: src/render/, src/world/World.js
      floors sit at 45–47 draw calls and 16–17k triangles. Merge the shell meshes further toward a 30-call target; measure with `world.stats()`.

- [ ] **R16 The 360 px audit of the new HUD** — check: manual: the HUD at 360 x 640 and 740 x 360 — the numbers written in the report · files: src/ui/, src/styles.css
      the deadline, the inbox badge, the night line and the record rows at 360 × 640 and 740 × 360, measured with the DOM harness, with the numbers written down.

- [ ] **R17 The reduce-motion sweep** — check: `npm run build && NODE_OPTIONS="--disable-wasm-trap-handler --max-old-space-size=1400" npx vitest run --no-file-parallelism tests/reduce-motion.test.js` · files: src/ui/, src/systems/
      every new motion obeys the switch: the opening move, the lift flicker, the panel flicker, the CCTV turn.


## Blocked on the owner

- [!] **B1 Measure 60 fps on a real GPU** — blocked: the owner — this item needs the owner's hands
      open the live link with `?bench=10`, press Enter, wait 10 s, press Esc, paste the line into `RELEASE.md`.

- [!] **B2 A real phone playtest** — blocked: the owner — this item needs the owner's hands
      one iOS and one Android device, the checklist in `docs/qa/v101-report.md`.

- [!] **B3 One full night, played by hand** — blocked: the owner — this item needs the owner's hands
      a written log of the night, every blocker fixed.
