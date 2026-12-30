# Spec: Add Back Office runtime telemetry panel

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spec-reviewer-item8` (`ad2b9c3d5c0b3f769ce1e2507dfb68cc4077a3f42f4080e8f0caadf00f47ef51`)
- **Revision:** `86d1419d4478c910f827fb885807bd37119b463d`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`christopherbell.dev-worktrees/.scratch/admin-health-telemetry/implementation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Site administrators have no live runtime telemetry inside the `/back-office` Operations tab. Today they must check server logs or Actuator endpoints outside Back Office to inspect memory, cache efficiency, disk headroom, and database health.

- The `/back-office` Operations tab shows Raising Canes collector health, but exposes no JVM heap, virtual thread, or host storage metrics.
- `CanesBoxTrackerService` and `RestaurantService` maintain in-memory caches (`canesHistory`, `wflToday`, `wflTopLiked`) with no hit, miss, entry count, or refresh timestamp telemetry.
- Back Office exposes no authenticated endpoint returning MongoDB ping latency alongside persistence identity for operational triage.

## Goals
- Expose an admin-only telemetry API returning `Cache-Control: no-store` with JVM, cache, storage, and database snapshots (`R-1`, `R-2`, `R-3`).
- Track thread-safe hit, miss, entry, generation, and refresh-time counters for `canesHistory`, `wflToday`, and `wflTopLiked` without cross-area architecture violations (`R-1`).
- Render a compact Quiet Runtime Telemetry panel inside `#panel-operations` in `/back-office` with automatic load on tab open and manual refresh (`R-4`).

## Non-Goals
- Do not modify `SecurityConfig.java`. Existing default-deny rules already restrict `/api/admin/**` to authenticated callers.
- Do not expose telemetry to anonymous or non-admin users, and do not add public Actuator contributors.
- Do not add charting libraries, npm packages, polling timers, or persistent time-series storage.
- Do not change `/music`, Void/Survive image uploads, or unrelated Back Office tabs.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Define `CacheStats` and `CacheStatsSource` in `dev.christopherbell.libs.cache` (`cbell-lib`) and report thread-safe stats for `canesHistory`, `wflToday`, and `wflTopLiked`. |
| R-2 | Add `AdminTelemetry` models and `AdminTelemetryService` in `dev.christopherbell.admin.health` reporting JVM heap and thread stats, sorted cache stats, filesystem disk headroom (`OK`, `WARN`, `CRITICAL`, `UNAVAILABLE`), and MongoDB ping status, latency ms, and persistence identity. |
| R-3 | Expose `GET /api/admin/telemetry/2026-07-29` in `AdminTelemetryController` guarded by `@PreAuthorize("@permissionService.hasAuthority('ADMIN')")` returning `Response<AdminTelemetry>` with `Cache-Control: no-store`. |
| R-4 | Add `API.admin.telemetry` in `api.js`, create `lib/back-office-telemetry.js`, add the Runtime Telemetry section in `#panel-operations` with Quiet styles in `back-office.css`, and wire auto-load on Operations tab open plus manual refresh in `back-office.js`. |
| R-5 | Update `admin/README.md`, `static/js/README.md`, and `static/css/README.md`, and keep all modular monolith architecture tests passing. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `CacheStats` validates non-blank names, non-negative counts, and bounded `hitRatePercent` (0.0 on zero lookups, rounded to one decimal place). |
| AC-2 | R-1 | `CanesBoxTrackerService` reports `canesHistory` (`2` views when populated) and `RestaurantService` reports `wflToday` and `wflTopLiked`. Locks guard generation and entry reads. `lastRefreshedAt` updates only for non-stale builds, and invalidation bumps generation. |
| AC-3 | R-2 | `AdminTelemetryService` reports JVM stats (with `heapMaxBytes <= 0` guarded), sorted caches, storage thresholds on rounded `usedPercent` (`WARN` >= 75.0, `CRITICAL` >= 85.0, `UNAVAILABLE` if `totalSpace <= 0` or lookup fails), and backend-neutral database status with latency ms. Probe timeouts (2s per probe) and runtime exceptions return `DOWN` with null identity. |
| AC-4 | R-3 | `GET /api/admin/telemetry/2026-07-29` rejects anonymous requests with `403` on the live candidate (or `401` with an invalid credential, and `401` in the MockMvc slice). Non-admin callers get `403`. `ADMIN` callers get `200` with `Cache-Control: no-store` and `success=true`. |
| AC-5 | R-4 | `back-office-telemetry.js` sanitizes dynamic text, maps statuses via explicit allowlists, formats bytes/uptime/percent, handles missing or `UNAVAILABLE` fields, and renders all four sections. |
| AC-6 | R-4 | Opening `/back-office` Operations loads Runtime Telemetry with zero console errors, using a request-sequence guard. Clicking `Refresh telemetry` refreshes live data. Live anonymous requests return `403` (invalid credential returns `401`). |
| AC-7 | R-5 | Package READMEs document telemetry ownership, and `ModularMonolithArchitectureTest` plus full `:website:check` and `:cbell-lib:test` pass without modifying `SecurityConfig.java`. |

## Verification
Verify every criterion on the committed candidate SHA. Use unit, MockMvc, architecture, and JS tests, plus an isolated live candidate run with Playwright.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `CacheStatsTest` covering zero lookups, rounding, and invalid inputs. | PASS | `CacheStatsTest` passed inside full Gradle check (`evidence-v2.jsonl`, exit 0 on `af8c5d7e`). |
| AC-2 | Run `CanesBoxTrackerServiceTest` and `RestaurantServiceTest` covering miss, hit, date rollover (`wflToday`), TTL expiry (`wflTopLiked`), invalidation, and stale-build handling. | PASS | Both suites passed including new cache telemetry and stale-build tests inside full Gradle check on `af8c5d7e`. |
| AC-3 | Run `AdminTelemetryServiceTest` covering JVM fields, sorted caches, storage thresholds/fallback, and database UP/DOWN/exception paths. | PASS | All 12 test executions in `AdminTelemetryServiceTest` passed on `af8c5d7e`. |
| AC-4 | Run `AdminTelemetryControllerTest` (`@WebMvcTest`, `ControllerExceptionHandler`, `ControllerSliceSecurityTestConfig`, `@EnableMethodSecurity`) asserting `401`, `403`, and `200` with `Cache-Control: no-store`. Also call the live endpoint anonymously (`403`), with invalid bearer (`401`), and as admin (`200`). | PASS | MockMvc slice passed (`401`, `403`, `200` + `no-store`). Live candidate returned `403` anonymous, `401` invalid bearer, and `200` `no-store` for admin. |
| AC-5 | Run `node --check` and `./gradlew :website:jsTest` executing `back-office-telemetry.test.js` including XSS escaping and fallback states. | PASS | `node --check` passed on all touched JS files; `:website:jsTest` passed inside full Gradle check on `af8c5d7e`. |
| AC-6 | Start isolated MongoDB `test` candidate via `Start-Candidate.ps1 -StateFile <path> -WithTestAdministrator`. Verify `/back-office` Operations and `Refresh telemetry` in Playwright (desktop dark/light and `390x844` mobile), inspect screenshots and logs, and run `Stop-Candidate.ps1 -StateFile <path>`. | PASS | Playwright passed (`console_errors=0`, `failed_requests=0`, `scrollWidth=390`, `innerWidth=390`, refresh live-updated `Captured:` and heap). Zero errors in logs; teardown left `0` listeners. |
| AC-7 | Run `.\ops\local\Invoke-Gradle.ps1 --no-daemon check` (architecture, Checkstyle, Java, JS, and Pester tests). Verify `git diff` leaves `SecurityConfig.java` unchanged. | PASS | Full `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` exited 0 on `af8c5d7e`; `SecurityConfig.java` is absent from `git diff --name-only origin/main..HEAD`. |

## Architecture

### Current Architecture
- `admin.health` exposes only `DatabaseConnectivityProbe`, `MongoDatabaseConnectivityProbe`, `PersistenceIdentityProbe`, `PersistenceIdentity`, and `DatabaseHealthConfiguration` for Actuator readiness.
- `CanesBoxTrackerService` and `RestaurantService` hold in-memory caches with generation counters but expose no telemetry contract.
- `LegacyModuleDependencyRules` forbids `admin` from importing internals of `canesboxtracker` or `whatsforlunch`, and forbids business areas from importing `admin`.
- `/back-office` Operations tab renders WFL, Location, and Raising Canes collector health panels without runtime JVM, cache, disk, or database telemetry.

```mermaid
flowchart TD
    BackOffice["back-office.js (#panel-operations)"] --> CanesHealth["Canes Collector Health API"]
    AdminHealth["admin.health (readiness only)"] --> DbProbe["DatabaseConnectivityProbe / PersistenceIdentityProbe"]
    CanesSvc["CanesBoxTrackerService (history cache)"]
    WflSvc["RestaurantService (today + topLiked caches)"]
```

### New Architecture
- `cbell-lib` defines `CacheStats` and `CacheStatsSource` in `dev.christopherbell.libs.cache` (an external shared library area allowed by `LegacyModuleDependencyRules`).
- `CanesBoxTrackerService` and `RestaurantService` implement `CacheStatsSource` using `AtomicLong` hit/miss counters and `volatile Instant` refresh timestamps.
- `AdminTelemetryService` in `dev.christopherbell.admin.health` aggregates JVM MXBeans, all injected `CacheStatsSource` beans, `Files.getFileStore` storage stats, and `DatabaseConnectivityProbe` / `PersistenceIdentityProbe` results.
- `AdminTelemetryController` exposes `GET /api/admin/telemetry/2026-07-29` with `@PreAuthorize("@permissionService.hasAuthority('ADMIN')")` and `Cache-Control: no-store`.
- `back-office-telemetry.js` renders the sanitized Runtime Telemetry panel inside `#panel-operations`, wired through `back-office.js` and styled in `back-office.css`.

```mermaid
flowchart TD
    BackOffice["back-office.js + back-office-telemetry.js"] --> API["GET /api/admin/telemetry/2026-07-29 (ADMIN, no-store)"]
    API --> Controller["AdminTelemetryController"]
    Controller --> Service["AdminTelemetryService"]
    Service --> Jvm["ManagementFactory MXBeans"]
    Service --> Disk["Files.getFileStore (safe fallback)"]
    Service --> DbProbe["DatabaseConnectivityProbe / PersistenceIdentityProbe"]
    Service --> CachePort["List<CacheStatsSource> (cbell-lib)"]
    CanesSvc["CanesBoxTrackerService"] -. implements .-> CachePort
    WflSvc["RestaurantService"] -. implements .-> CachePort
```

#### Impact
- Administrators gain live JVM, cache, storage, and MongoDB visibility inside `/back-office` Operations.
- Public and non-admin callers experience zero behavior change; `/api/admin/telemetry/2026-07-29` rejects unauthorized calls.
- Putting `CacheStats` and `CacheStatsSource` in `cbell-lib` preserves modular monolith boundaries with zero new ArchUnit exceptions.

## Assumptions
- `SecurityConfig.java` already denies anonymous requests to `/api/admin/**` via `.anyRequest().authenticated()` and excludes `/api/` from `isPublicHtmlFallback`.
- `APIVersion.V20260729` is the active version constant for new endpoints in this repository, so `APIVersion.java` needs no modification.
- Local candidate verification uses `ops\local\Start-Candidate.ps1 -WithTestAdministrator` against an isolated MongoDB `test` database.
- Storage path defaults to the application working directory (`.`) unless overridden by `app.telemetry.storage-path`.

## Risks
- Cross-area package imports can fail `ModularMonolithArchitectureTest`. Mitigation: place `CacheStats` and `CacheStatsSource` in `dev.christopherbell.libs.cache` and inject `List<CacheStatsSource>`.
- `Files.getFileStore` or MXBean heap max (`-1`) can fail or return negative percentages on edge platforms. Mitigation: validate bounds, clamp percentages to `0..100`, and fall back to `UNAVAILABLE` on storage lookup failures.
- Probe exceptions or slow pings can leak diagnostics or block requests. Mitigation: use a two-second timeout per probe (4s total), catch runtime failures, log server-side, and return `DOWN` with null identity.
- Unescaped fields in HTML rendering can introduce XSS risks. Mitigation: pass every rendered string through `sanitize` and cover XSS payloads in `back-office-telemetry.test.js`.
- Parallel work on Item 5 owns `SecurityConfig.java`. Mitigation: make zero edits to `SecurityConfig.java`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `SecurityConfig.java` remains untouched.
- [x] Owned runtime candidate servers and disposable MongoDB are stopped with zero leftover listeners.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev` (Item 8, `mgr-admin-telemetry`).
- Base commit: `f1adb67e3cf1206ec4620918bedab4d257b32bcd` (`origin/main`).
- Worktree: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\admin-health-telemetry` on branch `work/admin-health-telemetry`.
- Note: `Start-Candidate.ps1` uses `-WithTestAdministrator` (no `-EnableSharedFolder` switch exists in this script revision; verified by reading `ops\local\Start-Candidate.ps1`).
- Prior spec fingerprint before review B-1 revision: `acd0df87189b03a991260c173f32cbb7b7f8d2d67e81229b43255d1d7a1c624c`.
- Spec revision addresses `spec-reviewer-item8` B-1 (live anonymous `403` vs invalid credential `401` vs MockMvc slice `401`) and all 7 non-blocking warnings.
- JVM telemetry reports `liveThreadCount` from `ThreadMXBean` (platform threads) and `virtualThreadsEnabled` from `spring.threads.virtual.enabled`.
- Storage telemetry computes `usedBytes = max(0, totalSpace - usableSpace)` and rounds `usedPercent` to one decimal place before threshold comparison.
- `wflTopLiked` counts entries currently stored in the LRU map (lazy expiry on lookup); `wflToday` counts `1` when cached for today else `0`; `canesHistory` counts `2` cached views (`FULL` and `SUMMARY`) when populated else `0`.
- Mobile screenshot verification caught `390px` horizontal overflow caused by CSS grid blowout; fixed with `grid-template-columns: minmax(0, 1fr)` on `.operations-grid` and mobile `.admin-dashboard-grid`, `min-width: 0` on `.operation-panel` and `.telemetry-caches`, and `max-width: 100%; overflow-x: auto` on `.telemetry-cache-wrap`. Re-verified on `af8c5d7ec840fd222335453cc29e96209a306286`.
- Local `AdminTelemetryControllerTest` lives in `dev.christopherbell.admin` (matching `AdminActivityControllerTest`) to avoid colliding with `DatabaseHealthHttpSecurityIntegrationTest.TestApplication` inside `admin.health`, and imports `ControllerSliceMethodSecurityTestConfig`.
- Combined implementation + evidence review: `combined-reviewer-item8` returned `ready` with `0` blockers on `af8c5d7ec840fd222335453cc29e96209a306286` (fingerprint `ad2b9c3d5c0b3f769ce1e2507dfb68cc4077a3f42f4080e8f0caadf00f47ef51`). Non-blocking notes: `back-office.js` refresh button re-enable on overlapping tab switches; `wflToday` entry count is `cachedTodayPicks == null ? 0 : 1` (lazy rollover); `AdminTelemetryService` null element filter; full Gradle output truncated after ~225 KB in `evidence-v2.jsonl`.
- CodeQL delta commit `79b496955f116405e069dac4c08c814915b6ab6f` changed only `website/src/test/js/back-office-telemetry.test.js` (replaced HTML regex assertions with literal `includes` checks). Re-ran `node --test`, `:website:jsTest`, `:website:bootBuildInfo`, `:website:bootJar`, and live candidate Playwright smoke on `79b496955f116405e069dac4c08c814915b6ab6f` (zero runtime code changed since `af8c5d7e`).
- Updated branch onto `origin/main` (`c4aaa44d0f934da69a9dd150125254c69de10387`, PR #1720 + PR #1721) at merge commit `86d1419d4478c910f827fb885807bd37119b463d` with zero file overlap and exact raw diff match (`d4bd20ccc65f75126f1b84881e7c93a323f5e839`). Re-ran full `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` and live candidate smoke (`/actuator/info` = `0.0.0-dev.86d1419d4478c910f827fb885807bd37119b463d`, readiness `UP`, anon `403`, invalid bearer `401`, admin `200` `no-store`, Playwright pass, `0` leftover listeners).
- Outcome: PR #1722 merged verified head `86d1419d4478c910f827fb885807bd37119b463d` (prior `af8c5d7e`, CodeQL fix `79b49695`) as `f86c84db9301e1fce9dd413c19e4a96b60dbc46c` (`f86c84d`). Production readback confirmed live revision `f86c84d`.
- Reviews: spec `85fab32b-1ee8-43c1-9c01-61b4b95cd277` (`ready`, 0 blockers); combined `df9ca2ba-15b0-473b-834c-041901d16786` (`ready`, 0 blockers); CodeQL delta `a7a3e79e-1e2b-4bb9-8588-07ef1ea50dd0` (`ready`, 0 blockers); merge delta `8b5abd80-7441-4c4c-97d6-2d06faad2489` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-29-19-54-christopherbell-dev-back-office-runtime-telemetry-panel.md`.
