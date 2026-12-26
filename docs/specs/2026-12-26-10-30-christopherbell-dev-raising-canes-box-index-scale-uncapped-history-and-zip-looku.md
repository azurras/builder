# Spec: Raising Canes Box Index scale, uncapped history, and ZIP lookup

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-19-spec-reviewer` (`93cd496c2d3a5f4f0fc8b1f00980c5cf6d75625579f94c0d6ed7188d9d35f2e4`)
- **Revision:** `fef1740cdd73853aec9a14bf867e18d9fb216432`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery19-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
`CanesBoxTrackerService` fetches all 50 configured metros sequentially (up to 200 HTTP calls) inside a 5-minute lease. `getHistory()` caps results to 60 weeks via `findTop60ByOrderByWeekStartDateDesc()`, which silently truncates multi-year history. Visitors also cannot look up live Raising Cane's prices near their own ZIP code.

- Sequential collection risks lease pressure as multi-store sampling scales across 50 metros.
- The 60-week cap hides older weeks from `All`, ATH/ATL, and YoY calculations.
- Visitors must look up prices manually instead of checking their own ZIP code.

## Goals
- Parallelize weekly metro collection with a bounded pool while preserving order and lease safety (`R-1`).
- Uncap `getHistory()` to return all weekly snapshots while keeping the 60-week catch-up query (`R-2`).
- Expose a public, cached, rate-limited live ZIP lookup API backed by `ZipCoordinateService` and GraphQL (`R-3`).
- Integrate ZIP lookup and local-calculator auto-fill into `/canes-box-tracker` (`R-4`).
- Verify with Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright proof (`R-5`).

## Non-Goals
- Do not change existing REST endpoint paths or break legacy MongoDB snapshot documents.
- Do not add Void image or avatar uploads.
- Do not implement price movers, intra-metro spread highlights, time-scaled charts, or US Food CPI overlays (reserved for Delivery 20).

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `collectionConcurrency` (default `4`, `@Min(1) @Max(10)`, YAML `collection-concurrency: 4`) to `CanesBoxTrackerProperties` and `application.yml`. Harden `CanesBoxMetroPrice.copyWithFailureReason` to filter null elements from `storeSamples`. In `CanesBoxTrackerService.collectWeek`, keep sequential collection when `concurrency == 1` or `targets.size() <= 1`. Otherwise use a bounded fixed thread pool (`Math.min(concurrency, targets.size())`) in `try/finally { executor.shutdownNow(); }`. Check `leaseGuard.verifyHeld()` before submitting and inside each task before `fetchMetroPrice`. Preserve exact configured metro order. On `ExecutionException` wrapping `LeaseOwnershipLostException` or `Error`, cancel tasks and rethrow immediately. On `InterruptedException`, cancel tasks, restore the interrupt flag, and throw `IllegalStateException`. Capture per-metro fetch failures as `CanesBoxMetroPrice.failure(...)`. |
| R-2 | Add `findAllByOrderByWeekStartDateDesc()` to `CanesBoxPriceSnapshotRepository` and implement it in `MongoCanesBoxPriceSnapshotRepository` sorted descending by `weekStartDate` unpaged. Keep `findTop60ByOrderByWeekStartDateDesc()` for `collectMissedWeeklyCollection()`. Switch `CanesBoxTrackerService.getHistory()` to call `findAllByOrderByWeekStartDateDesc()`. Update `RemainingDomainRepositoryPortContractTest` to freeze the new method contract. |
| R-3 | Add `zipLookupCacheTtl` (`@NotNull @DurationMin(seconds = 30)`, default `15m`, YAML `zip-lookup-cache-ttl: 15m`) and `zipLookupCacheMaxEntries` (`@Min(1)`, default `500`, YAML `zip-lookup-cache-max-entries: 500`) to `CanesBoxTrackerProperties` and `application.yml`. Publish `ZipCoordinatePoint` record `(zipCode, latitude, longitude)` and `ZipCoordinateLookup` interface in `dev.christopherbell.location.api`, backed by an adapter in `location.zip` delegating to `ZipCoordinateService`. Create `CanesBoxZipLookupResult` record `(zipCode, latitude, longitude, averagePrice, minPrice, maxPrice, sampleCount, fetchedOn, cached, stores)`. Add default `fetchNearbyBoxComboPrices(double latitude, double longitude)` to `CanesBoxPriceClient`. In `OfficialCanesBoxPriceClient`, share coordinate-based nearby discovery and sampling between `fetchGraphQlMenuPrice` and `fetchNearbyBoxComboPrices`. Return `List.of()` when no production stores match the search radius (while `fetchGraphQlMenuPrice` still throws `IllegalStateException`). Throw on blank `graphQlUrl` or when every store menu fetch fails. Create `CanesBoxZipLookupService` depending only on `location.api.ZipCoordinateLookup` with a bounded synchronized LRU TTL cache keyed by normalized 5-digit ZIP (never locked during HTTP calls, never caching upstream failures). Wrap upstream and interrupted failures in `ServiceUnavailableException(message, cause)` while propagating `InvalidRequestException` (400) and `ResourceNotFoundException` (404). Expose `GET /api/canes-box-tracker/2026-06-04/nearby/zip/{zipCode}` in `CanesBoxTrackerController` (declaring `throws InvalidRequestException, ResourceNotFoundException`), allow only GET in `SecurityConfig.PUBLIC_URLS`, and add rate-limit rule `canes-zip-lookup` (`20` req / `1m`, `GET`) in `RateLimitProperties` after `public-vin-decode`. |
| R-4 | Add `API.canesBoxTracker.nearbyByZip` in `static/js/lib/api.js`. Inside the Compare My Local Box Price panel of `canes-box-tracker.html`, add `#canesZipForm`, `#canesZipInput` (`inputmode="numeric"`, `maxlength="10"`), `#canesZipLookupBtn`, `#canesZipStatus` (`aria-live="polite"`), and `#canesZipStores`. Export `canesBoxZipResultMarkup(result)` in `canes-box-tracker.js` rendering sanitized store names, `safeStoreHttpUrl` links (`noopener noreferrer`), distances, prices, cached indicator, or an empty state. Validate ZIP/ZIP+4 client-side, disable the button while loading, render results, auto-fill `#canesLocalPriceInput` with the nearest store price (falling back to `averagePrice`), and call `renderLocalComparison()`. Display clean status messages for 400/404/429/503 errors. |
| R-5 | Update/add `CanesBoxTrackerConfigurationTest`, `CanesBoxTrackerServiceTest`, `OfficialCanesBoxPriceClientTest`, `CanesBoxZipLookupServiceTest`, `CanesBoxTrackerControllerTest`, `SecurityConfigTest`, `RateLimitPropertiesTest`, `RemainingDomainRepositoryPortContractTest`, and `canes-box-tracker.test.js`. Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks (mocked ZIP lookup, auto-fill, error state, dark/light desktop, `390×844` mobile) with `0` overflow, `0` errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Bounded parallel collection preserves configured metro order, checks leases safely, cancels on `LeaseOwnershipLostException`, and filters null `storeSamples` safely. |
| AC-2 | R-2 | `getHistory()` loads all snapshots via `findAllByOrderByWeekStartDateDesc()`, `collectMissedWeeklyCollection()` keeps the 60-week cap, and repository contract tests pass. |
| AC-3 | R-3 | `GET /api/canes-box-tracker/2026-06-04/nearby/zip/{zipCode}` is public, rate-limited (`20/1m`), TTL-cached, returns 400/404/503 cleanly, and reuses shared GraphQL sampling. |
| AC-4 | R-4 | `/canes-box-tracker` looks up a ZIP code, renders safe store links and empty states, handles errors gracefully, and auto-fills the local price calculator. |
| AC-5 | R-5 | All Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright desktop/mobile checks pass with `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks covering live ZIP lookup UI, auto-fill, error states, and dark/light/mobile layouts.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `CanesBoxTrackerConfigurationTest` and `CanesBoxTrackerServiceTest` parallel/lease/null-sample tests. | PASS | YAML defaults (`collection-concurrency: 4`, `15m`, `500`), ordered parallel collection, lease-loss cancellation, and null-sample filtering all passed. |
| AC-2 | Run `CanesBoxTrackerServiceTest` history tests and `RemainingDomainRepositoryPortContractTest`. | PASS | `getHistory()` uses `findAllByOrderByWeekStartDateDesc()`, catch-up keeps `findTop60`, and contract tests (`35` lookups) passed. |
| AC-3 | Run `OfficialCanesBoxPriceClientTest`, `CanesBoxZipLookupServiceTest`, `CanesBoxTrackerControllerTest`, `SecurityConfigTest`, and `RateLimitPropertiesTest`. | PASS | All five test classes and `ModularMonolithArchitectureTest` passed, covering `location.api`, LRU TTL caching, `20/1m` limits, and `400`/`404`/`503` responses. |
| AC-4 | Run `canes-box-tracker.test.js` and Playwright ZIP lookup, auto-fill, empty, and error tests. | PASS | `568/568` JS tests passed. Playwright verified validation, empty stores, `404`/`429`/`503` errors, live lookup, and calculator auto-fill. |
| AC-5 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and `390×844` mobile overflow check. | PASS | Full Gradle `--rerun-tasks` exited `0`. Feature map passed `13/13`, mobile `390×844` had `0` overflow, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- Weekly collection runs sequentially across 50 metros.
- `getHistory()` stops at 60 snapshots.
- Visitors have no live ZIP-to-store price lookup.

```mermaid
flowchart TD
    Cron["Weekly collector"] --> Seq["50 sequential metros"]
    Hist["getHistory()"] --> Cap["findTop60"]
```

### New Architecture
- Weekly collection runs with bounded concurrency (`4`) and owner-scoped lease checks.
- `getHistory()` reads all snapshots descending by `weekStartDate`.
- Public cached rate-limited ZIP lookup reuses `location.api.ZipCoordinateLookup` and shared GraphQL store sampling.

```mermaid
flowchart TD
    Cron["Weekly collector"] --> Pool["Bounded pool (4)"]
    Hist["getHistory()"] --> All["findAllByOrderByWeekStartDateDesc"]
    Zip["GET /nearby/zip/{zip}"] --> Cache["LRU TTL cache (500, 15m)"]
    Cache --> GQL["Shared GraphQL nearby sampler"]
```

#### Impact
- Cuts weekly multi-store collection wall time, preserves full multi-year price history, and gives visitors instant local price comparison by ZIP.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.
- `RenewingLease.verifyHeld()` is already `synchronized` and safe to call across collector worker threads.

## Risks
- Unbounded upstream requests from public ZIP lookups can trigger rate limiting; mitigate with a `20/1m` per-client rule and a 15-minute LRU cache (`500` entries).
- Concurrent collection can write partial snapshots if a lease is lost mid-run; mitigate by canceling tasks and rethrowing `LeaseOwnershipLostException` immediately before saving.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev`.
- Delivery 19 (Part 1 of 2): Items 3 and 5 (collector concurrency, uncapped history, live ZIP lookup).
- Local verification passed on `fef1740cdd73853aec9a14bf867e18d9fb216432` (`2026-12-26-11-00-christopherbell-dev-raising-canes-box-index-scale-uncapped-history-and-zip-looku.md`).
- Independent combined review (`Delivery 19 Combined Reviewer`): `ready`, `0` blockers.
- PR #1689 passed required CI (including CodeQL), merged as `7c9feea1f38a012923f742a8f1925168322cb180`, and production serves `7c9feea`.
