# The org chart

Every department the company has, and the roles in it. A project activates only the roles it needs;
the rest stay on the bench.

Generated from the role files by `tools/org.py`. Do not edit by hand: run
`python3 tools/org.py` after adding, renaming or retiring a role.

## Leadership and management

| Role | File | What it owns |
|---|---|---|
| Chief Executive Officer | [`agents/leadership/ceo/SKILL.md`](agents/leadership/ceo/SKILL.md) | The project charter and its non-goals. |
| Chief Technology Officer | [`agents/leadership/cto/SKILL.md`](agents/leadership/cto/SKILL.md) | The stack choice and the reason for it. |
| Producer | [`agents/leadership/producer/SKILL.md`](agents/leadership/producer/SKILL.md) | The task list and the order of work. |
| Technical Lead | [`agents/leadership/tech-lead/SKILL.md`](agents/leadership/tech-lead/SKILL.md) | The file-level task list for engineers. |

## Design

| Role | File | What it owns |
|---|---|---|
| Game Designer | [`agents/design/game-designer/SKILL.md`](agents/design/game-designer/SKILL.md) | The core loop and its states. |
| Narrative Designer | [`agents/design/narrative-designer/SKILL.md`](agents/design/narrative-designer/SKILL.md) | The story and the order it is revealed in. |
| Level Designer | [`agents/design/level-designer/SKILL.md`](agents/design/level-designer/SKILL.md) | The layout files: the string map and the waypoint list. |
| Researcher | [`agents/design/researcher/SKILL.md`](agents/design/researcher/SKILL.md) | The reference list: the games, films and places worth studying, and what to take from each. |
| Product Designer | [`agents/design/product-designer/SKILL.md`](agents/design/product-designer/SKILL.md) | The user flow for each task: the steps, the screens, the way back. |
| Motion Designer | [`agents/design/motion-designer/SKILL.md`](agents/design/motion-designer/SKILL.md) | The motion vocabulary: two or three springs, named for what they do (react, glide, settle). |
| UX Researcher | [`agents/design/ux-researcher/SKILL.md`](agents/design/ux-researcher/SKILL.md) | The information architecture: where every feature lives, and the reason it is there. |

## Engineering

| Role | File | What it owns |
|---|---|---|
| Gameplay Engineer | [`agents/engineering/gameplay-engineer/SKILL.md`](agents/engineering/gameplay-engineer/SKILL.md) | The gameplay modules and their unit tests. |
| Engine Programmer | [`agents/engineering/engine-programmer/SKILL.md`](agents/engineering/engine-programmer/SKILL.md) | The renderer settings and the order of the post-processing chain. |
| UI Engineer | [`agents/engineering/ui-engineer/SKILL.md`](agents/engineering/ui-engineer/SKILL.md) | The HUD and every screen: title, pause, end, panel. |
| Tools Engineer | [`agents/engineering/tools-engineer/SKILL.md`](agents/engineering/tools-engineer/SKILL.md) | The build and asset scripts. |
| DevOps Engineer | [`agents/engineering/devops-engineer/SKILL.md`](agents/engineering/devops-engineer/SKILL.md) | The CI workflow: tests, build, deploy. |
| Backend Engineer | [`agents/engineering/backend-engineer/SKILL.md`](agents/engineering/backend-engineer/SKILL.md) | The API endpoints and their input validation. |
| Frontend Engineer | [`agents/engineering/frontend-engineer/SKILL.md`](agents/engineering/frontend-engineer/SKILL.md) | The pages and components, and the routes between them. |
| Mobile Engineer | [`agents/engineering/mobile-engineer/SKILL.md`](agents/engineering/mobile-engineer/SKILL.md) | The app's screens and navigation, in Kotlin and Jetpack Compose unless the charter says otherwise. |

## Art

| Role | File | What it owns |
|---|---|---|
| Art Director | [`agents/art/art-director/SKILL.md`](agents/art/art-director/SKILL.md) | The palette and the material list. |
| Environment Artist | [`agents/art/environment-artist/SKILL.md`](agents/art/environment-artist/SKILL.md) | The prop kit and its dimensions. |
| Technical Artist | [`agents/art/technical-artist/SKILL.md`](agents/art/technical-artist/SKILL.md) | The texture generator and the bake pass. |
| VFX Artist | [`agents/art/vfx-artist/SKILL.md`](agents/art/vfx-artist/SKILL.md) | The effect list and each effect's trigger. |

## Audio

| Role | File | What it owns |
|---|---|---|
| Audio Designer | [`agents/audio/audio-designer/SKILL.md`](agents/audio/audio-designer/SKILL.md) | The sound list: recipe, length, role. |

## Quality

| Role | File | What it owns |
|---|---|---|
| QA Engineer | [`agents/quality/qa-engineer/SKILL.md`](agents/quality/qa-engineer/SKILL.md) | The test suite and the regression list. |
| Playtest Lead | [`agents/quality/playtest-lead/SKILL.md`](agents/quality/playtest-lead/SKILL.md) | The playtest script and the scorecard. |
| Accessibility Reviewer | [`agents/quality/accessibility-reviewer/SKILL.md`](agents/quality/accessibility-reviewer/SKILL.md) | The accessibility audit of the built game. |
| Security Reviewer | [`agents/quality/security-reviewer/SKILL.md`](agents/quality/security-reviewer/SKILL.md) | The security review of a release or a change: auth, access rules, input, secrets, dependencies. |

## Writing

| Role | File | What it owns |
|---|---|---|
| Technical Writer | [`agents/writing/technical-writer/SKILL.md`](agents/writing/technical-writer/SKILL.md) | The design documents and their consistency. |
| UX Writer | [`agents/writing/ux-writer/SKILL.md`](agents/writing/ux-writer/SKILL.md) | Every string the user reads: titles, buttons, errors, empty states, permission reasons. |

## Adding a department or a role

See [docs/hiring.md](docs/hiring.md). A role is one folder with one `SKILL.md`; nothing else in the
company has to change for it to exist. Then run `python3 tools/org.py` to update this chart.
