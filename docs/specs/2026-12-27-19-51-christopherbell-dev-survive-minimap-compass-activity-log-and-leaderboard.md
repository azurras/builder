# Spec: Survive minimap compass activity log and leaderboard

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`5178eaf045a8c9353bac45f1298134b025aa1344c9c46bc19f3b9825c9330337`)
- **Revision:** `a6986baa6196eaac5397f8c716e9f7ce3fbcdeff`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\survive-upgrade\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players exploring the Survive 3D island lack numeric coordinates, cardinal rim labels, event category separation, and persistent survivor rankings.

- The corner radar displays grid square `E-5` and one `N` label, without numeric metre coordinates, `E`/`S`/`W` ticks, or a distinct Waystation marker.
- The chat log classifies only five event types, leaving discoveries, fishing events, and dawn or nightfall transitions styled as generic system text.
- `SurviveWorld` and `SurvivePlayer` do not persist discovery, harvest, victory, or fishing counters, and the UI has no survivor leaderboard panel.

## Goals
- Upgrade the `/survive` corner radar into a compact coordinate compass showing metres, cardinal marks, waystation marker, party members, and wildlife (`R-1`).
- Enhance the live island activity log with a bounded ring buffer helper, distinct event classifications, and an event count badge (`R-2`).
- Track persistent survivor statistics inside the existing `survive_world` document with legacy-world defaults and zero new Mongo collections (`R-3`).
- Expose a deterministic, privacy-safe top-survivor leaderboard panel and player stats summary in `/survive` (`R-4`).
- Preserve existing Survive visuals, controls, `DomainCollectionManifest.java`, migrations `V001` through `V015`, and both `Survive` feature-map cases (`R-5`).

## Non-Goals
- Adding new Mongo collections or modifying `DomainCollectionManifest.java` or any migration in `V001` through `V015`.
- Changing Survive game mechanics, combat balance, trade rules, party membership rules, or authentication cookies.
- Adding image uploads, music features, or touching the primary spoke checkout.
- Merging the pull request or removing the assigned worker worktree before merge queue completion.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Show live metre coordinates, `N`/`E`/`S`/`W` ticks, a Waystation blip, Waystation Keeper marker, party highlights, and wildlife blips on the compact radar. |
| R-2 | Add a 60-line ring buffer helper in `survive-log.js`. Classify eight exact kinds in priority order. Render via `textContent` and show `#surviveLogCount` as `<count> / 60`. |
| R-3 | Add optional boxed `SurviveStats` on `SurviveSavedWorld.Player` and `SurvivePlayer`. Saturate counters at `Integer.MAX_VALUE`. Default null legacy fields to zero. Add zero Mongo collections. |
| R-4 | Rank all persisted survivors in `SurviveLeaderboard.build` (top 10). Use exact tie-breaks and public fields only. Render `Leaderboard` and `#surviveStatsLine`. |
| R-5 | Preserve Survive visuals, shortcuts, `Move select with F8 and clear selection`, and `Two players join and leave a party`. Cleanly dispose listeners on desktop and mobile. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `formatWorldCoords` outputs integer metres and defaults non-finite inputs to `0, 0 m`. The radar shows `N`/`E`/`S`/`W` ticks, `is-waystation`, Keeper, party, and wildlife blips. |
| AC-2 | R-2 | `createActivityRingBuffer` enforces a positive integer bound and evicts oldest lines. `classifySurviveLogLine` checks `combat-in`, `combat-out`, `heal`, `party`, `fishing`, `phase`, `discovery`, `system` in order. `#surviveLogCount` reads `<count> / 60`. |
| AC-3 | R-3 | `SurviveStats` rejects negatives, maps null to zero, saturates at `Integer.MAX_VALUE`, and increments harvests, catches, discoveries, and victories without double-counting. The 34-argument constructor stays intact. |
| AC-4 | R-4 | `SurviveLeaderboard.build` ranks all saved statuses, caps at 10, sorts by score (`5V+3D+2F+H`), `V`, `H`, `D`, `F`, `strength`, `name`, `survivorId`, and exposes only public fields. |
| AC-5 | R-5 | `DomainCollectionManifest.java` and migrations `V001`–`V015` have zero diff. Tests, `:website:check :website:bootBuildInfo :website:bootJar`, and both `Survive` map cases pass on seed `42`. |
| AC-6 | R-5 | Playwright passes at `1440x900` and `390x844` with zero console errors and zero overflow. Screenshots pass `read_file` inspection. `Stop-Candidate.ps1` leaves zero listeners. |

## Verification
Run targeted checks, incremental Gradle build verification, isolated MongoDB `test` runtime checks, feature-map replay, and Playwright checks on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `survive-minimap.test.js` covering `formatWorldCoords`, `worldToGridSquare`, `cardinalHeading`, `projectToRadar`, `is-waystation`, Keeper, and `dispose`. Inspect radar screenshots. | PASS | `jsTest` 437/437 passed; Playwright confirmed `N`/`E`/`S`/`W`, `0, 0 m`, and `is-waystation` diamond on `1440x900` and `390x844` screenshots. |
| AC-2 | Run `survive.test.js` covering `createActivityRingBuffer` eviction and bounds, all eight `classifySurviveLogLine` kinds and precedence, XSS safety, and `#surviveLogCount`. | PASS | `jsTest` 437/437 passed; Playwright confirmed `#surviveLogCount` `4 / 60` (`5 / 60` mobile), `data-kind` colors, and `Expand`/`Collapse`. |
| AC-3 | Run `SurviveLeaderboardTest`, `SurviveWorldTest`, `SavedSurviveServiceTest`, and `SurviveWorldMongoCodecTest` covering null/legacy fields, negative rejection, saturation, fishing, ambushes, and party victories. | PASS | `SurviveLeaderboardTest` 12/12 + `SurviveWorldMongoCodecTest` legacy missing & partial `stats` passed on `a6986baa6196eaac5397f8c716e9f7ce3fbcdeff`. |
| AC-4 | Run `SurviveLeaderboardTest` for score formula, all tie-breaks, status inclusion, top-10 cap, and omitted credentials. Run `SurviveControllerTest`, `survive.test.js`, and `survive-interface.test.js`. | PASS | `SurviveLeaderboardTest` + `SurviveControllerTest` + `jsTest` passed; Playwright rendered `#surviveStatsLine` and `Leaderboard` panel with `Scout (you)` and no credentials. |
| AC-5 | Confirm zero diff on `DomainCollectionManifest.java` and migrations. Run `:website:check :website:bootBuildInfo :website:bootJar`. Run `verify_features.py` for `Survive` with `--seed 42`. | PASS | Zero diff confirmed; `:website:check :website:bootBuildInfo :website:bootJar` exited 0; `verify_features.py` passed `target` and `party` on seed `42`. |
| AC-6 | Run Playwright at `1440x900` and `390x844` on the `test` candidate. Check zero console errors, zero overflow, screenshots via `read_file`, and zero listeners after teardown. | PASS | Zero console/page errors, zero failed requests, zero overflow; all 4 PNGs inspected via `read_file`; `Stop-Candidate.ps1` left 0 listeners on 51255 and 51254. |

## Architecture

### Current Architecture
- `SurviveWorld` persists all survivors inside one `survive_world` document in `application_runtime` via `SurviveSavedWorld`.
- `SurviveWorld.snapshotFor` produces `SurviveSnapshot` without stat counters or leaderboard entries.
- `survive-minimap.js` renders grid square `E-5`, heading label, `N` rim text, and uniform landmark dots.
- `survive-log.js` appends journal lines with `MAX_LOG_LINES = 60` and five classification categories.

```mermaid
flowchart TD
    Player["SurvivePlayer / SurviveSavedWorld"] --> World["SurviveWorld.snapshotFor"]
    World --> Snapshot["SurviveSnapshot"]
    Snapshot --> UI["survive.js / survive.html"]
    UI --> Minimap["survive-minimap.js (grid + N tick)"]
    UI --> Log["survive-log.js (5 kinds)"]
```

### New Architecture
- `SurviveStats` stores optional boxed integer counters on `SurviveSavedWorld.Player` and `SurvivePlayer`, defaulting missing legacy fields to zero.
- `SurviveLeaderboard` derives a bounded, privacy-safe top-10 ranking from `SurviveWorld.players` during `snapshotFor`.
- `survive-minimap.js` displays numeric metre coordinates, `N`/`E`/`S`/`W` ticks, a distinct Waystation marker, and Waystation Keeper blip.
- `survive-log.js` exposes `createActivityRingBuffer`, eight event categories, and updates `#surviveLogCount` safely via `textContent`.
- `survive.html` and `survive.js` display `#surviveStatsLine` in `Status` and a compact `Leaderboard` panel on Main Menu page 2.

```mermaid
flowchart TD
    Player["SurvivePlayer (+ SurviveStats)"] --> World["SurviveWorld (authoritative increments)"]
    World --> Board["SurviveLeaderboard (top 10, public only)"]
    Board --> Snapshot["SurviveSnapshot (+ stats + leaderboard)"]
    Snapshot --> UI["survive.js / survive.html (Status + Leaderboard)"]
    UI --> Minimap["survive-minimap.js (coords + NESW + waystation)"]
    UI --> Log["survive-log.js (ring buffer + 8 kinds + count)"]
```

#### Impact
- Zero new Mongo collections, zero manifest changes, and zero migration edits keep production storage compatible.
- Legacy `survive_world` documents decode missing `stats` fields cleanly as zeros without manual data repairs.
- Existing `Party` and `Target` workflows keep their exact selectors, routes, and behaviors.

## Assumptions
- The shared Playwright venv at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` is pre-warmed and reusable.
- The local MongoDB `test` candidate uses `ops\local\Start-Candidate.ps1` and `Stop-Candidate.ps1` with no changes to production ports or data.
- Base commit is `ecd97aa0d84a9b5d0238f7b1f851a5f13da58698` on branch `work/survive-upgrade` in an isolated worktree.

## Risks
- New fields on `SurviveSavedWorld.Player` break legacy BSON reads or callers without defaults. Boxed fields, a 34-argument constructor, and `SurviveWorldMongoCodecTest` prevent this.
- Double-counting discoveries during party fight starts skews rankings. Increment only inside `revealAnimal`, `aggro`, `engageFieldTarget`, `joinPartyFight`, `ventureOut` ambush, and first patrol acceptance.
- Extra HUD elements crowd the `390x844` mobile viewport. Keep the radar compact, place the leaderboard in Main Menu page 2, and check screenshots.
- Untrusted survivor names or event text allow XSS if parsed as HTML. Render exclusively via `textContent` and `createElement`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Staged spec passes `check_spec.py` against the retained reviewed copy.
- [x] Verification report passes `validate_verification_report.py --spec`.
- [x] `preflight_spoke_pr.py` passes. Open the PR on `work/survive-upgrade` without merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: dispatched by Chief of Staff (`mgr-survive-upgrade`) on `2026-12-27` for project `christopherbell-dev`.
- Base SHA: `ecd97aa0d84a9b5d0238f7b1f851a5f13da58698` on branch `work/survive-upgrade`.
- Stat increment rules: `harvests` counts wood and stone gathers only; `fishCaught` counts caught fish only; `victories` counts solo kills and living party fighters with `struckFirst`.
- Discovery increment rules: `revealAnimal`, `aggro`, `engageFieldTarget`, `joinPartyFight`, `ventureOut` ambush, and first patrol acceptance (`AVAILABLE` to `ACTIVE`).
- Public `LeaderboardEntry` fields: `rank`, `survivorId`, `name`, `status`, `strength`, `discoveries`, `harvests`, `victories`, `fishCaught`, `totalScore`, `self`.
- Prior draft fingerprint before Step 2 review edits: `b9b8092c937149b971143a0086105a00b314268e001fc3e03fe787f9c5719ecb`.
- Outcome: PR #1704 (`https://github.com/azurras/christopherbell.dev/pull/1704`) passed CI and merged verified head `a6986baa6196eaac5397f8c716e9f7ce3fbcdeff` as `f198b63611febb41268b359bb3460079838d803d`. Production readback confirmed revision `f198b63`.
- Reviews: Step 2 `f8cdedd1-aa5e-4a57-a365-41fd03405d9a` (`ready`, `0` blockers); Step 5 `cc7adfb6-6791-4aef-97d4-da26f4b7edb3` (`ready`, `0` blockers).
