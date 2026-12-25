# Spec: Survive Three.js FFXI island polish

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-9-spec-reviewer` (`85c55fc5f4f47b26dfcef2be9b7da4f7d31112cf5a5e91e41a3584dace4ef8fc`)
- **Revision:** `bd472871d0bf7228bb90a35e55b415f34e47b9d6`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery9-survive-polish-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Survive's 3D West Ronfaure island lacks an always-visible FFXI-style corner radar, snaps lighting abruptly across day/dusk/night changes, and hides combat damage popups in the viewport.

- The SVG map only appears inside `Main Menu -> Map`, so players cannot read grid position, heading, or nearby camp/party/enemy bearings while walking.
- `survive-three-renderer.js` hard-snaps sky, fog, sun, hemisphere, and lantern lighting in one frame on `DAY`/`DUSK`/`NIGHT` transitions.
- `survive-world-feedback.js` updates the target health meter without floating damage popups above the enemy.

## Goals
- Add a compact, toggleable FFXI-style corner radar HUD (`#surviveMinimap`) with grid coordinate, cardinal heading, and live camp/party/enemy blips (`R-1`).
- Smoothly crossfade Three.js phase lighting across `DAY`, `DUSK`, and `NIGHT` transitions (`R-2`).
- Spawn brief FFXI-style floating damage popups (`-N`) above the enemy when `enemyHealth` drops in combat (`R-3`).
- Keep `target` (F8), `party`, CSP, reduced motion, existing JS test mocks, and server rule authority intact (`R-4`).

## Non-Goals
- Do not change Java game rules, server APIs, `DomainCollectionManifest.DIGEST`, or CSP directives.
- Do not remove or duplicate the existing `Main Menu -> Map` SVG (`#surviveMapSection`).
- Do not add external assets, WebGL shaders, CDN links, or npm packages.
- Do not modify non-Survive pages, `main.css`, or `thebell.css`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Create `static/js/survive-minimap.js` exporting pure `worldToGridSquare(x, z)` (mapping island bounds `-80..80` into `A-1..H-8` with camp `(0, 0)` near `E-5`), `cardinalHeading(yawRadians)` (`-Z` is North), `projectToRadar(originX, originZ, targetX, targetZ, range, radius)`, and `createSurviveMinimap(documentRoot)`. Place `#surviveMinimap` (sapphire-indigo radar, grid badge, heading label, `M` toggle button) in the top-left of `.survive-world-viewport`, outside `#surviveMainMenu`. Reposition `#surviveWorldCombat` cleanly below `#surviveClock` (top-center) and stack neatly on `max-width: 600px` with zero overlap. Highlight party partner via `state.party?.state === 'MEMBER' && other.name === state.party.name`. Guard optional DOM APIs for minimal test mocks. Wire `draw(...)` and `M` shortcut via `listen(...)` (ignoring form inputs) in `static/js/survive-world.js`, and clear cleanly in `dispose()`. |
| R-2 | In `static/js/survive-three-renderer.js`, export pure `blendPhaseLighting(from, to, t)` returning rounded integer `0xRRGGBB` RGB fields (`skyTop`, `skyHorizon`, `cloudColor`, `sunColor`, `hemiSky`, `hemiGround`, `fogColor`), scalars, and a 3-number `sunDir` array. Crossfade over `~1.8s` when `state.phase` changes (reusing a mutable frame object). Snap immediately when `prefers-reduced-motion: reduce` or `!animate`. |
| R-3 | In `static/js/survive-world-feedback.js`, track previous `enemyHealth` per active combat encounter. When `enemyHealth` drops in `COMBAT`, record a `-N` popup (ignoring repeated identical `state` updates) and position it over the projected enemy marker in `draw(project, enemy)`. Render with `textContent` only, guard optional DOM APIs, auto-remove after animation, and clear on combat end or `dispose()`. |
| R-4 | Add `website/src/test/js/survive-minimap.test.js` covering `worldToGridSquare`, `cardinalHeading`, `projectToRadar`, and `blendPhaseLighting`. Add popup tests in `website/src/test/js/survive-world-feedback.test.js`. Pass `node --check`, `:website:jsTest` (including `fixture.view.listenerCount() === 0`), Checkstyle, `Survive*` Java tests, `bootJar`, and 10 non-Music feature-map groups (`13/13` cases including `target` and `party`). Pass a Playwright Survive check for `#surviveMinimap`, `M` toggle, screenshot, zero console/WebGL errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `#surviveMinimap` renders top-left in active Survive with grid square (camp `(0, 0)` -> `E-5`), cardinal heading (`-Z` -> `N`), and blips. `#surviveWorldCombat` sits cleanly below `#surviveClock` without overlapping the radar. Pressing `M` toggles collapse/expand and is ignored in inputs. |
| AC-2 | R-2 | `blendPhaseLighting(DAY, NIGHT, 0)` equals `DAY`, `t=1` equals `NIGHT`, and `t=0.5` returns rounded integer `0xRRGGBB` colors and interpolated scalars/`sunDir`. Renderer transitions cleanly with zero WebGL errors. |
| AC-3 | R-3 | Decreasing `enemyHealth` during `COMBAT` displays one floating `-N` popup over the enemy marker via `textContent`. Repeated identical `acceptState` calls do not duplicate popups. Combat end and `dispose()` clear popups. |
| AC-4 | R-4 | `survive-minimap.test.js`, `survive-world-feedback.test.js`, `:website:jsTest`, Checkstyle, `Survive*` Java tests, `bootJar`, 10 non-Music feature-map groups (`13/13` cases including `target` and `party`), and Playwright Survive checks pass with zero console/page errors and `0` leftover listeners. Screenshot confirms clean placement. |

## Verification
Run JS, Java, Checkstyle, and build suites. Run an isolated candidate session with disposable MongoDB `test`, 10 feature-map groups (`13` cases), and Playwright Survive checks.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-minimap.test.js` and Playwright check on `/survive` verifying `#surviveMinimap` grid/heading, `M` toggle, and `#surviveWorldCombat` offset. Inspect screenshot. | PASS | `survive-minimap.test.js` passed (`E-5`, `N`, party blip, toggle, dispose). Playwright on `bd472871` showed `#surviveMinimap` top-left (`blips=12`), `combat_top=60px`, and working `M`/button toggles. `M` in `#survivePartyRecipient` was ignored. Desktop, `540px`, and `375px` checks confirmed zero overlap with visible `#surviveWorldCombat`. |
| AC-2 | Run `blendPhaseLighting` unit assertions in `survive-minimap.test.js` and confirm zero WebGL/console errors in Chrome. | PASS | Verified by `blendPhaseLighting` unit test (`t=0`, `t=1`, `t=0.5` integer `0xRRGGBB`, mutable reuse, `sunDir`) and Playwright Chrome run with `errors=0 css_failures=0 webgl_warnings=0`. |
| AC-3 | Run `survive-world-feedback.test.js` verifying `-N` popup spawn, duplicate suppression, and `dispose()` cleanup. | PASS | Verified by `survive-world-feedback.test.js` (`-3` popup spawned once, identical state suppressed, positioned in `draw`, expired and cleared on `dispose()`). |
| AC-4 | Run `node --check`, `:website:jsTest`, Checkstyle, `Survive*` Java tests, `bootJar`, and 10 non-Music feature-map groups (`13/13` cases). Confirm `0` leftover listeners. | PASS | Recorded `15/15` cases on `bd472871`: Gradle `:website:jsTest`, Checkstyle, `*Survive*` tests, `bootJar`, feature map (`13/13` including `target` and `party`), and Playwright. Stop confirmed `0` leftover listeners. |

## Architecture

### Current Architecture
- `survive-world.js` updates `#surviveMapPlayer` only when `Main Menu -> Map` is open.
- `survive-world-combat` occupies top-left.
- `survive-three-renderer.js` applies `PHASE_LIGHTING[state.phase]` instantaneously.
- `survive-world-feedback.js` shows target health meter and marker only.

```mermaid
flowchart TD
    World["survive-world.js"] --> Renderer["survive-three-renderer.js"]
    World --> Feedback["survive-world-feedback.js"]
```

### New Architecture
- `survive-minimap.js` drives a compact top-left FFXI corner radar HUD (`#surviveMinimap`); `#surviveWorldCombat` shifts cleanly below `#surviveClock`.
- `survive-three-renderer.js` smoothly interpolates lighting presets on phase transitions.
- `survive-world-feedback.js` spawns transient `-N` damage popups anchored to the projected enemy marker in `draw(...)`.

```mermaid
flowchart TD
    World["survive-world.js"] --> Minimap["survive-minimap.js (#surviveMinimap)"]
    World --> Renderer["survive-three-renderer.js (blendPhaseLighting)"]
    World --> Feedback["survive-world-feedback.js (-N popups)"]
```

#### Impact
- Instant spatial awareness, atmospheric day/dusk/night lighting transitions, and crisp combat hit feedback with zero server changes.

## Assumptions
- `state.party` exposes `name` (not partner `survivorId`); duplicate names can both highlight on the radar.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Corner radar can overlap HUD windows on narrow screens; mitigate by moving `#surviveWorldCombat` below `#surviveClock` and collapsing cleanly on `M` or narrow mobile rules.
- Unchecked DOM calls break minimal unit-test mocks; mitigate by guarding optional DOM methods in `survive-minimap.js` and `survive-world-feedback.js`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 9 (item #6 of 6 requested upgrades, delivered last as requested: Survive Three.js FFXI island polish).
- Updated after pre-edit review to reposition `#surviveWorldCombat` below `#surviveClock`, match party partner by `state.party.name`, guard minimal test DOM mocks, and suppress duplicate damage popups.
- Combined code and evidence re-review (`Delivery 9 Combined Reviewer`) returned `ready` with zero blockers on `bd472871d0bf7228bb90a35e55b415f34e47b9d6`.
- Spoke PR #1679 passed required CI, squash-merged at `bd472871d0bf7228bb90a35e55b415f34e47b9d6` as `e0301b65b7b9ec1b1004f22399ce4aef98e8fd7d`, and live production serves `e0301b6`.
