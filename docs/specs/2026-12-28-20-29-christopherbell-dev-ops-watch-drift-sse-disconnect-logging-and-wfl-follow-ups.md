# Spec: Ops watch drift, SSE disconnect logging, and WFL follow-ups

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-236c8ece-1f39-4d28-b311-8d6879e4c03b` (`5b916b62fc0db71dff33281ecddd1e0cabe546b7446352951832a3a4141dd6fe`)
- **Revision:** `df27e8af616ce7c508454d6e68d8195c94646ee6`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\ops-polish-cleanup\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Three small operational and polish gaps exist on `origin/main` (`684ba5f1cb622cc7362c09aae8cacfc7b5147bbc`).

- Production Watch waits 45 minutes before alerting on deploy lag. Its script description still names the removed `blog` route instead of `Void`.
- `ControllerExceptionHandler` catches SSE client-disconnect exceptions through its generic `Exception` handler. Disconnected clients log noisy `ERROR` stack traces instead of `DEBUG`.
- WFL `resetQuickFilters()` resets `selectedRadiusMiles` to `15`. It overwrites a user's saved `20` mile radius preference.
- `RestaurantServiceTest` invalid-radius tests verify only `InvalidRequestException` type. They do not verify the validation error message.

## Goals
- Tighten deploy-drift alerting to 20 minutes and fix stale route prose in `Test-ProductionSite.ps1` (`R-1`).
- Log SSE client disconnects at `DEBUG` without stack traces while preserving `ERROR` handling for real 5xx serialization failures (`R-2`).
- Preserve saved and chosen radius preferences during WFL quick-filter reset (`R-3`).
- Verify invalid-radius exception messages in `RestaurantServiceTest` (`R-4`).

## Non-Goals
- Do not modify workflow action pins such as `actions/checkout` in `.github/workflows/production-watch.yml`.
- Do not remove `/void` from `Test-ProductionSite.ps1` because `VoidViewController` still serves `/void` on `origin/main`.
- Do not modify databases, migrations, manifests, or files outside the nine assigned owned paths.
- Do not touch `C:\Users\Christopher\Developer\christopherbell.dev` or `A:/Projects/christopherbell.dev-worktrees/prod-tools`.
- Do not merge the pull request or delete the `ops-polish-cleanup` worktree.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Set `DeployLagThresholdMinutes` default to `20` in `.github/scripts/Test-ProductionSite.ps1`, pass `-DeployLagThresholdMinutes 20` in `.github/workflows/production-watch.yml`, replace the stale `blog` reference with `Void` in the script description, and keep active probes `/actuator/health/readiness`, `/`, `/void`, and `/actuator/info`. |
| R-2 | Update `ControllerExceptionHandler` to handle `AsyncRequestNotUsableException` and disconnect-caused `HttpMessageNotWritableException` at `DEBUG` without stack traces or JSON body writes, while keeping HTTP `500` `INTERNAL_SERVER_ERROR` JSON responses and `ERROR` stack-trace logging for genuine serialization failures. |
| R-3 | Update WFL quick-filter reset logic in `wfl-ui.js` and `whats-for-lunch.js` so `resetQuickFilters()` clears `quickCuisine` and `quickPriceTier` and restores the user's preferred radius (such as `20` miles) instead of forcing `15`. |
| R-4 | Update invalid-radius tests in `RestaurantServiceTest.java` to assert the exact error message `"Radius must be one of: 1, 3, 5, 10, 15, or 20 miles."`. |
| R-5 | Keep the build, test, Checkstyle, and isolated local runtime checks green across all changes with clean teardown. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `Test-ProductionSite.ps1` defaults `DeployLagThresholdMinutes` to `20`, describes `Void` instead of `blog`, and keeps probes `/actuator/health/readiness`, `/`, `/void`, and `/actuator/info`. `production-watch.yml` passes `-DeployLagThresholdMinutes 20` and keeps its `actions/checkout` pin. |
| AC-2 | R-1 | Pester tests in `Test-ProductionSite.Tests.ps1` pass with `DeployLagThresholdMinutes` `20`. Tests prove 20 minutes passes, 21 minutes fails, and the default is `20`. |
| AC-3 | R-2 | `ControllerExceptionHandler` logs `AsyncRequestNotUsableException` and disconnect-caused `HttpMessageNotWritableException` at `DEBUG` with no throwable or body write. Non-disconnect `HttpMessageNotWritableException` still logs at `ERROR` with throwable and HTTP `500`. |
| AC-4 | R-3 | `resetQuickFilterState` in `wfl-ui.js` clears quick filters and preserves valid radii (`20` stays `20`; invalid falls back to `15`). `whats-for-lunch.js` uses it, and `wfl-ui.test.js` passes. |
| AC-5 | R-4 | Both invalid-radius tests in `RestaurantServiceTest.java` assert the exact message `"Radius must be one of: 1, 3, 5, 10, 15, or 20 miles."` and pass. |
| AC-6 | R-5 | Gradle `:cbell-lib:check :website:check :website:bootBuildInfo :website:bootJar` passes, including `GitHubAutomationConfigurationTest`, JavaScript tests, and Checkstyle. |
| AC-7 | R-5 | Local isolated MongoDB `test` candidate passes `/wfl` Playwright smoke checks with `20` mile reset persistence and zero console or HTTP errors. An SSE disconnect probe produces zero `ERROR` stack traces, and `Stop-Candidate.ps1` leaves zero listeners. |

## Verification
Run targeted unit checks, full module verification, and isolated local runtime checks on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect diff on `Test-ProductionSite.ps1` and `production-watch.yml`, then run `GitHubAutomationConfigurationTest`. | PASS | `Test-ProductionSite.ps1` defaults to `20` and describes `Void` instead of `blog`, keeping `/actuator/health/readiness`, `/`, `/void`, and `/actuator/info`. `production-watch.yml` passes `-DeployLagThresholdMinutes 20` and keeps `actions/checkout` pinned. `GitHubAutomationConfigurationTest` and `/void` HTTP `200` probe passed on `df27e8af616ce7c508454d6e68d8195c94646ee6`. |
| AC-2 | Run Pester 5 on `.github/scripts/tests/Test-ProductionSite.Tests.ps1` including default-value and 20-vs-21 minute boundary cases. | PASS | Pester 5.9.0 passed 27/27 tests (0 failed), including parameter default `20`, 20-minute pass, and 21-minute failure. |
| AC-3 | Run `ControllerExceptionHandlerTest` covering `AsyncRequestNotUsableException`, disconnect causes, cyclic cause chain, and genuine 5xx `HttpMessageNotWritableException`. | PASS | `ControllerExceptionHandlerTest` passed all cases in `:cbell-lib:check` (direct `AsyncRequestNotUsableException`, wrapped disconnect causes, cyclic non-disconnect cause, unrelated `IOException`, cause-less 500). Candidate log check confirmed zero `ERROR` or SSE exception lines. |
| AC-4 | Run `node --check` on touched JS files and `:website:jsTest` covering `wfl-ui.test.js` `20` mile preservation and fallback cases. | PASS | `node --check` passed on all three JS files. `node --test wfl-ui.test.js` passed 8/8 tests, and `:website:jsTest` passed in Gradle `:website:check`. |
| AC-5 | Run `RestaurantServiceTest` via Gradle and verify both invalid-radius message assertions execute and pass. | PASS | Both `testGetNearbyLunchPicks_whenRadiusInvalid_ThrowsInvalidRequestException` and `testUpdateMyPreferences_whenRadiusInvalid_ThrowsInvalidRequestException` assert `"Radius must be one of: 1, 3, 5, 10, 15, or 20 miles."` and passed in `:website:check`. |
| AC-6 | Run `.\ops\local\Invoke-Gradle.ps1 :cbell-lib:check :website:check :website:bootBuildInfo :website:bootJar`. | PASS | Full incremental Gradle check and `bootJar` build exited `0` (Checkstyle, unit tests, JS tests, `bootBuildInfo`, `bootJar`). |
| AC-7 | Run `Start-Candidate.ps1 -WithTestAdministrator`, execute Playwright `/wfl` smoke check and `/api/posts/2026-07-29/stream` SSE disconnect probe, inspect candidate logs, and confirm zero listeners after `Stop-Candidate.ps1`. | PASS | Isolated MongoDB `test` candidate reached readiness `UP` (`64674`/`64673`) and `/void` returned `200`. Playwright verified `20` mile reset persistence and `Filters (1)` with 0 errors across desktop dark/light and `390x844` mobile views. Three abrupt SSE disconnects produced `0` `ERROR` log lines. `Stop-Candidate.ps1` reported `0` listeners on both ports. |

## Architecture

### Current Architecture
- `production-watch.yml` invokes `Test-ProductionSite.ps1` with its `45` minute default lag threshold.
- `ControllerExceptionHandler` maps only four framework request exceptions and logs all other exceptions at `ERROR` with HTTP `500`.
- `whats-for-lunch.js` tracks `selectedRadiusMiles` in one variable and resets it directly to `DEFAULT_RADIUS_MILES` (`15`) in `resetQuickFilters()`.
- `RestaurantServiceTest` asserts only the `InvalidRequestException` class for invalid radius inputs.

```mermaid
flowchart TD
    Watch["production-watch.yml"] --> Script["Test-ProductionSite.ps1 (45m default)"]
    Sse["SSE client disconnect"] --> Handler["ControllerExceptionHandler generic catch (ERROR 500)"]
    Reset["WFL quick-filter reset"] --> Radius["selectedRadiusMiles = 15"]
```

### New Architecture
- `production-watch.yml` explicitly passes `-DeployLagThresholdMinutes 20` and `Test-ProductionSite.ps1` defaults to `20`.
- `ControllerExceptionHandler` handles `AsyncRequestNotUsableException` directly and classifies `HttpMessageNotWritableException` causes via a cycle-safe `isClientDisconnect` helper.
- `wfl-ui.js` exports `resetQuickFilterState(preferredRadiusMiles, allowedRadii)` and `whats-for-lunch.js` tracks `preferredRadiusMiles` separately from temporary quick-filter overrides.
- `RestaurantServiceTest` asserts exact invalid-radius exception messages.

```mermaid
flowchart TD
    Watch["production-watch.yml (-DeployLagThresholdMinutes 20)"] --> Script["Test-ProductionSite.ps1 (20m default)"]
    Sse["SSE client disconnect"] --> Handler["ControllerExceptionHandler disconnect path (DEBUG, no body)"]
    WriteErr["Genuine HttpMessageNotWritableException"] --> Err500["ERROR + HTTP 500 envelope"]
    Reset["WFL quick-filter reset"] --> Helper["resetQuickFilterState(preferredRadiusMiles)"]
```

#### Impact
- Production drift alerts fire 25 minutes earlier without changing probed routes or workflow action pins.
- Aborted SSE connections stop producing false `ERROR` stack traces in server logs while genuine serialization failures stay loud at `ERROR` and HTTP `500`.
- WFL keeps a user's `20` mile radius preference when quick filters reset.
- No database, schema, API route, or authentication changes occur.

## Assumptions
- `VoidViewController` remains active on `origin/main` (`684ba5f1`), so `/void` stays in the Production Watch probe list.
- Spring Boot 4.1 (`spring-web`) provides `AsyncRequestNotUsableException` and `HttpMessageNotWritableException` on `cbell-lib`'s classpath.
- Pester 5.9.0 is installed locally and runs `.github/scripts/tests/Test-ProductionSite.Tests.ps1`.
- Shared Playwright venv at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` is ready for browser smoke verification.

## Risks
- Overly broad disconnect matching hides real serialization errors. Mitigation: restrict matching to `AsyncRequestNotUsableException`, `ClientAbortException`, `EofException`, and specific disconnect `IOException` messages. Test unrelated `IOException` and `IllegalStateException` causes stay `ERROR` HTTP `500`.
- Cause-chain cycles loop forever during traversal. Mitigation: track visited throwables with an identity set during traversal.
- Returning a JSON body on a closed SSE response raises a secondary write failure. Mitigation: return nothing (`void` / `null`) on disconnect paths.
- Local `/wfl` smoke check cannot verify saved preferences without login. Mitigation: authenticate with the test administrator account, save `20` miles, apply a quick filter, click reset, and assert `20` miles persists.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Only the nine owned files are modified.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Local verification report is rendered, saved, and validated under `.git/builder-evidence/`.
- [x] `preflight_spoke_pr.py --fetch` passes against the staged spec and verified head SHA.
- [x] Branch `work/ops-polish-cleanup` is pushed and its PR against `main` is opened without merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: assignment `mgr-ops-polish-cleanup` on `2026-12-28` from `origin/main` (`684ba5f1cb622cc7362c09aae8cacfc7b5147bbc`).
- Base inspection confirmed `/void` is still served by `VoidViewController`, while `Test-ProductionSite.ps1` line 6 had a stale `blog` reference.
- Base inspection confirmed Pester 5.9.0 is available in `C:\Users\Christopher\Documents\PowerShell\Modules\Pester\5.9.0`.
- Step 2 independent review (`236c8ece-1f39-4d28-b311-8d6879e4c03b`) returned `ready` with 0 blockers on fingerprint `5b916b62fc0db71dff33281ecddd1e0cabe546b7446352951832a3a4141dd6fe`.
- Review warnings incorporated: ZIP-mode `resetQuickFilters()` re-fetches when radius changes, `preferredRadiusMiles` stays separated from quick-chip `selectedRadiusMiles` across panel/save/badge, and disconnect matching uses null-safe messages plus FQCNs.
- Step 5 combined review (`ceddfd19-d4d8-48bb-b4f3-a646a08814c3`) returned `ready` with 0 blockers on `5139c7d59b4697403a757a06e88e7eba10ac5516`. One minor non-blocking warning noted duplicate `DEFAULT_RADIUS_MILES`/`RADIUS_OPTIONS` constants in `whats-for-lunch.js`.
- PR #1709 opened without merging: `https://github.com/azurras/christopherbell.dev/pull/1709`.
- Merged `origin/main` (`808a0c8e581294f6339e5cae604972fa6fb46cee`, PR #1708 *Retire Void Explore*) into `work/ops-polish-cleanup` cleanly as `df27e8af616ce7c508454d6e68d8195c94646ee6` with zero manifest/migration diff and unchanged 9-file diff. Re-verified Pester, JS, Gradle, and isolated runtime checks on `df27e8af616ce7c508454d6e68d8195c94646ee6`.
- Outcome: PR #1709 (`https://github.com/azurras/christopherbell.dev/pull/1709`) passed CI and merged verified head `df27e8af616ce7c508454d6e68d8195c94646ee6` as `38af3bdd4f4acfcad9506361ed65f7d546372d39`. Production readback confirmed revision `38af3bd`.
