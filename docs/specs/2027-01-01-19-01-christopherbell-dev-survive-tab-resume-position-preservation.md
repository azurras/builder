# Spec: Survive tab resume position preservation

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `research` (`2117a049362687ecb95fb000598ef89c7bcb6ad404978f1d97cb81cf0a0aaf5c`)
- **Revision:** `ed372a1d9395729dcde73e0e28905526276c44ab`
- **Last Updated:** `2027-01-01`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/survive-tab-resume-position-preservation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Players on `/survive` lose their island location and teleport to Camp `(0, 0)` after tabbing out for more than 30 seconds.

- `survive-world.js` stops sending movement pulses when `document.hidden` is true.
- `SurvivePresence.pulse()` sets `reconnecting` when `previous == null` or `!previous.seenAt().isAfter(visibleDeadline)` (`VISIBLE_TIMEOUT` = 30 seconds).
- That branch resets `(x, z, heading)` to `(0, 0, 0)` even while `previous` remains inside `poses` within `SESSION_TIMEOUT` (2 hours).
- `SurvivePresence.permits()` also falls back to `(0, 0)` once a tracked pose is older than `VISIBLE_TIMEOUT` (30 seconds).

## Goals
- Preserve a returning player's island `(x, z, heading)` after tab-out gaps longer than 30 seconds within `SESSION_TIMEOUT` (`R-1`, `R-2`).
- Keep Camp `(0, 0, 0)` spawns for brand-new sessions and sessions expired past `SESSION_TIMEOUT` (`R-1`, `R-4`).
- Keep hidden players out of other players' `others` list and `onlineCount` after `VISIBLE_TIMEOUT` until they pulse again (`R-3`).
- Keep landmark authorization in `SurvivePresence.permits()` consistent with session preservation and expiry (`R-5`).
- Prevent regressions through focused JUnit tests and full local runtime verification (`R-6`).

## Non-Goals
- Changing `survive-world.js`, frontend rendering, or client pulse cadence.
- Persisting spatial poses in MongoDB or across server restarts.
- Modifying `VISIBLE_TIMEOUT` (30 seconds) or `SESSION_TIMEOUT` (2 hours).
- Changing `SurvivePresence.withinTradeRange()` or `TALK_WAYSTATION` active-pose requirements.
- Editing files outside the assigned owned paths (`SurvivePresence.java` and `website/src/test/java/dev/christopherbell/survive/`).

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `SurvivePresence.pulse()` spawns a player at Camp `(0, 0, 0)` (or `savedEncounter` coordinates when present, with heading `0`) only when `previous == null`. |
| R-2 | When `previous != null` and `!previous.seenAt().isAfter(visibleDeadline)` within `SESSION_TIMEOUT`, `SurvivePresence.pulse()` resumes at `savedEncounter` coordinates if present, or `(previous.pose().x(), previous.pose().z())` otherwise. It preserves `previous.pose().heading()`, sets `seenAt` and `movedAt` to `now`, accepts the pulse, and records `movement.sequence()`. |
| R-3 | Tabbed-out players whose `seenAt` is not after `now.minus(VISIBLE_TIMEOUT)` remain excluded from other players' `others` list and `onlineCount` until they send a new pulse. |
| R-4 | Sessions whose `seenAt` is not after `now.minus(SESSION_TIMEOUT)` are evicted before lookup, so their next pulse starts as `previous == null` at Camp `(0, 0, 0)` (or `savedEncounter` when present). |
| R-5 | `SurvivePresence.permits()` evaluates landmarks against the tracked pose while `seenAt` is within `SESSION_TIMEOUT`, and falls back to `(0, 0)` after expiry. It retains `activePose()` for `TALK_WAYSTATION` and unrestricted checks for untracked legacy clients. |
| R-6 | Focused JUnit tests in `website/src/test/java/dev/christopherbell/survive/` cover tab-out resume, hidden visibility exclusion, 2-hour expiry reset, `savedEncounter` resume precedence, and `permits()` landmark behavior. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | A brand-new session (`previous == null`) spawns at `(0, 0, 0)` with `accepted == true`, or at `(savedEncounter.x(), savedEncounter.z(), 0)` when a saved encounter exists. |
| AC-2 | R-2 | A player walks away from camp with non-zero `heading`, stays idle past 30 seconds within 2 hours, and pulses again. The pulse returns the same `(x, z, heading)` with `accepted == true`, updated timestamps, and sequence continuity. With a `savedEncounter`, it returns `(savedEncounter.x(), savedEncounter.z())` and `previous.pose().heading()`. |
| AC-3 | R-3 | After 30 seconds without pulsing, another player's pulse excludes the idle player from `others` and `onlineCount`. After the idle player pulses again, the other player sees them at their preserved `(x, z)`. |
| AC-4 | R-4 | After 2 hours without pulsing, `pulse()` evicts the expired entry and respawns the player at `(0, 0, 0)`. |
| AC-5 | R-5 | While idle past 30 seconds and within 2 hours at a landmark, `permits()` allows that landmark's action and denies camp-only actions. Past 2 hours it evaluates at `(0, 0)`. `TALK_WAYSTATION` still requires `activePose()`. |
| AC-6 | R-6 | `./gradlew :website:test`, `:website:check`, and `:website:bootBuildInfo :website:bootJar --rerun-tasks` pass on the candidate SHA. Isolated local runtime checks across all 10 non-Music groups and Playwright desktop/mobile browser checks also pass. |

## Verification
Run targeted JUnit tests, full Gradle checks, and isolated local runtime verification on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `SurvivePresenceTest` asserting initial spawn at `(0, 0, 0)` and `savedEncounter` spawn coordinates. | PASS | `SurvivePresenceTest` passed in `:website:check` on `ed372a1d9395729dcde73e0e28905526276c44ab`; live `/api/survive/v1/movement` initial pulse spawned at `(0, 0, 0)`. |
| AC-2 | Run `SurvivePresenceTest` walking away from camp with non-zero heading, advancing clock past 30s within 2h, pulsing on return, verifying preserved `(x, z, heading)`, `accepted == true`, `savedEncounter` precedence, and subsequent movement sequence continuity. | PASS | `resumesAtLastVerifiedPoseAndHeadingAfterIdleTabOutWithinSession` failed before fix and passed after; live 31.5s tab-out resumed at `(6.0, -4.0, 1.25)` with `accepted=true`. |
| AC-3 | Run `SurvivePresenceTest` verifying another player's `others` and `onlineCount` drop the idle player after 30s and restore them at their preserved coordinates after they pulse again. | PASS | `hidesTabbedOutPlayerFromOthersAfterVisibleTimeoutUntilTheyPulseAgain` failed before fix and passed after; live two-player test confirmed Alice disappeared at 31.5s and reappeared at `(6.0, -4.0)`. |
| AC-4 | Run `SurvivePresenceTest` advancing clock past 2h and verifying the next pulse resets coordinates to `(0, 0, 0)`. | PASS | `resetsToCampAfterSessionTimeoutExpires` passed in `:website:check` on `ed372a1d9395729dcde73e0e28905526276c44ab`. |
| AC-5 | Run `SurvivePresenceTest` and `SurviveMovementServiceTest` verifying `permits()` at a non-camp landmark after 31s, after 2h, for `TALK_WAYSTATION`, and for legacy untracked clients. | PASS | `evaluatesLandmarkPermitsAgainstPreservedPoseUntilSessionExpires` failed before fix and passed after; `SurviveMovementServiceTest` passed. |
| AC-6 | Run `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, isolated `Start-Candidate.ps1` verification across all 10 non-Music feature groups, Playwright dark/light desktop and `390x844` mobile visual checks on `/survive`, and guaranteed `Stop-Candidate.ps1` teardown with zero leftover listeners. | PASS | Full Gradle check/bootJar passed; all 9 `map.json` feature groups (12 cases, seed 42) and Playwright dark/light/mobile checks passed with 0 console errors and 0 leftover listeners. |

## Architecture

### Current Architecture
- `SurvivePresence` stores process-local `TrackedPose(pose, seenAt, movedAt)` entries in a `HashMap` guarded by `SurviveService`'s monitor.
- `pulse()` evicts entries older than `SESSION_TIMEOUT` (2 hours), then treats both `previous == null` and `!previous.seenAt().isAfter(visibleDeadline)` (30 seconds) as a full camp respawn at `(0, 0, 0)`.
- `permits()` checks `seenAt.isAfter(now.minus(VISIBLE_TIMEOUT))` and substitutes `(0, 0)` after 30 seconds of idle time.

```mermaid
flowchart TD
    Pulse["SurvivePresence.pulse()"] --> Evict["Evict poses older than 2h"]
    Evict --> Check{"previous == null OR idle > 30s?"}
    Check -- "Yes" --> Reset["Reset to (0, 0, 0) or savedEncounter"]
    Check -- "No" --> Move["Check sequence and speed bound"]
    Reset --> Visibility["Build others and onlineCount (seenAt > now - 30s)"]
    Move --> Visibility
```

### New Architecture
- `SurvivePresence.pulse()` separates `previous == null` (new or 2h-expired session) from `previous != null && !previous.seenAt().isAfter(visibleDeadline)` (tab-out/idle resume within 2h).
- On new or expired sessions, `pulse()` spawns at `savedEncounter` or `(0, 0)` with heading `0`.
- On idle resume within 2h, `pulse()` resumes at `savedEncounter` or `(previous.pose().x(), previous.pose().z())` with `previous.pose().heading()`, resets `seenAt = now` and `movedAt = now`, sets `accepted = true`, and records `movement.sequence()`.
- `SurvivePresence.permits()` uses `tracked.seenAt().isAfter(now.minus(SESSION_TIMEOUT))` for landmark coordinates while keeping `activePose()` for `TALK_WAYSTATION` and 30-second visibility filtering for `others` and `onlineCount`.

```mermaid
flowchart TD
    Pulse["SurvivePresence.pulse()"] --> Evict["Evict poses older than 2h"]
    Evict --> NullCheck{"previous == null?"}
    NullCheck -- "Yes" --> Spawn["Spawn at (0, 0, 0) or savedEncounter"]
    NullCheck -- "No" --> IdleCheck{"idle > 30s?"}
    IdleCheck -- "Yes" --> Resume["Resume at previous (x, z, heading) or savedEncounter"]
    IdleCheck -- "No" --> Move["Check sequence and speed bound"]
    Spawn --> Visibility["Build others and onlineCount (seenAt > now - 30s)"]
    Resume --> Visibility
    Move --> Visibility
```

#### Impact
- Players returning to `/survive` after tabbing out for more than 30 seconds stay at their island location instead of teleporting to Camp.
- Anti-cheat bounds remain intact: the server ignores client-claimed coordinates during idle resume and resumes from its last verified pose.
- No API schema, database schema, or frontend script changes are required.

## Assumptions
- Spatial presence remains process-local in `SurvivePresence` under `SurviveService`'s synchronized monitor.
- `survive-world.js` continues to pause pulses while hidden and resumes pulsing immediately on `visibilitychange` with incrementing `sequence`.
- Local `/music` verification remains excluded on this host because `-MusicMediaToolsRoot` is unavailable.

## Risks
- Risk: A returning client sends a forged teleport coordinate in its first pulse. Mitigation: The resume branch ignores `movement.x()` and `movement.z()` and restores `previous.pose()` or `savedEncounter`.
- Risk: A player reloads the tab after 30 seconds and sends a lower `sequence` number. Mitigation: The resume branch records `movement.sequence()` with `accepted = true` to restore sequence continuity.
- Risk: Changing `permits()` breaks `TALK_WAYSTATION` or legacy text clients. Mitigation: `TALK_WAYSTATION` still requires `activePose()`, untracked clients still return `true`, and unit tests verify both paths.

## Definition of Done
- [x] `SurvivePresence.java` implements tab-out resume without teleporting to Camp within `SESSION_TIMEOUT`.
- [x] Focused JUnit tests cover tab-out resume, visibility exclusion, 2-hour expiry reset, `savedEncounter` precedence, and `permits()` behavior.
- [x] All acceptance criteria pass verification on the committed candidate SHA.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2027-01-01` for project `christopherbell-dev` (baseline `origin/main` at `6bf8e59f9168b829e805c87380b7fa49bd193c25`).
- Owned files are strictly `website/src/main/java/dev/christopherbell/survive/SurvivePresence.java` and `website/src/test/java/dev/christopherbell/survive/`; `README.md` is intentionally left untouched to remain disjoint from parallel tracks.
- Independent combined review verdict: `ready` (0 blockers) on candidate `ed372a1d9395729dcde73e0e28905526276c44ab`.
- Delivered via PR `https://github.com/azurras/christopherbell.dev/pull/1732`, squash-merged as `161add206c325de9763bed3fdb1d46e9e8f26142`.
- Production `/actuator/info` readback confirmed live revision `161add206c325de9763bed3fdb1d46e9e8f26142`.
- External issue closure does not apply (no source GitHub issue).
