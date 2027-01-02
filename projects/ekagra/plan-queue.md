# Ekagra — plan queue (the end-to-end loop)

This file drives the work, the same way `overtime/docs/plan-queue.md` and
`portfolio-3d/docs/plan-queue.md` drive those repos. A scheduled run reads it, takes the
**first unchecked item**, does it with sub-agents, ticks the box, commits and pushes.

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

1. The repo is `PrathameshKulkarni2k4/ekagra`, branch `main`. Every item lands on `main`,
   as every phase so far has — the queue is the review gate, CI is the check.
2. Hand the item to one or two background sub-agents, one owner per file. Every brief says:
   unzip the repo, **commit and push early**, commit after every passing step, never end
   with uncommitted work.
3. Verify: `.agent/verify.sh` (unit tests + lint). On push, CI runs
   `:app:testDebugUnitTest` and `:app:assembleDebug` and publishes a GitHub Release
   `build-NN-vX.Y.Z`. **The agent cannot read Actions (403) — a new Release appearing is
   the green signal.** No release within about ten minutes means the run failed.
4. Tick the box here, commit, push, report one line: what was done, what is next.

## The build environment (read this first)

The sandbox starts empty every time. There is no Android SDK and no Gradle.

- `sdkmanager` **cannot** fetch its manifest through the proxy ("Failed to download any
  source lists"). Install the SDK by downloading the zips directly:
  - JDK 17 — `https://github.com/adoptium/temurin17-binaries/releases/download/jdk-17.0.13%2B11/OpenJDK17U-jdk_x64_linux_hotspot_17.0.13_11.tar.gz`
  - platform — `https://dl.google.com/android/repository/platform-37.1_r01.zip` (extracts to
    `android-37.1/`; the app is on compileSdk 37 minor 1 since the 2027-01-02 upgrade)
  - build-tools 36.0.0 — `https://dl.google.com/android/repository/build-tools_r36_linux.zip`
    (note the underscore; it extracts to a numbered dir — rename to `36.0.0`)
  - Gradle 9.6.0 — `https://services.gradle.org/distributions/gradle-9.6.0-bin.zip`
- Toolchain since 2027-01-02: Kotlin 2.4.21, Compose BOM 2026.11.01, AGP 9.5.3 (built-in
  Kotlin — the `org.jetbrains.kotlin.android` plugin is gone), compileSdk 37 + compileSdkMinor 1.
- Put them under `/scratch/work/tools`, write `sdk.dir=/scratch/work/tools/android-sdk` to
  `local.properties` (never commit it).
- **`/tmp` is 64 MB** and fills up. Extract and build under `/scratch/work` and set
  `TMPDIR=/scratch/work/tmp`.
- **`unset JAVA_TOOL_OPTIONS`** before gradle — the env var caps memory and breaks the build.
- A working `gradle.properties` for the sandbox:
  `org.gradle.jvmargs=-Xmx1500m -XX:MaxMetaspaceSize=520m -Dfile.encoding=UTF-8`,
  `kotlin.compiler.execution.strategy=in-process`, `org.gradle.daemon=false`,
  `org.gradle.workers.max=1`.

## The rules every item keeps

- The engine in `app/src/main/java/ai/ekagra/app/engine/` is pure Kotlin with JVM tests.
  New pure logic gets a test in `app/src/test/.../engine/`.
- **Never claim a check passed that you did not run.** "not device-verified" is an honest
  and acceptable line; a confident guess is not.
- `versionCode` +1 and `versionName` on every item that ships.
- No new dependencies without saying so in the report. Glance for a widget is a new
  dependency — use `RemoteViews` instead.
- Out of scope: billing, analytics, a backend, accounts, cloud sync, a DI framework,
  instrumentation tests. See `AGENTS.md`.
- Anything touching a service, overlay, alarm, VPN, notification or permission is
  **not device-verified** until the owner says so.

---

## The queue

### Part 1 — the last gaps before it is finished

- [x] **Q1 Truth pass on the docs** — done: `phase.md` rewritten to "Phase 13 complete — v0.22.0, 208 tests", the web filter recorded as device-verified 5 Nov 2026 at 0.19.0; `AGENTS.md` header corrected and its next-step now points at this queue; `README.md` status moved off "Phase 6", the stale "not here yet" list fixed, and the false "this code has not been compiled" line replaced with the CI truth. `AGENTS.md` also now says queue items land on `main` (its "branch, never main" line is for human PRs).

- [x] **Q2 Edge-to-edge on Android 15.** — done: 23.0, once in the design system: `EkagraBackground` pads its content by `WindowInsets.safeDrawing` (status bar, gesture bar, cutout, IME) while the backdrop still bleeds behind the bars, and `MainActivity` calls `enableEdgeToEdge` with `SystemBarStyle.dark` so the icons stay light on the dark UI. The floating pill lost its own `navigationBarsPadding()` — the shell now owns it, so the pill cannot be double-padded. `BlockOverlayActivity` and `PauseActivity` pad their centred stack by `safeDrawing` too. 208 tests, unchanged; lint clean. Not device-verified.

- [x] **Q3 The app has no icon.** — done: 24.0. Adaptive icon in `res/mipmap-anydpi-v26/ic_launcher.xml` and `ic_launcher_round.xml`: background `drawable/ic_launcher_background.xml` (solid `#06090D` = `Palette.bg`), foreground `drawable/ic_launcher_foreground.xml` — a ring with a single point at its centre, `#3DDCB4`, all of it inside the 66dp safe circle — and `drawable/ic_launcher_monochrome.xml` for themed icons. `android:icon` and `android:roundIcon` set on `<application>`; no theme referenced an icon, so `themes.xml` is unchanged. No legacy PNGs: minSdk is 26, so anydpi-v26 resolves everywhere, and `aapt2 dump badging` confirms the icon at every density. **Not device-verified — nobody has looked at it on a launcher.** 208 tests, unchanged; lint clean.

- [x] **Q4 The window background is the wrong colour** — done: 24.1: `themes.xml` used `#0B0F14` in four places while `Palette.bg` is `#06090D`, so a launch flashed the wrong shade before Compose drew. All four are now `#06090D`, with a comment saying the two must match.

- [x] **Q5 The home-screen widget.** — done: 25.0. `EkagraWidgetProvider` (classic `RemoteViews`, no Glance) shows today's focus time and the streak via `WidgetMath` (reuses `StatsMath`), tapping opens the app. Registered in the manifest with `APPWIDGET_UPDATE` and `res/xml/ekagra_widget_info.xml`; refreshed on the system broadcast and when the app opens. 220 tests. Not device-verified — no widget has been placed on a real launcher.

- [x] **Q6 Allowlist mode needs a warning** — done: 25.1: the mode card already carried the "this will feel like your internet is broken" text, but a single tap still switched to allowlist. Turning it on now opens a confirmation that says what really breaks — background services, push notifications, sync — with Cancel and "Turn on allowlist" (in the danger colour). Switching back is still one tap.

- [x] **Q7 Strict mode has to be honest about what it cannot do** — done: 25.2: the "what it deliberately does not do" card now says it cannot stop you switching the accessibility service off in Android's settings — that switch belongs to the system. Blocking stops until it is back on; strict mode can see it, not prevent it.

- [x] **Q8 Screen-reader labels.** — done: 26.0: the canvas timer ring now carries a spoken sentence built by `TimerRingLabel` (e.g. "Focus timer, 12 minutes 30 seconds remaining"), every glyph-only button says what it does ("Increase daily target", "Decrease cool-down"), the four `Switch` toggles name what they toggle, the `BasicTextField`s carry labels, the day chips say "Monday, On", and the "›" chevrons name the screen they open. `WeekChartLabel` spells out the canvas bar chart. 227 tests (7 new). **Not verified with TalkBack on a device** — nothing here has been read aloud by a screen reader.


- [x] **Q9 The in-app update check.** — done: 27.0: Settings → Updates (`ui/UpdatesScreen.kt`) shows the current `BuildConfig.VERSION_NAME` / `VERSION_CODE` (so `buildConfig = true` is now on), a "Check now" button that fetches `latest.json` over `HttpURLConnection`, "Update available — <versionName>" with the notes and a Download button, a "Check on app open" toggle in DataStore (off by default, a subtle Home banner when an update exists), and an "Open" button on the releases page. The download lands in the app cache, its sha256 is compared with the feed, and only then is it handed to the system installer via a FileProvider URI (`REQUEST_INSTALL_PACKAGES`, `res/xml/update_paths.xml`, authority `ai.ekagra.app.updates`) with `canRequestPackageInstalls()` gating `ACTION_MANAGE_UNKNOWN_APP_SOURCES`. No new dependency: the feed is parsed by a small pure scanner in `engine/UpdateFeed.kt` (`org.json` is an android.jar stub on the JVM and would have made the parser untestable). Rules in `UpdateFeed` / `UpdateMath`, tested by `UpdateFeedTest` + `UpdateMathTest` (40 new); 267 tests, all passing. A failed fetch is "no update", never an error. **Not device-verified** — no real download, no real install.


- [x] **Q10 iOS-level UI: real liquid glass, and make it look good to anyone who opens it.** — done: 28.0. `ui/Glass.kt` now carries an AGSL lens `RuntimeShader` adapted from Monochrome (Apache-2.0; attribution in the file header and `docs/third-party/NOTICE-Monochrome.txt`): a `GraphicsLayer` records the page as a `GlassSource`, and every `Modifier.glass` panel samples it through `AndroidRenderEffect.createRuntimeShaderEffect` with a bevel/corner/thickness profile, three refraction indices per channel (1.45/1.50/1.55) for the chromatic fringe, a Fresnel rim and a pointer-following pull that springs back on release. The gate is API 33+ (`GlassMath.lensSupported`); on API 31–32 and 26–30 `Modifier.glass` is the same gradient wash it was in 0.22.0, unchanged. No new dependency. `ui/Design.kt` gained a real type scale (`Type`), a spacing scale (`Space`) and three spring curves (`Motion`); the floating nav pill now has a selection lens that glides between cells on a spring and stands 5dp proud of the capsule; cards, chips and buttons squeeze on press instead of rippling. First-run: Home shows a "start here" card when nothing is blocked and no session has been finished, the permission wizard says how many of the five grants are done, and every empty state (no sessions, no schedules, no exam plan, no limits, no domains, no search result) is one shared `EmptyState`. Settings is grouped into Setup / Blocking / Commitment / Progress and about. Version footers read `BuildConfig.VERSION_NAME` instead of a stale "0.22.0". **Not device-verified** — the shader has never been seen on a screen; it compiles and the API-level gate is unit tested, and that is all. 273 tests (267 + 6 new in `GlassMathTest`).


      Original brief follows.

      The app has a hand-rolled glass (`Modifier.glass` in `ui/Design.kt`: gradient wash,
      top sheen, hairline edge; blur only on the static `Bloom` backdrop) — it reads as glass
      but does not refract what is behind it.
      - **Use Monochrome's approach, not a library.** `monochrome-music/mobile` (Apache-2.0)
        does its glass with its own AGSL lens shader via `RuntimeShader` (API 33+):
        `ui/components/Glass.kt` — bevel/corner/thickness, three refraction indices per
        channel (1.45/1.50/1.55) for the chromatic fringe, a Fresnel rim, and a
        pointer-following pull. Adapt it with the Apache-2.0 attribution notice. **No new
        dependency and no toolchain requirement** — `RuntimeShader` is an Android API and the
        Compose pieces (`GraphicsLayer`, `drawWithContent`) are in Compose 1.7.
      - Do NOT copy SimpMusic's glass code — GPL-3.0 with a no-closed-source clause. The
        Kyant `backdrop` library it uses is Apache-2.0 but needs Kotlin 2.4 / Compose 1.13;
        the toolchain upgrade is a separate, in-flight job and the glass does not wait on it.
      - Fallback below API 33 where RuntimeShader is absent: keep the existing gradient glass.
      - The look: floating pill nav with a selection lens, glass cards, pill chips and
        buttons, a real type scale, spacing, and motion — iOS-level, not "nice for a side
        project".
      - **Look good for others**: the first-run path and empty states (no sessions yet, no
        blocklist yet, no exam plan yet), settings grouping, and consistent copy — what a
        stranger sees in the first two minutes.

- [x] **Q11 Declutter the UI.** — done: 29.0. The owner's words: "everything is now just clutter". Home is one dominant thing — the countdown: the header Settings pill (the nav pill already has Settings), the three zero stat tiles and the five feature cards (Blocked apps, Daily limits, Schedules, Exam, Your week) are gone, and the inert "Blocking off" chip is now one warning row with an Enable button. Settings groups have a boundary (brighter label over a `Hairline`, more air) and Permissions carries a Required badge on a raised card. Strict mode's amber caveat moved above the primary button and is two one-line sentences; the "what it locks" bullets are one line each. Website blocking leads with the domains list, Check DNS is a row, and the two half-screen mode cards are a two-pill segmented control with one line of explanation. Stats with no sessions shows one `EmptyState` and nothing else, and the chart is "Focus by day" instead of a second time frame. The permission wizard's red banner sits under the title, and the five step buttons share a fixed 104dp action column. One button language, enforced by three components in `ui/Design.kt`: `PrimaryButton` (full-width mint), `GhostButton` (pill) and the new `TextLink` (tertiary — every bare teal "Back" in the app now goes through it). `Space.navClear` (96dp) ends every scrollable screen that carries the pill, and `NavPillScrim` fades the last 132dp of the page so nothing reads through the floating pill. 285 tests, no new dependency, no engine change, `Glass.lensSupported` still false. Not device-verified — the screens were checked by rendering the Roborazzi harness and looking at the PNGs.


- [x] **Q12 A whole UI redesign: LIGHT liquid glass, and the AGSL lens back on.** — done: 30.0. The owner: "The UI is all dark and I don't like it. I want a whole UI redesigning … total liquid glass." Two things landed.


      **The light theme.** `Palette` in `ui/Design.kt` is now light: `bg` #F0F5F9 (a pale
      cool base, not flat white), `surface` #FFFFFF, `surfaceHigh` #DCE7EF, `stroke`
      #D5E1EA, `accent` #0A7A62 (the mint, darkened — 4.82:1 on the page, 5.29:1 on white,
      and white text on it is 5.29:1), `accentDeep` #DCF3EC, `accentText` #FFFFFF,
      `textPrimary` #0B1418 (16.97:1), `textSecondary` #54636E (5.65:1), `textTertiary`
      #5E6D79 (4.86:1), `danger` #B3261E (5.96:1), `amber` #96601A (4.80:1). Two new bloom
      tokens (`bloomMint` #6FE0C6, `bloomCool` #9BB4FF) drive a three-wash `Bloom` — mint
      top-left, cool periwinkle down the right, mint again under the bottom edge. Glass is
      translucent WHITE: `glassHigh` is white at 70%, the panel fill a white gradient, the
      edge a white hairline (0.86–0.96 alpha — a white rim over a pale page needs it), and
      `Modifier.glass` gained a soft 10dp shadow so a white panel lifts off a white page.
      `GlassTone` is white with `pale = true` for all three tones, so the shader leans the
      cover on when the backdrop is bright. `GlassMath` alphas were re-tuned for light
      (tint 0.62/0.78, edge 0.86/0.96, sheen 0.34/0.20, bloom 0.30/0.22, cover
      0.55/0.82 vs 0.78/0.94 on the fallback) — every existing `GlassMathTest` invariant
      still holds (no-blur stronger tint and edge, weaker sheen and bloom, fallback cover
      heavier than the lens cover, least never above most). `Theme.kt` is a
      `lightColorScheme`; `MainActivity` calls `enableEdgeToEdge` with `SystemBarStyle.light`
      so the bar icons go dark; `themes.xml` is `Theme.Material.Light.NoActionBar` with a
      #F0F5F9 window background (the 0.24.1 sync rule, restated for the new value); the
      launcher background is #F0F5F9 with the mark in #0A7A62; the widget layout and its
      shape drawable are white with the light-theme ink; and the two Compose surfaces that
      live in `engine/` — `BlockOverlayActivity` and `PauseActivity` — were re-coloured to
      the same values (colour literals only, no logic touched). Three spots that used
      `glassHigh` as a *neutral* (the empty bar in `StatsScreen`, the unselected onboarding
      dot, the wizard's non-required badge) now use `surfaceHigh`, and the keep-alive
      numeral disc uses `accentDeep`.

      **The lens is back on, and the feedback loop is gone.** `Glass.lensSupported` is
      `GlassMath.lensSupported(api)` again — API 33+. The 0.28.0/0.28.1 crash was the
      structure: `EkagraBackground` put `Modifier.glassSource(source)` on the Box that also
      CONTAINED the glass panels, so `glassSource`'s `drawWithContent` recorded a subtree
      whose panels each call `drawLayer(source.layer)` — recording the layer inside its own
      recording. Now `EkagraBackground` records a sibling that sits BEHIND the content and
      holds only the base colour and the blooms (`Box(Modifier.matchParentSize()
      .glassSource(source).background(Palette.bg)) { Bloom(...) }`), and the content box
      with `LocalGlassSource` above it. The recorded layer therefore never contains a panel.
      The `runCatching` guards 0.28.2 added in `ui/Glass.kt` are untouched: a shader that
      throws is a flat white tint, not a crash. `Glass.layerSupported` follows `lensSupported`
      again, so the source layer is only recorded where a lens can read it.

      Hierarchy unchanged: Home is still the timer, one primary thing per screen, one button
      language (`PrimaryButton` / `GhostButton` / `TextLink`), the 0.26.0 accessibility
      labels untouched. No new dependency, no behaviour change, no engine logic touched.
      versionCode 42 / 0.30.0.

      **NOT built or tested locally.** The sandbox run was cut short on the owner's
      instruction, so the 285 unit tests, `assembleDebug`, `lintDebug` and the 12 Roborazzi
      screenshots have NOT been re-run against this change — CI is the check. What was run:
      `gradle :app:compileDebugKotlin` after every edit, which passed, and the 12 screenshots
      were rendered before the redesign only. Whether Robolectric's native graphics can run
      `RuntimeShader` at all is still unknown. Not device-verified — nobody has seen the
      light glass on a phone.

## The UI queue (Q13–Q19, iOS-level)

Reference standards for every item below. **Apple HIG — Materials** is the one that decides
the shape of Q13: Liquid Glass is a *functional layer* for controls and navigation that
floats above the content layer, **not** a treatment for the content itself
("Don't use Liquid Glass in the content layer … use standard materials for elements in the
content layer", "avoid glass on glass", "use Liquid Glass effects sparingly"). It has two
variants — **regular** (blurs and adjusts luminosity for legibility; the default) and
**clear** (highly translucent, for over media, with a ~35% dimming layer if the backdrop is
bright) — plus a **scroll edge effect** where content passes under a bar. Then the
enterprise token discipline: **Material 3** (reference → system → component tokens),
**IBM Carbon**, **Fluent 2**, **Atlassian** (WCAG 2.2 AA is the floor), **Primer**.
WCAG 2.2 AA is the floor for every item here.

- [x] **Q13 Glass only on the functional layer — the single biggest reason it does not read as iOS.** — done: Today every `Card`, `Pill`, `GhostButton`, field and chip calls `Modifier.glass(...)`: glass in the content layer, and glass stacked on glass (a chip on a card on the page). The HIG says the opposite. Content surfaces become a *standard material*: solid `Palette.surface`, a 1 px hairline, the soft shadow — no refraction, no lens. Only the floating functional layer keeps the glass: the nav capsule and its selection lens, the floating top pill / back chip, the timer's floating Start control, sheets and dialogs. One glass per screen region; never a glass element inside another glass element. **Done in 0.31.0:** `Modifier.surface(...)` added in ui/Design.kt — solid `Palette.surface`, 1dp hairline, soft shadow — and every content call site moved to it: Card, StatTile, EmptyState, the fields, chips, the onboarding tiles and the eleven screens that had called `.glass(...)` directly (24 call sites). `Card` lost its `tone` parameter. The one remaining `Modifier.glass(...)` is the nav capsule in `FloatingNavPill` (with its lens). `GlassTone` is now only used there.

- [x] **Q14 Regular vs clear glass, dimming, scroll edge effect.** — done: `regular` for text-heavy surfaces (nav capsule, dialogs, sheets): blur + luminosity adjustment so text stays legible. `clear` only over rich backdrops, with a dimming layer (~35% dark) when the backdrop is bright. Replace the flat `NavPillScrim` gradient with a real scroll edge effect: content passing under the nav blurs and fades at the edge.

- [x] **Q15 Respect the accessibility settings.** — done: Reduce motion (`ANIMATOR_DURATION_SCALE == 0`) → fades instead of springs and no lens animation; high-contrast text or an in-app "reduce transparency" switch → solid surfaces, no glass, no blur. The HIG asks for exactly this: test the custom elements with reduce transparency / increase contrast. Add a Settings toggle for it.

- [ ] **Q16 Semantic design tokens.** — check: `.agent/verify.sh` · files: app/src/main/java/ai/ekagra/app/ui/Theme.kt, app/src/main/java/ai/ekagra/app/ui/Design.kt
      Go from raw `Palette.bg` / `Palette.surface` hex to a primitive → semantic token set: `color.text.primary/secondary/tertiary`, `color.surface`, `color.surface.raised`, `color.border`, `color.accent`, `color.danger`, `color.amber`, with light / dark / high-contrast themes defined in one place. Screens consume semantic roles only — never a raw hex. This is the discipline Material 3, Carbon, Fluent 2, Atlassian and Primer all share.

- [x] **Q17 Type scale and spacing rhythm.** — done: One type scale with explicit line heights (body ≥ 16 sp, small ≥ 14 sp — Atlassian's floor), line length 45–75 characters on any paragraph, and a 4/8 pt spacing grid: audit every screen for off-grid paddings and one-off font sizes and pull them onto the scale.

- [x] **Q18 Motion and haptics.** — done: Springs on every press and transition (the lens, cards, chips already spring); add the screen-to-screen transition, the timer-ring shared element, and light haptics on the primary button and the selection lens. All of it gated by Q15's reduce-motion check.

- [x] **Q19 Iconography.** — done: One icon set (Material Symbols Rounded or a hand-drawn set), one stroke weight, 24 dp grid; label every icon-only control (`contentDescription`) and keep the 0.26.0 accessibility labels.


- [x] **Q20 The nav lens follows the finger, and the pill is bigger.** — done: iOS 26 tab bar behaviour: press anywhere on the pill and drag across — the lens tracks the finger and the tab it is lifted over is the one selected (a tap still goes through the cell's clickable). Implemented in `FloatingNavPill` (ui/Design.kt): `dragIndex` state, the lens target is `cells[dragIndex ?: selectedIndex]`, a 90 ms tween while dragging and the spring only on landing, a haptic per cell change, `change.consume()` so the page does not scroll under the drag. The capsule is bigger: cell padding 18×10 → 22×14 dp (pill ~55 dp tall), `Type.nav` 12 → 13 sp / 18 sp line height.

- [x] **Q21 Apply the information architecture** — check: `.agent/verify.sh` · files: app/src/main/java/ai/ekagra/app/ui/, docs/ui-information-architecture.md
      (docs/ui-information-architecture.md). The audit's moves: Blocked apps from Blocking → Setup row 2 (it is the second thing a new user must do); Binge guard Commitment → Blocking; Accountability merged into the Strict mode screen as a section (it is a dead end unless a lock is running); remove the "Your week" row from Settings (it duplicates the Week tab); shrink the Payments & UPI card in Setup to one line + the button and move the long text into the Permissions screen. Principles and the reasoning per feature are in the doc.


- [x] **Q22 Navigation fixes and a smoother, bigger nav pill.** — done in 0.34.0.
      Screen changes now run through `ScreenTransition` (fade + slide; cross-fade under reduce
      motion) instead of a hard cut; `screen` is `rememberSaveable`, so a rotation or process
      death no longer throws you back to Home; `android:enableOnBackInvokedCallback="true"`
      turns on predictive back. The lens is driven by ONE float — the fractional cell index —
      interpolated between the neighbouring cell rects (left and width together, through the
      gap), so it glides continuously and a re-targeted spring keeps its velocity; drag still
      tracks the finger. The capsule is bigger again: cell padding 22×14 → 26×16 dp, `Type.nav`
      13 → 14 sp / 19 sp.
- [ ] **Q23 Accessibility audit (role: accessibility-reviewer).** A TalkBack pass over every
      screen: reading order, every icon-only control labelled, the timer ring announced once,
      the drag-to-select nav pill reachable and operable with a screen reader (custom action
      per tab), touch targets ≥ 48 dp, contrast re-checked on the light theme, reduce motion
      and reduce transparency verified end to end.
- [ ] **Q24 UX writing pass (role: ux-writer).** Every string read once: button labels are
      verb phrases, errors say what happened and what to do next, empty states say what is
      missing and how to get it, permission reasons are one line each, the same idea has the
      same word everywhere. Before/after table in docs/design/copy.md.
- [ ] **Q25 Motion system (role: motion-designer).** docs/design/motion.md: the three springs
      with their numbers, a table of every animation with its reduce-motion fallback; the
      timer-ring shared element between Home and the completion state; the haptics map; the
      lens spring tuned against a real drag.
- [ ] **Q26 UX research pass (role: ux-researcher).** A heuristic evaluation of every screen
      against the principles in docs/ui-information-architecture.md, and the first-run
      redesign: auto-pick the distracting apps from usage stats, one default session, guided
      permissions.

## Blocked on the owner

- [!] **B1 Look at the glass on a real phone.** — blocked: the owner — this item needs the owner's hands
      0.22.0 restyled every screen to liquid glass; nobody has seen it. Install `ekagra-0.22.0-release.apk` and check Home, the floating nav, and — if an Android 11 or older device is available — the API 26–30 fallback, which is verified as arithmetic, not pixels.

- [!] **B2 Make your own release keystore.** — blocked: the owner — this item needs the owner's hands
      The 0.22.0 APK is signed with a throwaway key generated for that build, so a later build will not upgrade over it. Create one with the `keytool` command in the 0.22.0 report and put `keystore.properties` at the repo root (it is gitignored).

- [!] **B3 Re-check the web filter after the restyle.** — blocked: the owner — this item needs the owner's hands
      The DNS filter was working on the phone at 0.19.0. The restyle did not touch `WebFilterVpnService`, but nobody has turned it on since. Turn it on and paste the Filter log.
