# Spec: Canes Box Index movers, chart polish, CPI benchmark, and minimal homepage

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-20-spec-reviewer` (`9db4d9f3ef6c12e846b59ea58231608d8b954a4cb55f319118adb9fafc5e0970`)
- **Revision:** `73eb05e66a3f6430ddd1f171b4be4cee3423507a`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery20-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
After multi-store sampling and live ZIP lookup, `/canes-box-tracker` still hides recent price movers and wide intra-metro store gaps. Its SVG charts space dates evenly by index and omit years across multi-year spans. They also drop Metro Trend YoY cards under range filters and lack a `%` change or US Food CPI view. On `/`, the hero tagline and card descriptions add filler copy the user asked to remove.

- Visitors cannot immediately spot recent metro price hikes, drops, or intra-metro store spreads.
- Index-spaced X-axis labels without years mislead across multi-year datasets.
- The homepage title subtext and card descriptions clutter a simple 4-link launcher.

## Goals
- Add `isVerifiedMetroPrice`, reuse `safeHttpUrl`, and add clickable Price Movers and Intra-Metro Gaps panels (`R-1`).
- Upgrade charts with true time-scaled X-axis spacing, smart year labels, full-history Metro Trend MoM/YoY cards, and readout resets (`R-2`).
- Add `$` / `%` chart mode (`rebaseWeeksToPercentChange`) and an optional BLS US Food Away From Home CPI reference overlay (`R-3`).
- Add a Copy Share Link button and sanitized dynamic `?metro=` Open Graph metadata (`R-4`).
- Remove the homepage title subtext and all four card descriptions (`R-5`).
- Verify with Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright proof (`R-6`).

## Non-Goals
- Do not change existing REST endpoint paths or break legacy MongoDB snapshot documents.
- Do not add Void image or avatar uploads.
- Do not add extra cards, feeds, sparklines, VIN decoder, ZIP lookup, or Website Monitor to `/`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Export `safeHttpUrl` from `static/js/lib/util.js` and reuse it as `safeStoreHttpUrl` in `static/js/lib/canes-box-analytics.js`. Export `isVerifiedMetroPrice` (`price != null`, `status === 'SUCCESS'`, and `qualityStatus === 'VERIFIED'` or blank) and apply it in `canesBoxMarketSummary`, `compareLocalBoxPrice`, `canesBoxPriceMovers`, `canesBoxIntraMetroSpreads`, and `canesBoxMetroTrend`. Add `canesBoxPriceMovers(weeks, { lookbackWeeks, limit })` returning `{ windowLabel, movers, hikes, drops }` excluding unchanged metros. Add `canesBoxIntraMetroSpreads(latest, { limit })` ranking verified multi-store metros with `maxPrice > minPrice`. Render clickable **Recent Price Moves** and **Biggest Intra-Metro Gaps** cards inside `#canesBoxInsights`. |
| R-2 | Upgrade `computeChartScale` to map `weekStartDate` proportionally by UTC milliseconds and keep `>= 64px` spacing between `xLabels`. Add `formatChartDateLabel(isoDate, spansYears)` formatting `MMM 'YY` across calendar years and `MMM D` within one year. Compute Metro Trend MoM and YoY summary cards from full history (`allWeeks`) while charting `visibleWeeks`. Reset `#canesBoxChartTooltip` and `#canesBoxMetroChartReadout` to default prompt text when range, chart mode, or CPI toggle changes. |
| R-3 | Add chart mode pills (`$` Dollars, `%` % Change) and `#canesBoxCpiToggle` (`vs. US Food CPI`, `type="button"`, `aria-pressed`) beside range pills. Add `rebaseWeeksToPercentChange(weeks)` anchoring the first priced week at `0.0%` with `rawPrice` and `basePrice` metadata. Add `buildUsFoodCpiSeries(weeks)` using embedded BLS Food Away From Home (`CUSR0000SEFV`) reference anchors (2023 onward, linear interpolation, `3.8%/yr` continuation past last anchor). Update `canesBoxChartMarkup` to render `$` or signed `%` ticks, a `0%` reference line in `%` mode, optional dashed CPI curve, legend swatch, footnote, and accurate mode-specific tooltips. |
| R-4 | Add `#canesBoxShareBtn` (`type="button"`) in the Metro Trend header to copy `window.location.href` via Clipboard API with `Copied` feedback and alert fallback. Update `ToolsViewController.getCanesBoxTrackerPage` to accept optional `@RequestParam(name = "metro", required = false) String metro` with zero new constructor dependencies. Trim, strip control characters, and cap `metro` at 80 characters. Populate `pageTitle`, `previewTitle`, `previewDescription`, and `previewUrl` (using `UriComponentsBuilder`) and bind them into `<title>` and `socialPreview(...)` in `canes-box-tracker.html`. |
| R-5 | In `templates/index.html`, remove `<p>Small tools, a social feed, and a shared survival world.</p>` and all four `<span class="home-tool-description">...</span>` elements. In `static/css/main.css`, remove unused `.home-tools-heading p:last-child` and `.home-tool-description` rules and set `.home-tools-heading h1 { margin: 0; }`. Update `ViewControllerTest.homePageRendersPublicTools` to assert those strings and class are absent. |
| R-6 | Extend `ViewControllerTest` (`?metro=` OG encoding, control-char stripping, 80-char cap) and `canes-box-tracker.test.js` (movers, gaps, time-scaled X-axis, `formatChartDateLabel`, `%` rebase, CPI series, chart markup, full-history MoM/YoY). Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks (movers, gaps, `%` mode, CPI overlay, copy link, OG tags, clean `/` dark/light, `390×844` mobile) with `0` overflow, `0` errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `safeHttpUrl` and `isVerifiedMetroPrice` are reused consistently, and `#canesBoxInsights` displays clickable Recent Price Moves and Biggest Intra-Metro Gaps. |
| AC-2 | R-2 | Charts space dates proportionally with smart year labels and non-overlapping ticks, Metro Trend keeps full-history MoM/YoY under `3M`, and readouts reset on control changes. |
| AC-3 | R-3 | `$` / `%` chart mode rebases series to `0.0%`, `#canesBoxCpiToggle` overlays the BLS Food Away From Home CPI benchmark with footnote, and tooltips match the active mode. |
| AC-4 | R-4 | `#canesBoxShareBtn` copies the `?metro=` URL safely, and `GET /canes-box-tracker?metro=...` renders sanitized dynamic `<title>` and Open Graph tags. |
| AC-5 | R-5 | `/` renders only `christopherbell.dev` and the 4 clean link titles with no title subtext, no card descriptions, and no unused CSS rules. |
| AC-6 | R-6 | All Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright desktop/mobile checks pass with `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group non-Music feature map (`13` cases). Run Playwright checks covering `/canes-box-tracker` (movers, gaps, `%` mode, CPI overlay, time scale, copy link, OG tags) and `/` (no subtext, dark/light).

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `canes-box-tracker.test.js` mover/gap/predicate tests and exercise `#canesBoxInsights` clicks in Playwright. | PASS | `safeHttpUrl` and `isVerifiedMetroPrice` are reused cleanly. Unit tests and Playwright verified movers and intra-metro gaps cards. |
| AC-2 | Run time-scale, year-label, and full-history MoM/YoY tests and verify readout resets in Playwright. | PASS | Proportional UTC spacing, `Jun '25` cross-year labels, full-history YoY under `3M`, and tooltip readout resets all passed. |
| AC-3 | Run `%` rebase and CPI series tests and inspect `%` mode + CPI screenshots in dark and light themes. | PASS | `% Change` mode, `CUSR0000SEFV` benchmark line, footnote, and signed percentage ticks verified in tests and dark/light screenshots. |
| AC-4 | Run `ViewControllerTest` `?metro=` OG tests and click `#canesBoxShareBtn` in Playwright. | PASS | `ViewControllerTest` passed default and sanitized `?metro=` OG tests. Playwright verified `#canesBoxShareBtn` copies the share URL. |
| AC-5 | Run `ViewControllerTest.homePageRendersPublicTools` and inspect `/` dark and light Playwright screenshots. | PASS | `ViewControllerTest` and Playwright confirmed zero title subtext and zero `.home-tool-description` elements in crisp dark/light `/` screenshots. |
| AC-6 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and `390×844` mobile overflow check. | PASS | Full Gradle `--rerun-tasks` exited `0`. Feature map passed `13/13`, `573/573` JS tests passed, mobile had `0` overflow, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- `/canes-box-tracker` plots index-spaced dollar series without movers, store spreads, `%` rebase, CPI reference, or dynamic OG tags.
- `/` displays filler tagline copy under the title and inside each card.

```mermaid
flowchart TD
    Data["Weekly snapshots"] --> BasicChart["Index-spaced USD chart"]
    Home["GET /"] --> Subtext["Title + card descriptions"]
```

### New Architecture
- Pure helpers in `lib/canes-box-analytics.js` compute verified filters, movers, spreads, time-scaled ticks, `%` rebasing, and BLS Food CPI reference series.
- `ToolsViewController` renders sanitized dynamic `?metro=` Open Graph tags with zero extra dependencies.
- `index.html` renders only the heading and 4 clean card links.

```mermaid
flowchart TD
    Data["Weekly snapshots"] --> Analytics["lib/canes-box-analytics.js"]
    Analytics --> Insights["Movers, gaps, time-scaled USD/% + CPI chart"]
    Req["GET /canes-box-tracker?metro=..."] --> OG["Sanitized title + OG tags"]
    Home["GET /"] --> Minimal["Heading + 4 clean links"]
```

#### Impact
- Turns `/canes-box-tracker` into an inflation-aware analytics tool with shareable previews and removes filler copy from the homepage.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.
- Embedded BLS `CUSR0000SEFV` anchors provide a transparent reference benchmark without introducing runtime external API dependencies.

## Risks
- Unsanitized `?metro=` query parameters in server-rendered metadata risk header or tag confusion; mitigate by stripping control chars, capping at 80 chars, and escaping through Thymeleaf and `UriComponentsBuilder`.
- Closely spaced weekly dates risk overlapping X-axis labels; mitigate by enforcing a `>= 64px` minimum horizontal spacing rule.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev`.
- Delivery 20 (Part 2 of 2): Items 4, 6, 7 plus user-requested homepage subtext removal.
- Local verification passed on `73eb05e66a3f6430ddd1f171b4be4cee3423507a` (`2026-12-26-11-29-christopherbell-dev-canes-box-index-movers-chart-polish-cpi-benchmark-and-minima.md`).
- Independent combined review (`Delivery 20 Combined Reviewer`): `ready`, `0` blockers.
- PR #1690 passed required CI (including CodeQL), merged as `ac991340c70fda62b3199dfe6c6b559c8a555922`, and production serves `ac99134`.
