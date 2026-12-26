# Spec: Raising Canes Box Index multi-store sampling and analytics

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-18-spec-reviewer` (`6d1084b9c9d66d000dc0e1dc6dcecf4708214c165e85fbfee21e533f1a758055`)
- **Revision:** `49ec73fac6902f93e66cf12b4c6a75c8af9f98fb`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery18-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
`OfficialCanesBoxPriceClient` queries up to 5 nearby Raising Cane's stores per metro but discards every store except the single closest location. Different stores inside the same metro often charge different Box Combo prices, so single-store sampling misses local variance. On the frontend, `/canes-box-tracker` lacks interactive chart axes/tooltips, range pills, market spread KPIs, metro comparison overlays, searchable/sortable stores, a local price calculator, and CSV export.

- Single-store metro samples hide intra-metro price differences.
- The national and metro SVG charts lack Y-axis ticks, gridlines, date labels, hover tooltips, and range filters.
- Users cannot search, sort, compare local prices, share `?metro=` links, or export history CSV.

## Goals
- Sample multiple official stores per metro and persist backward-compatible min, max, count, and store samples (`R-1`).
- Upgrade SVG charts with axes, gridlines, area fill, interactive tooltips, and `3M / 6M / 1Y / All` range pills (`R-2`).
- Add market KPIs, ATH/ATL/streak stats, auto-selected `?metro=` deep links, metro comparison overlays, per-store breakdown, and collapsible `curl` (`R-3`).
- Add searchable/sortable Tracked Stores with `vs. Avg` and rank bars, a local price calculator, and formula-safe CSV export (`R-4`).
- Verify with Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright proof (`R-5`).

## Non-Goals
- Do not change existing REST endpoint paths or break legacy MongoDB snapshot documents.
- Do not add Void image or avatar uploads.
- Do not alter `survive.*`, `thebell.css`, or external API credentials.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `CanesBoxStoreSample` record in `dev.christopherbell.canesboxtracker.model` with ref, name, address, price, distance, and source URL. Add `minPrice`, `maxPrice`, `sampleCount`, and `storeSamples` fields to `CanesBoxMetroPrice`. Preserve them null-safely in `copyWithFailureReason`, default single-store values in `success(...)`, and clear them in `excludeAsImplausible(...)`. In `CanesBoxTrackerProperties` and `application.yml`, set `official-samples-per-metro: 3` (`1..officialSearchLimit`) and `lease-duration: 5m`. Update `OfficialCanesBoxPriceClient` to sample up to `officialSamplesPerMetro` closest production stores per metro (clamped defensively, tie-broken by `id`). Skip single-store failures while propagating `InterruptedException`. Average prices (`HALF_UP`, scale `2`) and record min, max, count, and `storeSamples`. Keep the closest successful store as primary. |
| R-2 | Add `static/js/lib/canes-box-analytics.js` for range filtering, KPIs, local comparison, sorting, CSV export, and chart scales. Upgrade `canesBoxChartMarkup` with Y-axis ticks, gridlines, non-overlapping X-axis dates, and soft area fill. Support optional dashed national baseline (`overlayWeeks`) and comparison line (`compareWeeks`). Add hoverable and focusable hit points driving a live tooltip readout. Add `3M`, `6M`, `1Y`, and `All` range pill buttons (`type="button"`, `aria-pressed`). |
| R-3 | Add a Market Summary strip with clickable Cheapest and Priciest metros, Spread, Median, All-Time Low/High, Streak, and Store samples count. Auto-select `?metro=` URL param (or first verified metro) and sync via `history.replaceState`. Add a Compare-with metro `<select>` and dashed National Average overlay on Metro Trend. Render per-store price breakdown when `storeSamples` is non-empty. Tuck official `curl` inside a collapsible `<details>` block while keeping `.canes-box-official-curl` and `.canes-box-copy-curl` compatible. |
| R-4 | Add `#canesBoxMetroSearch` and `#canesBoxMetroSort` controls for Tracked Stores. Keep `canesBoxMetroRowsMarkup` free of quality or failure status strings. Add a `vs. Avg` delta column, proportional price rank bars, and compact `N stores · $min–$max` sub-label when `sampleCount > 1`. Add `#canesLocalPriceInput` calculator (`type="button"` clear, `aria-live="polite"`) showing rank and delta vs. average, cheapest, and priciest. Add `#canesBoxExportCsvBtn` (`type="button"`) backed by formula-safe RFC-4180 `buildCanesBoxCsv(history)`. |
| R-5 | Keep `.canes-box-index-grid` `max-width: 720px` single-column stacking in `tools.css` and explicit `type="button"` on all buttons. Extend `OfficialCanesBoxPriceClientTest`, `CanesBoxTrackerServiceTest`, and `canes-box-tracker.test.js`. Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, and `13/13` non-Music feature-map cases. Verify empty DB and mocked multi-store history in Playwright across dark/light desktop and `390×844` mobile with `0` overflow, `0` errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `OfficialCanesBoxPriceClient` samples up to `officialSamplesPerMetro` stores, skips single-store errors, averages prices (`HALF_UP`), records `minPrice`, `maxPrice`, `sampleCount`, and `storeSamples`, and keeps legacy snapshots without `storeSamples` working. |
| AC-2 | R-2 | Charts render Y-axis ticks, gridlines, X-axis dates, area fill, interactive tooltips, and `3M / 6M / 1Y / All` range pills cleanly in dark and light modes. |
| AC-3 | R-3 | Market KPIs, ATH/ATL, streak, clickable Cheapest/Priciest jumps, `?metro=` deep linking, Compare-with metro + National baseline overlay, per-store breakdown, and collapsible `curl` all work cleanly. |
| AC-4 | R-4 | Tracked Stores search/sort, `vs. Avg`, rank bars, `N stores` range labels, local price calculator, and formula-safe CSV export all work without exposing quality/status words in table rows. |
| AC-5 | R-5 | Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright desktop + `390×844` mobile checks pass with `0` overflow, `0` errors, and `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks covering empty DB and mocked multi-store/multi-week `/canes-box-tracker` history.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `OfficialCanesBoxPriceClientTest`, `CanesBoxTrackerServiceTest`, and `CanesBoxTrackerConfigurationTest`. | PASS | All three Java test classes passed, including multi-store averaging, single-store fallback, legacy snapshots, and YAML defaults (`official-samples-per-metro: 3`, `lease-duration: 5m`). |
| AC-2 | Run `canes-box-tracker.test.js` chart/range tests and inspect desktop dark/light Playwright chart screenshots and tooltip interactions. | PASS | `canes-box-tracker.test.js` passed (`567/567` JS). Playwright verified ticks, gridlines, range pills, and tooltips in dark and light screenshots. |
| AC-3 | Exercise Cheapest/Priciest jumps, `?metro=` deep link, Compare-with select, per-store breakdown, and `<details>` `curl` toggle in Playwright. | PASS | Playwright verified KPI jumps, `?metro=` deep links, compare overlays, per-store sample rows, and collapsible official `curl` details. |
| AC-4 | Run `canes-box-tracker.test.js` search/sort/calculator/CSV tests and verify all controls live in Playwright. | PASS | Unit tests and Playwright verified search, sort, rank bars, `vs. Avg`, store range labels, calculator, and formula-safe CSV export. |
| AC-5 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and `390×844` mobile overflow check. | PASS | Full Gradle `--rerun-tasks` exited `0`. Feature map passed `13/13`, mobile `390×844` had `0` overflow, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- `OfficialCanesBoxPriceClient` picks only the closest store returned by GraphQL `Restaurants`.
- `canes-box-tracker.js` holds basic inline SVG dots, no market KPIs, no search/sort, no calculator, and no CSV export.

```mermaid
flowchart TD
    GQL["GraphQL Restaurants (limit=5)"] --> One["1 closest store"]
    One --> Basic["Basic SVG dots + flat table"]
```

### New Architecture
- `OfficialCanesBoxPriceClient` samples up to `officialSamplesPerMetro` stores per metro and computes average, min, max, count, and `storeSamples`.
- `lib/canes-box-analytics.js` supplies pure range, KPI, comparison, sort/filter, chart-scale, and CSV helpers.
- `canes-box-tracker.js` renders interactive charts, KPIs, overlays, store breakdowns, search/sort, calculator, and CSV export.

```mermaid
flowchart TD
    GQL["GraphQL Restaurants (limit=5)"] --> Multi["Up to 3 stores per metro"]
    Multi --> Analytics["lib/canes-box-analytics.js"]
    Analytics --> UI["Interactive charts, KPIs, table, calc, CSV"]
```

#### Impact
- Improves price accuracy per metro and upgrades `/canes-box-tracker` into a rich, minimalist analytics dashboard with full legacy compatibility.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.
- Existing MongoDB snapshots omit `storeSamples`, `minPrice`, `maxPrice`, and `sampleCount`, so code must treat null or `0` values safely.

## Risks
- Sampling 3× more stores increases collection wall time; mitigate by raising default `leaseDuration` to `5m` and skipping individual store errors.
- Unescaped store names or formula prefixes (`=`, `+`, `-`, `@`) in CSV export risk spreadsheet injection; mitigate by prefixing dangerous cell values with `'` and escaping quotes per RFC 4180.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev`.
- Delivery 18 (Part 3 of 3): multi-store per-metro price sampling and all 6 Raising Cane's Box Index upgrades.
- Local verification passed on `49ec73fac6902f93e66cf12b4c6a75c8af9f98fb` (`2026-12-26-09-28-christopherbell-dev-raising-canes-box-index-multi-store-sampling-and-analytics.md`).
- Independent combined review (`Delivery 18 Combined Reviewer`): `ready`, `0` blockers.
- PR #1688 passed required CI (including CodeQL), merged as `76b47c189763dc0bf34c8b020786553ebefffff5`, and production serves `76b47c1`.
