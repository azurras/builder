# Spec: Raising Canes Box Index deep upgrade

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-4da79dd5` (`1ab0043bf41677ca6dbb6ac6c3b5da3c0ae9ceac6a144299b9e9789573afbcb9`)
- **Revision:** `cb7e228deb228343a4e8b2fa89e6de761f16039f`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\canes-deep-upgrade\plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation

The Raising Canes Box Index tracks weekly Box Combo prices across major U.S. metros. Admins trigger and review collections in Back Office. Operators lack a collector health endpoint and status card. Public readers lack regional comparisons, store price distribution, and a copyable summary snapshot.

- Back Office admins cannot inspect collector health, store yield, or sanitized failure categories before triggering a manual collection.
- Public readers on `/canes-box-tracker` cannot compare prices by U.S. Census region or filter Tracked Stores by region.
- Public readers cannot see how individual store prices cluster relative to the national average.
- Public readers can copy a link, but they cannot copy a plain-text index summary with monthly YoY, extremes, and regional spread.
- Public readers saw noisy weekly Month over month (MoM) cards and week-snapped YoY comparisons instead of a calm monthly-updating Year over year (YoY) metric.

## Goals

- Add an admin-only collector health endpoint and a Quiet Collector Health card in `/back-office` above the Pull New Data Point action (`R-1`, `R-2`).
- Add a U.S. Census regional breakdown grid on `/canes-box-tracker` with interactive region filtering composed with search, sort, and CSV export (`R-3`).
- Add a minimal Quiet SVG store price distribution histogram with a national-average marker and accessible hover/focus readouts (`R-4`).
- Add a Copy summary action beside Copy link with a rapid-click timer cancellation guard (`R-5`).
- Remove Month over month (MoM) across Chicken Tracker and replace YoY with monthly calendar-month aggregation (`R-7`).
- Keep all existing named exports, migrations, collection manifests, and unrelated features unchanged (`R-6`).

## Non-Goals

- Do not modify `DomainCollectionManifest.java` or any migration `V001` through `V015`.
- Do not modify `cbell-lib` or `ScheduledCollectorRunStore`, and do not change database collection schemas.
- Do not add Void image uploads or change What's For Lunch, Survive, Void core, or ZIP lookup behavior.
- Do not touch files outside the assigned `canesboxtracker`, `canes-box-tracker`, `back-office`, `api.js`, and `tools.css` ownership list.

## Requirements

| ID | Requirement |
|---|---|
| R-1 | Expose `GET /api/canes-box-tracker/2026-06-04/admin/health` restricted to `ADMIN` authority. Return `status`, `weekStartDate`, `collectedOn`, `totalMetroCount`, `configuredMetroCount`, `successfulMetroCount`, `verifiedMetroCount`, `provisionalMetroCount`, `excludedMetroCount`, and `failedMetroCount`. Return `sampledStoreCount`, `targetStoreCount`, and `storeYieldPercent` rounded `HALF_UP` to 1 decimal (or `null` when target is 0). Compute `targetStoreCount` as `totalMetroCount * officialSamplesPerMetro` (or `configuredMetroCount * officialSamplesPerMetro` for `NO_DATA`). Compute `sampledStoreCount` as the sum across verified metros of `max(sampleCount, storeSamples.size())`, or 1 when empty. Return `lastRunSource` (`SNAPSHOT` or `NONE`), `lastRunStatus`, `lastRunStartedOn`, `lastRunCompletedOn`, and `lastRunErrorCategory`. Status is `NO_DATA` when no snapshot exists or `totalMetroCount` is 0. Status is `NEEDS_ATTENTION` when `verifiedMetroCount` is 0 or `failedMetroCount` exceeds half of `totalMetroCount`. Status is `DEGRADED` when `failedMetroCount`, `provisionalMetroCount`, or `excludedMetroCount` is positive. Otherwise status is `HEALTHY`. Return `issues[]` for every `FAILED`, `EXCLUDED`, or `PROVISIONAL` metro with `metroName`, `state`, `status`, `qualityStatus`, `sourceName`, `category`, and sanitized `reason`. Categories are `WAF_OR_FORBIDDEN`, `RATE_LIMITED`, `SCHEMA_MISMATCH`, `TIMEOUT`, `NETWORK`, `IMPLAUSIBLE_PRICE`, `PROVISIONAL`, `EXCLUDED`, and `UPSTREAM_ERROR`. Redact credentials, query strings, and stack traces. Never save snapshots. |
| R-2 | Wire `API.canesBoxTracker.health` in `lib/api.js`. Keep health markup helpers inside `back-office.js` and reuse existing `back-office.css` and `quiet.css` classes. Render a Quiet Collector Health card in `/back-office` above Pull New Data Point. Show status pill, metro and store yields, last run timestamp, sanitized issues, and refresh control. Render `/admin/health` errors inline without failing `refreshDashboard()` or triggering `/404`. During manual collection, disable the button, show in-flight progress, and refresh health on completion or error. Refresh health after approve, reject, and manual saves. |
| R-3 | Map metros to U.S. Census regions (`South`, `Midwest`, `West`, `Northeast`, fallback `Other`) in `canes-box-analytics.js`. Use `Other` for missing, blank, or unrecognized state codes. Compute each regional average as the unweighted mean of verified metro prices. Count stores per verified metro as `max(sampleCount, storeSamples.size())`, or 1 when empty. Render a Quiet By Region grid with average, delta vs national, metro count, and store count. Clicking a region toggles Tracked Stores filtering with search, sort, CSV export, and a clear pill. Filter CSV rows only when a region or search filter is active. Keep unfiltered CSV byte-identical. |
| R-4 | Flatten `storeSamples` only from verified parent metro rows. Fall back to the verified metro price when `storeSamples` is null, undefined, or empty. Select `$0.25` buckets for span under `$1.00`, `$0.50` up to `$4.00`, and `$1.00` above `$4.00` (with wider fallback if over 16 buckets). Render a minimal Quiet SVG histogram with a dashed national-average marker and hover/focus readouts. Keep zero horizontal overflow on `390x844` mobile. |
| R-5 | Add a Copy summary button beside Copy link. Copy a plain-text snapshot with average, week, monthly YoY, cheapest and priciest metros, regional spread, and URL. Omit MoM from Copy summary. Use `N/A` when monthly YoY or regional spread (fewer than 2 regions) is unavailable. Cancel prior reset timers on rapid clicks. Report clipboard failures via the page alert region. |
| R-6 | Preserve all 30 original named exports in `canes-box-tracker.js` (28 re-exports plus `bindCanesBoxCurlCopyControl` and `bindCanesBoxShareControl`). Keep `back-office.css`, `cbell-lib`, `ScheduledCollectorRunStore`, `DomainCollectionManifest.java`, migrations `V001`..`V015`, and unrelated feature packages untouched. Keep `git diff origin/main...HEAD --stat` within the 17-file owned list. |
| R-7 | Remove Month over month (MoM) from the `/canes-box-tracker` hero metrics rail (`#canesBoxMonthIndexNumber`, `#canesBoxMonthIndexContext`), `canesBoxMetroTrendMarkup`, `canes-box-tracker.js` DOM bindings, and `Copy summary`. Balance `.canes-box-metrics` for 2 metrics at `1440x900` and `390x844`. Add `canesBoxMonthlyYearOverYear` in `canes-box-analytics.js` grouping priced weeks by calendar month (`YYYY-MM`, arithmetic mean). Ignore null or non-finite prices and malformed `weekStartDate` values. Select the latest month with a matching `(YYYY-1)-MM` prior-year month. Fall back to the latest matched month on month boundaries. Return `null` when no match exists or prior-year monthly mean is not positive. Format hero context as `<Mon YYYY> avg ($X.XX) vs. <Mon YYYY-1> avg ($Y.YY) · updates monthly`. Use empty state `Needs priced data in the same month one year ago.`. Format Metro Trend YoY subtext as `<Mon YYYY> vs. <Mon YYYY-1> · monthly`. Format `Copy summary` YoY line as `YoY: <signed>% (<Mon YYYY> vs. <Mon YYYY-1>)` or `YoY: N/A`. |

## Acceptance Criteria

| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `GET /api/canes-box-tracker/2026-06-04/admin/health` denies unauthenticated requests (`401` MockMvc / `403` anonymous or `401` invalid Bearer live), returns `403` for non-admin users, and returns `200` with complete health fields for admins. |
| AC-2 | R-1 | Health service computes `NO_DATA`, `HEALTHY`, `DEGRADED`, and `NEEDS_ATTENTION` per exact thresholds. It computes `storeYieldPercent` (`HALF_UP`, 1 decimal, null when target 0). It categorizes and redacts `FAILED`, `EXCLUDED`, and `PROVISIONAL` issues without calling `save`. |
| AC-3 | R-2 | `/back-office` renders Collector Health above Pull New Data Point via `API.canesBoxTracker.health`. It isolates health fetch errors from the `/404` gate. Manual collection disables the button, shows progress, and refreshes health. |
| AC-4 | R-3 | By Region grid shows unweighted regional averages, deltas vs national, metro counts, and store counts. Clicking a region toggles Tracked Stores filtering with search, sort, clear pill, and filtered CSV. Unfiltered CSV stays byte-identical. |
| AC-5 | R-4 | Price Distribution flattens verified `storeSamples` and falls back to metro price when empty. It picks adaptive bucket widths, draws the dashed average line, exposes hover/focus readouts, and has zero overflow at `390x844`. |
| AC-6 | R-5 | Copy summary copies average, week, monthly YoY, extremes, regional spread, and URL (`N/A` if unavailable) with no MoM line. Rapid clicks cancel prior timers. Clipboard failures appear in the page alert region. |
| AC-7 | R-6 | All 30 original `canes-box-tracker.js` exports remain present alongside new exports. All Java/JS checks pass. `git diff origin/main...HEAD --stat` stays strictly within the 17-file owned list. |
| AC-8 | R-7 | No MoM UI elements, Metro Trend tile, DOM bindings, or summary text exist on `/canes-box-tracker`. `canesBoxMonthlyYearOverYear` averages multiple priced weeks per calendar month, matches exact `(YYYY-1)-MM`, rolls forward monthly, and falls back when the latest month lacks prior-year data. Hero metrics look balanced at `1440x900` and `390x844` with zero overflow. |

## Verification

Verification runs targeted unit tests during iteration and incremental Gradle verification on the committed candidate. It runs isolated MongoDB `test` runtime and Playwright checks in dark and light themes at `1440x900` and `390x844`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | `CanesBoxTrackerControllerTest` MockMvc auth tests plus live runtime unauthenticated/admin checks. | PASS | Gradle `:website:check` passed on `cb7e228d`. Live isolated app returned `403` anonymous, `401` invalid Bearer token, `200` admin `NO_DATA` (`50` configured metros), `200` public history. |
| AC-2 | `CanesBoxTrackerServiceTest` unit tests for all health statuses, yield math, and failure sanitization. | PASS | Gradle `:website:check` passed all `CanesBoxTrackerServiceTest` health tests on `cb7e228d` (`NO_DATA`, `HEALTHY`, `DEGRADED`, `NEEDS_ATTENTION`, redaction). |
| AC-3 | Live Playwright admin and non-admin checks on `/back-office` with screenshots visually inspected via `read_file`. | PASS | Live admin `/back-office` Operations tab showed `No data` pill (`0/0` verified, `0/150` stores) above Pull New Data Point. Degraded fixture showed `Degraded` pill (`47/50`, `141/150` `94.0%`, sanitized issues). Dark and light screenshots inspected on `cb7e228d` with PR #1702 `back-office.css`. |
| AC-4 | Node tests for region mapping, breakdown math, filter composition, and CSV export, plus Playwright interaction checks with populated fixture. | PASS | JS tests passed on `cb7e228d`. Playwright toggled `South` (`9 -> 3`), searched `houston` (`1`), and cleared (`9`). |
| AC-5 | Node tests for bucket sizing and SVG markup, plus Playwright checks for hover/focus readouts and `390x844` overflow check. | PASS | JS tests passed. Playwright verified readout `$11.50–$11.99: 4 stores (20.0%)` and zero overflow at `1440x900` and `390x844` dark/light on `cb7e228d`. |
| AC-6 | Node tests for summary text formatting, rapid-click timer cancellation, and clipboard errors, plus Playwright button check. | PASS | JS tests passed. Playwright clicked Copy summary (`Copied`, 6 lines, `YoY: +5.5% (Dec 2026 vs. Dec 2025)`, zero `MoM`). |
| AC-7 | Incremental `./ops/local/Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar`, `node --check`, and `git diff origin/main...HEAD --stat` scope check. | PASS | Incremental 4-fork Gradle (189s) and Canes/theme/nav-signal JS tests passed on `cb7e228d`. `git diff ecd97aa0...cb7e228d` is byte-identical to `47e6f956...b8b81d11` (17 owned files). Zero manifest/migration edits. |
| AC-8 | Node tests for monthly aggregation, rollover, fallback, and MoM removal assertions, plus Playwright dark/light desktop and `390x844` mobile screenshots. | PASS | JS tests and Playwright confirmed 2 hero metrics, 4 Metro Trend tiles, `+5.5%` monthly YoY, and Jan 2027 fallback. Confirmed zero MoM, zero CSP/console errors, and `/void` `200` on `cb7e228d`. |

## Architecture

### Current Architecture

- `CanesBoxTrackerController` exposes public history, public ZIP lookup, and admin collect/approve/reject/manual endpoints.
- `CanesBoxTrackerService` collects weekly snapshots, recalculates counts, and builds public history details.
- `canes-box-tracker.html` renders KPI cards, charts, insights, calculator, metro trend, and Tracked Stores table.
- `back-office.html` and `back-office.js` render the Box Index Data panel without a collector health summary.

```mermaid
flowchart LR
  Admin[Back Office Admin] --> BO[back-office.js]
  BO --> API[CanesBoxTrackerController]
  API --> SVC[CanesBoxTrackerService]
  SVC --> REPO[CanesBoxPriceSnapshotRepository]
  Public[Public Visitor] --> UI[canes-box-tracker.js]
  UI --> API
```

### New Architecture

- `CanesBoxCollectorHealth`, `CanesBoxCollectorHealthStatus`, and `CanesBoxMetroIssue` model sanitized collector health derived from the latest snapshot and configuration.
- `CanesBoxTrackerController` adds `GET /admin/health`, delegating to read-only `CanesBoxTrackerService.getCollectorHealth()`.
- `getCollectorHealth()` reuses in-memory `detailOf(snapshot)` without calling `repository.save(...)`.
- `back-office.js` calls `API.canesBoxTracker.health` to render the Quiet Collector Health card above Pull New Data Point.
- `canes-box-analytics.js` adds Census region aggregation, adaptive store histogram bucketing, region-aware filtering/CSV export, monthly calendar-month YoY (`canesBoxMonthlyYearOverYear`), and plain-text summary formatting without MoM.
- `canes-box-chart.js` adds the Quiet SVG histogram renderer with a dashed national-average marker.
- `canes-box-views.js` adds regional breakdown cards, active region filter pill rendering, and monthly YoY context formatting, and removes MoM from Metro Trend.
- `canes-box-tracker.js` wires region toggle filtering, histogram rendering and resize observation, monthly YoY hero rendering (without MoM), and Copy summary with shared copy timer control.

```mermaid
flowchart LR
  Admin[Back Office Admin] --> BO[back-office.js]
  BO --> HEALTH[GET /admin/health]
  HEALTH --> SVC[CanesBoxTrackerService]
  SVC --> REPO[CanesBoxPriceSnapshotRepository]
  Public[Public Visitor] --> UI[canes-box-tracker.js]
  UI --> AN[canes-box-analytics.js]
  AN --> CH[canes-box-chart.js]
  AN --> VW[canes-box-views.js]
```

#### Impact

- Zero schema, migration, or `DomainCollectionManifest` changes.
- Existing `CanesBoxTrackerService` constructors and all 30 existing `canes-box-tracker.js` exports remain backward compatible.
- `back-office.css` remains unchanged; the Collector Health card reuses existing Back Office Quiet styles.

## Assumptions

- `ScheduledCollectorRunStore` exposes only `save(...)` and lives outside owned files, so last run metadata derives cleanly from the latest `CanesBoxPriceSnapshot`.
- State abbreviations in configured metro targets follow two-letter U.S. postal codes (plus `DC`).
- `/canes-box-tracker` loads an empty live database on a fresh isolated test environment. Playwright verifies both empty live state and a rich populated multi-store fixture via route interception.

## Risks

- Failure strings from upstream HTTP clients can include secrets, query tokens, or stack traces. Mitigation: sanitize and redact failure strings before returning them from `/admin/health`.
- Narrow mobile viewports (`390x844`) can overflow on SVG labels or multi-column regional grids. Mitigation: use responsive `viewBox` width scaling, CSS grid collapse to 2 columns on mobile, and automated Playwright `scrollWidth <= clientWidth` checks.
- Adding region filtering can break CSV exports or existing tests expecting full-history CSV. Mitigation: apply region/query filters to CSV export only when a filter is active; keep unfiltered CSV identical.
- Rapid double-clicks on Copy summary can leave the label stuck on `Copied`. Mitigation: reuse the shared copy-button timer cancellation helper tested with fake timers.

## Definition of Done

- [x] Updated spec reviewed independently with `ready` verdict and zero blockers.
- [x] All assigned backend and frontend changes implemented inside owned files only.
- [x] Targeted JUnit, MockMvc, Node, and `node --check` tests pass on updated candidate.
- [x] Incremental `:website:check :website:bootBuildInfo :website:bootJar` passes on updated committed candidate SHA.
- [x] Isolated MongoDB `test` runtime verification and Playwright dark/light desktop and `390x844` mobile screenshots pass and are visually inspected.
- [x] Local candidate cleanly stopped with zero leftover listeners.
- [x] Verification report saved and validated against the spec.
- [x] Independent combined implementation and evidence review returns `ready` with zero blockers.
- [x] `preflight_spoke_pr.py` passes against staged spec and report.
- [x] Branch pushed and PR opened against `main` without merging or removing the worktree.

## Open Questions

- None.

## Implementation Notes

- Local implementation plan saved outside the repository under `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\canes-deep-upgrade\plan.md`.
- Pre-warmed shared Playwright venv reused at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv`.
- Step 2 spec review by `5b58ef4f-d06b-4048-83f8-ac6a800e25d1`: `ready` (0 blockers, fingerprint `bb1a06d46d6d187ada8db8a5e9339d3ce4727f3c428f523741cca54acc6f01d0`).
- Step 5 combined review by `c3a25bd2-cffa-47f7-a5f6-1d05f4edcf9a`: `ready` with 0 blockers and 5 non-blocking warnings. Warnings cover AC-3 UI paths, empty-snapshot `targetStoreCount`, duplicate mobile CSS, relative query stripping, and 50%/0-verified boundary tests.
- Step 5 combined re-review on `cb7e228deb228343a4e8b2fa89e6de761f16039f` (`ecd97aa0...cb7e228d`) by `b94ef6ed-2781-4784-a159-18165b9b693c`: `ready` (0 blockers, carried-forward warnings only).
- Updated PR #1701 onto `origin/main` (`ecd97aa0d84a9b5d0238f7b1f851a5f13da58698`, PR #1702) at candidate `cb7e228deb228343a4e8b2fa89e6de761f16039f`. Diff `b8b81d11..cb7e228d` touches only 13 disjoint PR #1702 files. PR diff vs `ecd97aa0` is byte-identical to `47e6f956...b8b81d11`.
- Step 5 combined review on `b8b81d1116eb8d131286ebc6f2866fd06dbf7c18` by `b94ef6ed-2781-4784-a159-18165b9b693c`: `ready` (0 blockers, 6 non-blocking warnings).
- Step 2 amended spec review by `4da79dd5-9114-4d78-a06c-00efd573a628`: `ready` (0 blockers, fingerprint `1ab0043bf41677ca6dbb6ac6c3b5da3c0ae9ceac6a144299b9e9789573afbcb9`).
- Merged latest `origin/main` (`47e6f956` — PR #1700 Void + PR #1703 bell icons) into `work/canes-deep-upgrade` with zero conflicts.
- Contract amended from prior fingerprint `bb1a06d46d6d187ada8db8a5e9339d3ce4727f3c428f523741cca54acc6f01d0` per user request on PR #1701. Impacted sections: `Problem / Motivation`, `Goals`, `R-5`..`R-7`, `AC-1`, `AC-6`..`AC-8`, `Verification`, and `Architecture`. Remove Month over month (MoM) across Chicken Tracker. Compute Year over year (YoY) monthly from calendar-month arithmetic means via `canesBoxMonthlyYearOverYear`. Wire monthly YoY into hero YoY, Metro Trend YoY, and `Copy summary`.
- PR #1701 (`https://github.com/azurras/christopherbell.dev/pull/1701`) merged verified head `cb7e228deb228343a4e8b2fa89e6de761f16039f` as `79beb6a54e2d11d5cd53046e673060f726a67e88`. Production readback confirmed revision `79beb6a`.
