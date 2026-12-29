# Spec: Canes Pro Workspace

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `6be4a92c-dd18-4be9-8dc1-2392b7f80da0` (`820c84f79ce8e94d910423242197c373234311c1b1bef3db217aeb534c7e480b`)
- **Revision:** `58bba632873caa5726fda383589ae267f6fc44ac`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local scratch checklist at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\canes-pro-workspace\plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation
Readers of `/canes-box-tracker` scroll through nine stacked sections to inspect national trends, regional averages, store distributions, individual metros, and ZIP checks.

- Users cannot switch cleanly between overview, regional, market table, and data export views without long vertical scrolling.
- Metro trend inspection, local price comparison, and live ZIP lookup consume full-page panels instead of focused on-demand windows.
- Researchers cannot download publication-ready PNG or SVG charts, full historical weekly CSV datasets, full JSON datasets, or formatted citations.
- No view documents series metadata, live quality coverage counts, public API endpoints, and a live response preview together.

## Goals
- Replace the nine-section vertical scroll with a calm Quiet Japanese minimalist four-tab research workspace mapped to `R-1` and `R-2`.
- Move Metro Trend, Check ZIP, Local Compare, and Export controls into accessible on-demand dialogs and popovers mapped to `R-3` and `R-4`.
- Add pure, theme-aware PNG/SVG chart exports, full historical CSV/JSON exports, and citation text mapped to `R-5` and `R-6`.
- Preserve all existing Canes contracts, monthly calendar-month YoY with zero MoM UI, CSP rules, and all 43 named exports mapped to `R-7` and `R-8`.

## Non-Goals
- Modifying any Java backend files, `SecurityConfig.java`, `DomainCollectionManifest.java`, migrations `V001..V015`, or `back-office.*`.
- Adding multi-chain data scraping, backend endpoints, or database schema changes.
- Loosening the Content Security Policy for canvas or image export.
- Merging the pull request or deleting the assigned worker worktree inside this manager run.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Render a calm header with `data-index-series="raising-canes-box-combo"` and title `Raising Cane's Box Index`. Show a freshness strip (`Week of <date> · <verified> verified · <stores> stores`), or `No weekly data · - verified · - stores` when `latest` is null. Display `Latest average` and monthly `Year over year` (retaining `Needs priced data in the same month one year ago.`). Include `Check ZIP`, `Export`, and four `role="tablist"` tabs (`Overview`, `Regions`, `Markets`, `Data & API`). Set `aria-selected`, `aria-controls`, `aria-labelledby`, roving `tabindex`, and `hidden` on inactive `role="tabpanel"` elements. Support `ArrowLeft`, `ArrowRight`, `Home`, and `End` keys. Sync `?view=` using allowed values `overview`, `regions`, `markets`, and `data`. Default unknown values to `overview`, delete `?view=` for `overview`, and preserve `?metro=` on `history.replaceState`. |
| R-2 | `Overview` shows the national chart (`3M/6M/1Y/All`, `$/% Change/vs. US Food CPI`), Market Summary strip, Recent price moves, and Intra-metro gaps. `Regions` places U.S. Census regional cards beside the Store Price Distribution histogram on desktop and stacks them on mobile. Clicking a region switches to `Markets` with that region filter pill active. `Markets` shows the searchable, sortable Tracked Stores table and Latest CSV export (`buildCanesBoxCsv` filtered by active region and search). `Data & API` shows downloads for Latest CSV, Historical CSV (`buildCanesBoxHistoricalCsv`), Historical JSON (`buildCanesBoxHistoricalJson`), Chart PNG, and Chart SVG. It shows live quality counts, series metadata, citation preview, and Copy citation. It documents only public endpoints `GET /api/canes-box-tracker/2026-06-04/history` and `GET /api/canes-box-tracker/2026-06-04/nearby/zip/{zipCode}`. It renders official `curl` scoped inside its own panel via `bindCanesBoxCurlCopyControl`, with empty text when no `restaurantRef` exists. It includes a collapsible live JSON preview populated via `textContent` and bounded to 100 KB with a truncation note. |
| R-3 | Provide a right-hand `Metro Inspector` dialog (`role="dialog"`, `aria-modal="true"`, desktop `max-width: 560px`, mobile full-width sheet). Keep it closed on initial load when `?metro=` is absent or matches no metro row. Open it on any `[data-jump-metro]` click, table metro click, or valid `?metro=<name>` on load. Show metro name, region, price, vs. avg, and `Compare with` (`#canesBoxCompareSelect`). Include Metro Trend SVG, four-tile summary with monthly YoY and zero MoM UI, store samples, and scoped official `curl`. Provide per-metro CSV (`buildCanesBoxHistoricalCsv` filtered to metro), Chart PNG, and Chart SVG downloads. Close with `Esc`, backdrop click, or close button, and delete `?metro=` from the URL on close. Trap `Tab` focus by re-querying focusable nodes after re-renders. Restore focus to the trigger element, or to the active workspace tab when opened via `?metro=`. |
| R-4 | Provide a `Check ZIP / Local Compare` dialog (`role="dialog"`, `aria-modal="true"`). Keep dialogs inside `.canes-box-container` so scoped focus styles apply. House `#canesLocalPriceInput`, `#canesLocalPriceClear`, `#canesLocalPriceResult`, `#canesZipForm`, `#canesZipInput`, `#canesZipLookupBtn`, `#canesZipStatus`, and `#canesZipStores` inside it. Close with `Esc` or backdrop click, trap `Tab`, and restore focus to `#canesBoxOpenZipBtn`. Provide an `Export` popover with `aria-expanded` and `aria-controls`. Include `Copy summary`, `Copy link`, `Download chart (PNG)`, `Download chart (SVG)`, `Historical CSV (all weeks)`, and `Historical JSON`. Export popover PNG and SVG always capture the active national chart range, value mode, CPI toggle, and page theme. Close popover on `Esc` or outside click and restore focus to `#canesBoxExportMenuBtn`. Show inline status feedback and route errors to `#canesBoxAlert` (`role="alert"`). |
| R-5 | Add pure module `website/src/main/resources/static/js/lib/canes-box-export.js` exporting six symbols. `CANES_INDEX_SERIES_META` is frozen with `id`, `title`, `shortTitle`, `itemName`, `currency`, `taxBasis`, `cadence`, `regionScheme`, `benchmarkLabel`, `sourcePath`, `apiHistoryPath`, and `apiNearbyZipPath`. `buildPublicationChartSvg(options)` returns a standalone `1200x675` Quiet dark or light SVG using embedded system fonts and XML-escaped text. It handles empty weeks with a clean empty-state SVG and includes footer `Source: christopherbell.dev/canes-box-tracker · Weekly pre-tax Box Combo index · Week of <date>`. It forbids `<foreignObject>`, `<script>`, external `href` or `xlink:href`, `@import`, and CSS `url(...)`. `exportSvgToPngBlob(svgMarkup, width, height, options)` renders at 2x scale (`2400x1350` for `1200x675`) via canvas. It revokes object URLs in `finally` and rejects with causal `Error` messages when input, image load, context, or `toBlob` fails. `buildCanesBoxHistoricalCsv(weeks, options)` supports `{ metroName }` and emits header columns `week_start_date`, `national_average_usd`, `national_verified_metros`, `national_total_metros`, `metro_name`, `state`, `region`, `restaurant_name`, `restaurant_ref`, `price_usd`, `min_price_usd`, `max_price_usd`, `sample_count`, `quality_status`, `source_name`, `collected_on`. It applies RFC 4180 quoting and neutralizes spreadsheet formula prefixes (`=`, `+`, `-`, `@`, tab, CR). `buildCanesBoxHistoricalJson(history, options)` supports `{ metroName, generatedAt }` and outputs pretty JSON with `schemaVersion`, `generatedAt`, `series`, `filters`, `summary`, `latest`, and `weeks`. `buildCanesBoxCitationText(latest, url)` returns `Raising Cane's Box Index (Week of <date>). Weekly pre-tax Box Combo price index (<verified> verified metros, avg <price>). christopherbell.dev. <url>` or a clean no-data sentence. |
| R-6 | Add `website/src/test/js/canes-box-export.test.js`. Cover metadata fields, dark and light SVG themes, empty-data SVG, XML escaping, and forbidden external/canvas-taint constructs. Test 2x PNG dimensions, URL revocation on success and failure, and causal error propagation. Test historical CSV columns, `metroName` filtering, RFC 4180 quoting, and formula neutralization. Test JSON schema with deterministic `generatedAt` and citation formatting. |
| R-7 | Keep zero MoM UI copy, labels, or DOM IDs across template and scripts (`canesBoxMonthIndexNumber`, `canesBoxMonthIndexContext`, `Month over month`, `No MoM yet`). Preserve legacy `canesBoxPeriodTrends` export and monthly calendar-month YoY (`canesBoxMonthlyYearOverYear`). Preserve all 43 existing named exports in `website/src/main/resources/static/js/canes-box-tracker.js`. Keep unfiltered `buildCanesBoxCsv` output byte-identical to baseline. |
| R-8 | Edit only the nine owned files (`canes-box-tracker.html`, `tools.css`, `canes-box-tracker.js`, `canes-box-analytics.js`, `canes-box-chart.js`, `canes-box-views.js`, `canes-box-export.js`, `canes-box-tracker.test.js`, `canes-box-export.test.js`). Preserve dedicated stylesheet ownership in `tools.css` and the `@media (max-width: 720px)` `.canes-box-index-grid` block. Pass JS, CSS, accessibility, and incremental Gradle checks. Pass isolated browser checks in dark and light themes at `1440x900` and `390x844` with zero CSP or canvas taint errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Shell sets `data-index-series="raising-canes-box-combo"`, title, freshness strip with null fallback, and hero without MoM UI. Four tabs support arrow, `Home`, and `End` keys, hide inactive panels, and sync `?view=` alongside `?metro=`. |
| AC-2 | R-2 | All four tabs render their assigned panels. Clicking a region opens `Markets` with the active region pill. `Data & API` shows downloads, live quality counts, series metadata, citation copy, public endpoints only, scoped `curl`, and bounded `textContent` JSON preview. |
| AC-3 | R-3 | Drawer stays closed when `?metro=` is absent or unknown. Clicking `[data-jump-metro]`, table metro, or loading valid `?metro=<name>` opens `Metro Inspector` (`max-width: 560px` desktop, full-width mobile). Drawer shows `Compare with`, Metro Trend SVG, four-tile summary without MoM UI, store samples, scoped `curl`, and per-metro CSV/PNG/SVG downloads. `Esc`, backdrop, or close button deletes `?metro=` and restores focus safely. |
| AC-4 | R-4 | `Check ZIP` opens the local calculator and ZIP lookup dialog inside `.canes-box-container`; `Esc` and backdrop restore focus. `Export` popover manages `aria-expanded`, closes on `Esc`/outside click, offers all six actions, exports active national chart state, and routes errors to `#canesBoxAlert`. |
| AC-5 | R-5 | `canes-box-export.js` exports all six symbols matching exact metadata, SVG, PNG, CSV, JSON, and citation schemas. SVG excludes `<foreignObject>`, `<script>`, external `href`/`xlink:href`, `@import`, and `url(...)` and includes the exact footer. CSV enforces exact 16 columns, RFC 4180 quoting, and formula prefix neutralization. |
| AC-6 | R-6 | `canes-box-export.test.js` passes every Node test for metadata, dark/light/empty SVG, XML escaping, and taint guards. Tests also cover 2x PNG dimensions, URL revocation, errors, CSV columns/filters/escaping, JSON schema, and citation text. |
| AC-7 | R-7 | Zero MoM UI strings or IDs appear in template or scripts. Legacy `canesBoxPeriodTrends` remains exported. Monthly YoY matches baseline logic. All 43 existing named exports remain exported from `canes-box-tracker.js`. Golden test confirms unfiltered `buildCanesBoxCsv` is byte-identical. |
| AC-8 | R-8 | `git diff origin/main...HEAD --stat` lists only the nine owned files. `Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar` exits 0. Isolated Chromium passes empty and rich fixture checks in dark and light themes at `1440x900` and `390x844`. PNG magic bytes, `2400x1350` dimensions, zero console/CSP/overflow errors, inspected screenshots, and `Stop-Candidate.ps1` (`0` listeners) are recorded. |

## Verification
Run unit tests, incremental Gradle verification, and real-browser Playwright checks on the committed candidate SHA against the isolated `test` MongoDB runtime.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Node JS tests plus Playwright tab clicks, `ArrowLeft`/`ArrowRight`/`Home`/`End` navigation, hidden panel checks, null freshness strip, and `?view=` + `?metro=` URL sync. | PASS | HTTP 200 on `/canes-box-tracker` with `data-index-series="raising-canes-box-combo"`. Chrome Playwright verified empty freshness fallback, four WAI-ARIA tabs, `ArrowRight`/`ArrowLeft`/`Home`/`End`, hidden inactive panels, and `?view=`/`?metro=` coexistence. |
| AC-2 | Playwright checks across all four tabs with populated multi-week/multi-store route fixture, region-to-Markets cross-filter, and `Data & API` downloads/coverage/citation/endpoints/curl/JSON preview. | PASS | Verified all four tabs, South filter pill, clear button, and single-week Latest CSV. Verified counts (`6/7`, `5`, `1`, `1`, `4`), metadata, synced `?view=data` citation preview/copy, public endpoints, scoped `curl`, and bounded JSON preview. |
| AC-3 | Playwright checks confirming closed default load, unknown `?metro=` handling, `[data-jump-metro]` and table triggers, valid `?metro=Austin` load, `Compare with`, per-metro CSV/PNG/SVG downloads, and `Esc`/backdrop URL removal and focus restore. | PASS | Closed by default and for unknown `?metro=NoSuchMetro`. Opened via `[data-jump-metro]`, table row, and `?view=markets&metro=Austin`. Checked `<= 560px` desktop, `390px` mobile, Austin line, `2400x1350` PNG, and metro CSV. Verified hidden empty alert, URL removal, and focus restore to table trigger. |
| AC-4 | Playwright checks for `Check ZIP` modal (calculator input, invalid ZIP error, `Esc`/backdrop focus restore) and `Export` popover (`aria-expanded`, outside click, all six actions, inline feedback, clipboard error alert). | PASS | `Check ZIP` modal focused price input, compared `$13.49`, rejected `abc`, and restored focus on `Esc` and backdrop. `Export` popover stayed open on download, ran all six actions, and routed clipboard errors to `#canesBoxAlert`. |
| AC-5 | Pure unit checks in `canes-box-export.test.js` plus real Chromium PNG download magic-byte and `2400x1350` dimension checks under unchanged `SecurityConfig.java` CSP. | PASS | Unit tests verified all 12 frozen metadata fields, XML escaping, footer text, zero unsafe SVG elements, and 16-column formula-safe CSV. Chrome under unchanged `SecurityConfig.java` CSP exported dark and light PNGs with valid `\x89PNG\r\n\x1a\n` header, `2400x1350` IHDR dimensions, zero CSP violations, and zero console errors. |
| AC-6 | Run `node --test website/src/test/js/canes-box-export.test.js` and `:website:jsTest` via Gradle. | PASS | `node --test website/src/test/js/canes-box-export.test.js` passed all 8 unit tests. Incremental `:website:jsTest` passed all 464 tests. |
| AC-7 | Run `node --test website/src/test/js/canes-box-tracker.test.js` verifying all 43 exports, zero MoM UI, monthly YoY, and byte-identical golden CSV output. | PASS | `node --test website/src/test/js/canes-box-tracker.test.js` plus CSS and a11y suites passed all 69 tests including 43 existing exports, 6 new exports, zero MoM UI, monthly YoY, and byte-identical golden CSV. |
| AC-8 | Check `git diff origin/main...HEAD --stat`, run `Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar`, run Playwright dark/light desktop/mobile screenshots inspected via `read_file`, and confirm `Stop-Candidate.ps1` reports `0` listeners. | PASS | `git diff origin/main...HEAD --stat` shows 7 owned files only. Incremental `:website:check :website:bootBuildInfo :website:bootJar` exited 0 (`BUILD SUCCESSFUL`). All 13 screenshots inspected via `read_file` with zero overflow. `Stop-Candidate.ps1` confirmed `port 62633 listeners: 0` and `port 62632 listeners: 0`. |

## Architecture

### Current Architecture
- `canes-box-tracker.html` renders nine stacked sections inside a single vertical scroll container.
- `canes-box-tracker.js` loads history once and binds all controls at page root. It renders chart, insights, regions, histogram, calculator, ZIP lookup, metro trend, and table simultaneously.
- No standalone SVG/PNG export module, historical JSON export, citation builder, or dialog focus manager exists.

```mermaid
flowchart TD
    Template["canes-box-tracker.html (9 stacked sections)"] --> Entry["canes-box-tracker.js"]
    Entry --> Analytics["lib/canes-box-analytics.js"]
    Entry --> Chart["lib/canes-box-chart.js"]
    Entry --> Views["lib/canes-box-views.js"]
    Entry --> Api["GET /api/canes-box-tracker/2026-06-04/history"]
```

### New Architecture
- `canes-box-tracker.html` renders a pinned header with four tabs (`Overview`, `Regions`, `Markets`, `Data & API`), `Export` popover, `Check ZIP` modal, and `Metro Inspector` drawer inside `.canes-box-container`.
- `lib/canes-box-export.js` provides series metadata, standalone `1200x675` SVG, 2x PNG canvas export, historical CSV, JSON, and citation text.
- `canes-box-tracker.js` manages tabs (`?view=`), dialog focus restoration, rendering, exports, and `?metro=` sync while keeping all 43 existing exports.

```mermaid
flowchart TD
    Header["Pinned Header + 4 Tabs + Popover"] --> Entry["canes-box-tracker.js"]
    Entry --> Panels["Overview | Regions | Markets | Data & API"]
    Entry --> Dialogs["Metro Inspector Drawer & Check ZIP Modal"]
    Entry --> Analytics["lib/canes-box-analytics.js"]
    Entry --> Chart["lib/canes-box-chart.js"]
    Entry --> Views["lib/canes-box-views.js"]
    Entry --> Export["lib/canes-box-export.js (NEW)"]
    Export --> SvgPng["Standalone SVG & 2x PNG Blob"]
    Export --> DataOut["Historical CSV, JSON & Citation"]
```

#### Impact
- Readers get focused research views and on-demand inspection windows with less vertical clutter and cleaner mobile ergonomics.
- Researchers gain self-contained, attributed chart graphics and complete historical datasets without touching backend APIs or CSP headers.
- All 43 existing module exports, CSV formats, monthly YoY semantics, and zero-MoM UI guarantees remain intact.

## Assumptions
- `website/src/main/java/dev/christopherbell/configuration/security/SecurityConfig.java` line 69 sets `img-src 'self' data: blob: https:`, allowing self-contained SVG blobs onto a canvas without tainting or CSP violations.
- Local candidate verification uses isolated MongoDB `test` via `ops\local\Start-Candidate.ps1` and shared Playwright venv at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv`.
- Populated multi-week/multi-store verification uses Playwright route interception against the live candidate page so no direct database writes occur.

## Risks
- Risk: SVG-to-PNG canvas export triggers a CSP violation or tainted canvas error in Chromium. Mitigation: inline styles with system fonts only, forbid `<foreignObject>` and external URLs, test real Chromium under unchanged CSP, and stop/report if blocked.
- Risk: Hidden tab panels report `clientWidth === 0` when rendering charts before a tab becomes visible. Mitigation: render/resize visible charts whenever a tab or drawer opens and handle zero widths with safe fallback widths.
- Risk: Modal/drawer focus traps break keyboard navigation or leak listeners. Mitigation: centralize open/close, `Esc`, backdrop click, dynamic Tab wrapping, and focus restoration in one small controller per dialog.
- Risk: Template or CSS edits regress existing `a11y-markup.test.js`, `feature-stylesheets.test.js`, or `canes-box-tracker.test.js` assertions. Mitigation: keep dedicated stylesheet ownership in `tools.css`, keep dialogs inside `.canes-box-container`, keep the `@media (max-width: 720px)` closing brace intact, and update only the moved `#canesBoxShareBtn` test.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate SHA.
- [x] Independent Step 2 spec review returns `ready` with zero blockers.
- [x] Independent Step 5 combined review returns `ready` with zero blockers.
- [x] Durable verification report is saved and validated under `.git/builder-evidence/`.
- [x] Preflight passes with `preflight_spoke_pr.py --fetch` and pull request is created against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-28` for project `christopherbell-dev` at baseline `684ba5f1cb622cc7362c09aae8cacfc7b5147bbc`.
- Worktree: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\canes-pro-workspace` on branch `work/canes-pro-workspace`.
- Title intentionally uses `Raising Cane's Box Index` with apostrophe and export footer uses canonical `christopherbell.dev/canes-box-tracker`.
- Revision after Step 2 review (`changes_requested`, 3 blockers, prior fingerprint `eb4edf36590700ae3b60116f9c3684a98ce4846025fdc23067f5e9000eed6fee`): specified export schemas and taint guards. Scoped zero-MoM to UI while preserving `canesBoxPeriodTrends` and 43 exports. Defined tab, dialog, URL, empty-state, and endpoint contracts.
- Step 5 combined review (`73396c5f-39b7-4a90-b5d1-0fcbc654acda`): initial `changes_requested` (2 blockers, 5 warnings) resolved on `bd69b2f0a8ee731221c5e4f750656c3beb590b04`. Re-review returned `ready` with `0` blockers and `0` warnings.
- Merged `origin/main` (`351944526aa6db8b3cc950d811dca8ceeb9b345f`) cleanly via `ort` into `58bba632873caa5726fda383589ae267f6fc44ac`. Re-verified Gradle, Node, and isolated Playwright smoke checks.
- Outcome: PR #1713 (`https://github.com/azurras/christopherbell.dev/pull/1713`) passed CI and merged verified head `58bba632873caa5726fda383589ae267f6fc44ac` as `8745289918be75b1fafacffb13be32c5b2a7b14d`. Production readback confirmed revision `8745289`.
