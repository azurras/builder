# Spec: Cache Canes history and WFL public reads with ETags

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spec-reviewer-canes-wfl` (`f319b1f52c20522ea67f514dc1aab0703412ca0db8de88b956869bee8c5028c1`)
- **Revision:** `21dc0397775c2a8a1260e03d66034a7df91b2178`
- **Last Updated:** `2026-12-29`
- **Source Repo:** https://github.com/azurras/christopherbell.dev.git
- **Implementation Plan:** `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\perf-canes-wfl-caching\implementation-plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation

Two public read endpoints recompute responses from MongoDB on every request and return `no-store` without HTTP validators.

- `GET /api/canes-box-tracker/2026-06-04/history` sends about 989 KB uncompressed (62.9 KB Brotli) and takes 570 to 695 ms.
- Historical non-latest weeks include large `storeSamples` arrays that initial page render does not display.
- `GET /api/whatsforlunch/restaurant/2026-05-17/today` takes about 397 ms for 679 bytes.
- `getTodaysLunchPicks()` calls `getSupportedMetroRestaurants()` unconditionally, which runs `restaurantRepository.findAll()` even when today already has enough picks.
- Neither endpoint emits an `ETag` or handles `If-None-Match` with HTTP 304.

## Goals

- Cache full and summary Raising Cane's history views with deterministic weak ETags (R-1, R-2, R-3).
- Add `?view=summary`, public caching headers, and HTTP 304 handling to the history endpoint (R-4).
- Fetch `?view=summary` on initial page load and fetch full history lazily on demand (R-5).
- Cache unpersonalized WFL today picks and top-liked lists with invalidation and scan reduction (R-6).
- Emit public cache headers and HTTP 304 only for anonymous WFL public reads, keeping authenticated responses `no-store` (R-7).
- Audit all `restaurantRepository.findAll()` calls in `RestaurantService` without schema or repository port edits (R-8).

## Non-Goals

- Do not edit `DomainCollectionManifest.java`, migrations `V001..V015`, `application.yml`, `SecurityConfig.java`, `prod-tools`, or `survive`.
- Do not edit `RestaurantRepository.java` or `MongoRestaurantRepository.java` because both lie outside owned paths.
- Do not cache personalized, authenticated, favorite, preference, or session responses.
- Do not change the default `GET /api/canes-box-tracker/2026-06-04/history` payload shape.
- Do not change `buildCanesBoxCsv` output or remove any named export from `canes-box-tracker.js`.
- Do not add Void or Survive image uploads or verify `/music`.

## Requirements

| ID | Requirement |
|---|---|
| R-1 | `CanesBoxTrackerService` caches full and summary `CanesBoxTrackerHistory` views in memory with deterministic weak ETags and generation-guarded concurrency safety. |
| R-2 | The summary view keeps the full `latest` snapshot including `storeSamples` and sets `storeSamples` to `null` on non-latest historical weeks while keeping all prices, counts, and metadata. |
| R-3 | Every write path in `CanesBoxTrackerService` (`collectWeek`, `collectCurrentWeek`, `collectCurrentWeekForAdmin`, `approveMetroPrice`, `rejectMetroPrice`, `recordManualVerifiedPrice`) invalidates the history cache after saving. |
| R-4 | `GET /api/canes-box-tracker/2026-06-04/history` accepts optional `view` (trimmed, case-insensitive `summary`, `full`, or blank/null as `full`). Unknown values return HTTP 400. Valid responses emit `ETag` and `Cache-Control: public, max-age=60, stale-while-revalidate=300` and return HTTP 304 for matching `If-None-Match`. |
| R-5 | `lib/api.js` and `canes-box-tracker.js` fetch `?view=summary` on initial render. They lazily fetch full `/history` once for historical CSV/JSON exports or expanded JSON preview. All 49 named exports and unfiltered `buildCanesBoxCsv` stay intact. |
| R-6 | `RestaurantService` caches unpersonalized today picks by `LocalDate` and top-liked lists by clamped limit (1 to 50, 60 s TTL, max 50 entries). Cached `RestaurantDetail` items stay unpersonalized (`myVote = null`, `myFavorite = false`) and reads return defensive copies. Both caches use weak ETags, invalidate on writes (including loop `finally` blocks), and skip `getSupportedMetroRestaurants()` when `picks.size() >= dailyPickCount()`. |
| R-7 | Anonymous `GET /today` and `GET /top-liked` emit `ETag`, `Cache-Control: public, max-age=60, stale-while-revalidate=300`, `Vary: Authorization, Cookie`, and HTTP 304 for matching `If-None-Match`. Authenticated calls ignore `If-None-Match` and return HTTP 200 with `Cache-Control: no-store` and no `ETag`. Favorite, preference, and session endpoints include `no-store`. |
| R-8 | Audit all `restaurantRepository.findAll()` calls in `RestaurantService` and document why remaining fallback or refresh scans stay unchanged without editing repository interfaces, `DomainCollectionManifest.java`, or migrations `V001..V015`. |

## Acceptance Criteria

| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Repeated `getCachedHistory(FULL)` and `getCachedHistory(SUMMARY)` calls hit the in-memory cache with one repository read and return identical deterministic weak ETags (`W/"..."`). |
| AC-2 | R-2 | Summary history creates detached copies with `latest` and last-week `storeSamples` intact and earlier weeks' `storeSamples` set to `null`. It preserves prices, counts, and metadata, and handles empty history (`latest == null`, `weeks == []`). |
| AC-3 | R-3 | Writes via `collectWeek`, `collectCurrentWeek`, `collectCurrentWeekForAdmin`, `approveMetroPrice`, `rejectMetroPrice`, and `recordManualVerifiedPrice` invalidate the cache and change the ETag on the next read. A concurrent stale read never poisons a newer generation. |
| AC-4 | R-4 | `GET /history`, `?view=`, `?view=full`, and `?view=SUMMARY` return HTTP 200 with `ETag` and `Cache-Control: public, max-age=60, stale-while-revalidate=300`. Matching `If-None-Match` (weak, strong, list, or `*`) returns HTTP 304 with the same headers and empty body. Unknown `view` returns HTTP 400. |
| AC-5 | R-5 | Initial `/canes-box-tracker` load requests `?view=summary` only. Expanding raw JSON preview or clicking historical CSV/JSON export fetches full `/history` once and reuses it. Failed lazy loads retry cleanly. All 49 named exports and byte-identical `buildCanesBoxCsv` stay intact. |
| AC-6 | R-6 | Anonymous `getCachedTodaysLunchPicks()` caches cleanly (including cold start) without calling `getSupportedMetroRestaurants()` when `picks.size() >= dailyPickCount()`. `getCachedTopLikedRestaurants(limit)` clamps to 1..50, caps at 50 entries, expires after 60 s via `Clock`, and returns deterministic weak ETags. Defensively copied `RestaurantDetail` items prevent caller-field mutation of cache entries. Writes (including partial loops) invalidate affected caches. |
| AC-7 | R-7 | Anonymous `GET /today` and `GET /top-liked` return `ETag`, `Cache-Control: public, max-age=60, stale-while-revalidate=300`, `Vary: Authorization, Cookie`, and HTTP 304 on matching `If-None-Match`. Authenticated calls ignore `If-None-Match` (including `*`) and return HTTP 200 with `Cache-Control: no-store`, no `ETag`, and caller-specific `myVote`/`myFavorite`. `/favorites`, `/preferences`, and `/sessions` include `no-store`. |
| AC-8 | R-8 | All `restaurantRepository.findAll()` call sites in `RestaurantService` are audited and documented. `DomainCollectionManifest.java`, migrations `V001..V015`, `RestaurantRepository.java`, and `MongoRestaurantRepository.java` remain unmodified. |

## Verification

Verification runs unit, MVC, and JS tests plus an incremental Gradle build. It then tests an isolated `db=test` candidate with curl and Playwright before clean teardown.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Unit tests in `CanesBoxTrackerServiceTest` for cache hit count and weak ETag determinism. | PASS | `cachedHistoryServesFullAndSummaryFromSingleReadWithWeakEtags` passed (1 repo read, stable weak ETags). |
| AC-2 | Unit tests in `CanesBoxTrackerServiceTest` comparing full and summary history snapshots; live curl payload size comparison. | PASS | Unit tests verified detached summary copies, `latest` kept, empty history safe. Modeled 20w x 50m x 3s payload shrank 1,421,864 B to 773,774 B (-45.6%) and 36,266 B to 11,719 B gzip (-67.7%). Live 1-week candidate returned 1,940 B for both views because the single week is `latest`. |
| AC-3 | Unit tests in `CanesBoxTrackerServiceTest` verifying invalidation on every write path and stale-generation non-poisoning. | PASS | `everyCanesWritePathInvalidatesHistoryCacheAndChangesEtag` and `concurrentStaleReadDoesNotPoisonNewerCacheGeneration` passed; live manual-price POST rotated ETag. |
| AC-4 | MockMvc tests in `CanesBoxTrackerControllerTest` plus live curl checks on isolated candidate for `200`, `304`, `400`, `ETag`, and `Cache-Control`. | PASS | MockMvc and live curl on `2af63235` returned `200`/`304`/`400`, weak/strong/`*` matches, empty 304 body, and `Cache-Control: public, max-age=60, stale-while-revalidate=300`. |
| AC-5 | Node tests in `canes-box-tracker.test.js` plus Playwright checks on `/canes-box-tracker` verifying initial `?view=summary` request, lazy full `/history` fetch, tabs, and Metro Inspector. | PASS | 54/54 Node tests passed. Playwright saw `?view=summary` only on load, 1 full `/history` call on preview expand, reused on Historical JSON export, 0 console/HTTP/overflow errors, 0 log errors. |
| AC-6 | Unit tests in `RestaurantServiceTest` covering today cache hit, short-circuit scan skip, top-liked clamping/TTL/bound, and invalidation on every write path. | PASS | Full JUnit suite passed (1,316 tests, 0 failures). Verified today cache hit without `findAll()`, cold-start caching, 1..50 clamp, 60 s TTL, 50-entry bound, defensive copies, and loop `finally` invalidation. |
| AC-7 | MockMvc tests in `RestaurantControllerTest` and `RestaurantControllerMemberSecurityTest` plus live curl checks for anonymous `200`/`304` and authenticated `no-store`. | PASS | Live curl confirmed anonymous `/today` and `/top-liked` returned `ETag`, `Cache-Control: public, max-age=60, stale-while-revalidate=300`, `Vary: Authorization, Cookie`, and `304`. Authenticated calls with `If-None-Match: *` returned `200`, `no-store`, no `ETag`, and caller `myVote=UP` while anon stayed null. `/favorites`, `/preferences`, and `/sessions` returned `no-store`. |
| AC-8 | Diff inspection confirming zero edits to manifest, migrations, or repository ports plus documented `findAll()` audit in Implementation Notes. | PASS | `git diff --stat` touched 12 owned files only. Manifest, migrations `V001..V015`, `RestaurantRepository.java`, and `MongoRestaurantRepository.java` stayed unmodified. |

## Architecture

### Current Architecture

- `CanesBoxTrackerController.getHistory()` calls `CanesBoxTrackerService.getHistory()`, which queries all Mongo snapshots and recalculates every week on each call.
- `canes-box-tracker.js` fetches the full `/history` payload on initial page load.
- `RestaurantController.getTodaysLunchPicks()` and `getTopLikedRestaurants()` call `RestaurantService` with no cache and return `no-store`.
- `RestaurantService.getTodaysLunchPicks()` calls `getSupportedMetroRestaurants()` (`restaurantRepository.findAll()`) even when today already has enough picks.

```mermaid
flowchart LR
  Browser[Browser] --> CanesCtrl[CanesBoxTrackerController]
  CanesCtrl --> CanesSvc[CanesBoxTrackerService]
  CanesSvc --> CanesDb[(MongoDB snapshots)]
  Browser --> WflCtrl[RestaurantController]
  WflCtrl --> WflSvc[RestaurantService]
  WflSvc --> WflDb[(MongoDB restaurants & votes)]
```

### New Architecture

- `CanesBoxTrackerService` holds a generation-guarded `HistoryCacheSnapshot` with both `full` and `summary` views plus deterministic weak ETags.
- `CanesBoxTrackerController` selects `FULL` or `SUMMARY`, sets `Cache-Control: public, max-age=60, stale-while-revalidate=300` and `ETag`, and returns HTTP 304 on matching `If-None-Match`.
- `canes-box-tracker.js` loads `?view=summary` on page start and lazily loads full `/history` once via a shared loader when exporting historical CSV/JSON or opening raw JSON preview.
- `RestaurantService` caches unpersonalized `DailyLunchPicks` details by `LocalDate` and top-liked details by clamped limit (60 s TTL, max 50 entries). It overlays per-user `myVote`/`myFavorite` only for authenticated callers.
- `RestaurantController` emits public cache headers, `Vary: Authorization, Cookie`, and HTTP 304 only when `cacheable` is `true` (anonymous caller). Authenticated responses ignore `If-None-Match` and emit `Cache-Control: no-store`.

```mermaid
flowchart LR
  Browser[Browser] --> CanesCtrl[CanesBoxTrackerController]
  CanesCtrl -->|ETag / 304| CanesCache[HistoryCacheSnapshot: full + summary]
  CanesCache --> CanesDb[(MongoDB snapshots)]
  Browser --> WflCtrl[RestaurantController]
  WflCtrl -->|anon: ETag / 304| WflCache[Public WFL caches]
  WflCtrl -->|auth: no-store + user overlay| WflSvc[RestaurantService]
  WflCache --> WflDb[(MongoDB restaurants & votes)]
```

#### Impact

- Initial `/canes-box-tracker` payload drops sharply because non-latest historical `storeSamples` are omitted.
- Repeated public GET requests for Cane's history, WFL today picks, and WFL top-liked lists avoid MongoDB reads and return HTTP 304 when unchanged.
- Per-user vote and favorite state never enters a shared cache or receives `public` cache headers.
- All owned changes stay within the assigned Java and JS paths.

## Assumptions

- `tools.jackson.databind.json.JsonMapper` is available in Spring Boot 4.1 for deterministic ETag serialization.
- `Clock` is injected in both `CanesBoxTrackerService` and `RestaurantService` so TTL and date rollover tests run deterministically.
- `Start-Candidate.ps1 -WithTestAdministrator` runs the isolated `db=test` candidate on Windows without `-EnableSharedFolder` on this branch.
- `PermissionService` / `CurrentAccountPort.currentAccountId()` throws `IllegalStateException` for anonymous requests, matching existing `selfId()`.

## Risks

- Concurrent write during an uncached read can store stale data if unguarded. Mitigation: bump a synchronized generation counter on every invalidation and commit built snapshots only when the generation matches.
- Caching or mutating personalized `myVote`/`myFavorite` on shared `RestaurantDetail` instances leaks user data. Mitigation: cache unpersonalized public copies (`myVote = null`, `myFavorite = false`), copy each item before returning or overlaying caller fields, emit `Vary: Authorization, Cookie` on anonymous responses, and ignore `If-None-Match` with `Cache-Control: no-store` on authenticated responses.
- Returning `storeSamples: null` for historical weeks can break summary analytics. Mitigation: `latest` keeps full `storeSamples`, and historical analytics (`canesBoxPriceMovers`, `canesBoxMetroTrend`, `canesBoxMarketSummary`) use prices, `sampleCount`, `minPrice`, and `maxPrice`.
- Changing `RestaurantService.findRestaurantByNormalizedName()` would break existing tests expecting the legacy `findAll()` fallback. Mitigation: retain the fallback and document it in the audit.
- Existing `CanesBoxTrackerControllerTest` and `RestaurantController*Test` mock the old service signatures. Mitigation: update those mocks inside owned test paths and keep `getHistory()`, `getTodaysLunchPicks()`, and `getTopLikedRestaurants(Integer)` intact for backward compatibility.

## Definition of Done

- [x] Step 2 independent spec review verdict is `ready` with 0 blockers.
- [x] All code and tests for R-1 through R-8 are implemented within owned paths only.
- [x] Incremental `.\ops\local\Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar` passes.
- [x] Isolated `db=test` runtime check passes live curl `ETag` / `304` / `Cache-Control` / `?view=summary` checks.
- [x] Playwright smoke check passes on `/canes-box-tracker` and `/wfl` with 0 console, HTTP, or overflow errors.
- [x] `Stop-Candidate.ps1` teardown completes cleanly with 0 leftover listeners.
- [x] Verification report is saved and validated under `.git/builder-evidence/`.
- [x] Step 5 combined review verdict is `ready` with 0 blockers.
- [x] `preflight_spoke_pr.py --fetch` passes and PR is open against `main`.

## Open Questions

- None.

## Implementation Notes

- `RestaurantService.findAll()` audit baseline at `13e35c69cb9ecf74195745d2fe00d4b6cef5e49e`:
  - Line 180 (`getRestaurants()`): already paginated with `PageRequest.of(0, ADMIN_LIST_PAGE_SIZE, Sort...)`.
  - Line 1144 (`getSupportedMetroRestaurants()`): full scan needed only when regenerating or topping up daily picks; adding an indexed `(searchState, searchCity)` query requires editing `RestaurantRepository.java` and `MongoRestaurantRepository.java` (outside owned paths). `getTodaysLunchPicks()` short-circuits when `picks.size() >= dailyPickCount()`.
  - Line 1665 (`findRestaurantByNormalizedName()`): legacy fallback invoked on writes and read-only import preview (`classifyImport`) when `findByNormalizedName` returns empty; existing `RestaurantServiceTest` cases assert this fallback.
- Both services instantiate `JsonMapper` internally to preserve all existing constructors.
- `DomainCollectionManifest.java` and migrations `V001..V015` need no changes.
- Before-Edit Brief is saved at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\perf-canes-wfl-caching\implementation-plan.md`.
- Prior draft fingerprint before Step 2 review fixes: `cda0585d5db00125a9ef2b24cc38610991677002fe2cb258212fa9d5c1096620`.
- Step 2 review (`spec-reviewer-canes-wfl`, `f831be07-b2c0-4afe-b680-b01814d2fd94`): `ready`, 0 blockers.
- Live runtime verification on initial commit `34f9ca33` caught a real bug: `PermissionService.currentAccountId()` returns `"anonymousUser"` for Spring Security `AnonymousAuthenticationToken`, causing anonymous WFL `/today` and `/top-liked` responses to emit `no-store`. Fixed by using `permissionService.currentAccountIdOptional()` in `RestaurantService.getCachedTodaysLunchPicks()` and `getCachedTopLikedRestaurants()`, amended into candidate `2af63235fe9814b76e272c5747965a1a128da7ab`, and reverified end-to-end.
- Step 5 combined review (`combined-reviewer-canes-wfl`, `08ceab8f-436a-4c76-850b-602f1b566274`): `ready`, 0 blockers on `2af63235fe9814b76e272c5747965a1a128da7ab` (`f319b1f52c20522ea67f514dc1aab0703412ca0db8de88b956869bee8c5028c1`). Non-blocking follow-ups: switch pre-existing `RestaurantService.selfId()` to `currentAccountIdOptional()`, extract shared ETag/`If-None-Match` helpers into `libs` when adding another cached endpoint, and deep-copy `Address` if callers ever mutate it.
- PR opened (awaiting Chief of Staff `autoDeploy` merge queue): https://github.com/azurras/christopherbell.dev/pull/1718 (`headRefOid`: `2af63235fe9814b76e272c5747965a1a128da7ab`).
- Merged `origin/main` (`ce7c2293972d14d12b7e23a22520ffaeed4ae225`, PR #1717) cleanly into `work/perf-canes-wfl-caching` as `21dc0397775c2a8a1260e03d66034a7df91b2178`; re-verified `:website:check :website:bootBuildInfo :website:bootJar` (1,327 JUnit, 0 failures) and isolated `db=test` smoke check (0 errors, 0 leftover listeners, `Vary: authorization,cookie,accept-encoding`).
- Outcome: PR #1718 (`https://github.com/azurras/christopherbell.dev/pull/1718`) passed CI and merged verified head `21dc0397775c2a8a1260e03d66034a7df91b2178` as `7783f39deb3559096c55e5482d36ff07b39f8839`. Production readback confirmed revision `7783f39`.
