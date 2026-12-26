# Spec: Canes Box Index visual polish, module split, and mobile table fix

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`a82c7901d3f155ecdee7a233466a17eb55178d4b4c284bd356d330e1259598ce`)
- **Revision:** `69ac7cc9939178c554759c396878ff73bdb3b23f`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\canes-polish\canes-box-index-visual-polish-module-split-and-mobile-table-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Visitors on `/canes-box-tracker` see muted prices in Recent Price Moves, a stuck `Copied` button after double-click, and a clipped mobile Tracked Stores table. Edge cases in analytics and one oversized page script also raise maintenance risk.

- `.canes-box-sample-price` overrides `.canes-box-index-higher` and `.canes-box-index-lower` color in `tools.css`, so price moves render neutral ink instead of red or teal.
- `#canesBoxShareBtn` captures `shareBtn.textContent` on every click without clearing the prior timer, so two clicks within `1600ms` leave the label stuck on `Copied`.
- `canesBoxIntraMetroSpreads` coerces `null` store sample prices to `0`, `buildUsFoodCpiSeries` omits a finite-number check, and `computeChartScale` allows a `36px` label gap fallback.
- `canes-box-tracker.js` holds 1,217 lines combining SVG chart rendering, view markup helpers, analytics re-exports, state, and DOM wiring.
- At `390×844`, the six-column `Tracked Stores` table clips `OFFICIAL_API` inside a narrow horizontal scroller.

## Goals
- Restore red and teal delta colors on Recent Price Moves in dark and light themes (`R-1`).
- Keep the Copy link button label accurate across rapid double-clicks and clipboard failures (`R-2`).
- Reject `null` or non-finite prices in analytics and enforce `>= 64px` spacing between chart X-axis labels (`R-3`).
- Split chart and view markup into focused ES modules while keeping every existing public export identical (`R-4`).
- Render the mobile `Tracked Stores` table at `390×844` without clipping `OFFICIAL_API` or creating page overflow (`R-5`).
- Add regression tests covering every defect and preserved export (`R-6`).

## Non-Goals
- No changes to backend Java controllers, services, models, or MongoDB collections.
- No changes to `index.html`, `main.css`, `canes-box-tracker.html`, WFL, Void, or `docs/specs/`.
- No changes to `bindCanesBoxCurlCopyControl` public signature or existing copy-curl test contracts.
- No Music feature-map run locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Ensure `.canes-box-sample-price` combined with `.canes-box-index-higher` uses `var(--cb-danger)` and combined with `.canes-box-index-lower` uses `var(--cb-accent)` in dark and light themes. |
| R-2 | Bind `#canesBoxShareBtn` with constant base label `Copy link` and `clearTimeout` cancellation so rapid clicks within `1600ms` reset cleanly to `Copy link`. |
| R-3 | Guard `s.price != null && Number.isFinite(Number(s.price))` in `canesBoxIntraMetroSpreads`, guard `week?.averagePrice != null && Number.isFinite(Number(week.averagePrice))` in `buildUsFoodCpiSeries`, and enforce `>= 64px` gap on `computeChartScale` `xLabels`. |
| R-4 | Extract chart SVG helpers into `static/js/lib/canes-box-chart.js` and view markup helpers into `static/js/lib/canes-box-views.js`, keeping `canes-box-tracker.js` below 1,000 lines with all 29 original exports intact. |
| R-5 | Style the `Tracked Stores` table below `720px` as stacked labeled rows with `data-label` attributes so `OFFICIAL_API` displays unclipped at `390×844` with zero page overflow. |
| R-6 | Add regression tests in `website/src/test/js/canes-box-tracker.test.js` covering double-click Copy link, null `storeSamples` price, non-finite CPI week, `>= 64px` chart label spacing, and all 29 preserved exports. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Recent Price Moves render `var(--cb-danger)` for hikes and `var(--cb-accent)` for drops in dark and light themes; spreads stay `var(--cb-ink)`. |
| AC-2 | R-2 | Clicking `#canesBoxShareBtn` twice within `1600ms` cancels the first timer, restores `Copy link` after the second delay, and alerts without changing label on clipboard error. |
| AC-3 | R-3 | `canesBoxIntraMetroSpreads` ignores `null` sample prices, `buildUsFoodCpiSeries` drops non-finite `averagePrice` weeks, and consecutive `computeChartScale` `xLabels` are always at least `64px` apart. |
| AC-4 | R-4 | `canes-box-chart.js` and `canes-box-views.js` hold extracted helpers, `canes-box-tracker.js` has fewer than 1,000 lines, and all 29 original named exports exist on `canes-box-tracker.js`. |
| AC-5 | R-5 | At `390×844` in dark and light themes, `Tracked Stores` displays `OFFICIAL_API` without clipping and `document.documentElement.scrollWidth <= window.innerWidth`. |
| AC-6 | R-6 | All regression tests pass in `:website:jsTest`, `node --check` passes on every touched JS file, and the isolated candidate passes the 10 non-Music feature groups. |

## Verification
Run targeted JS checks, Gradle build verification, isolated MongoDB `test` candidate workflows, and Playwright browser checks with dark and light desktop and `390×844` mobile screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect computed CSS color of `.canes-box-sample-price.canes-box-index-higher` and `.canes-box-index-lower` in Playwright dark and light modes, plus visual screenshot review. | PASS | Playwright verified hikes (`rgb(248, 113, 113)` dark, `rgb(185, 28, 28)` light), drops (`rgb(79, 209, 197)` dark, `rgb(15, 118, 110)` light), and neutral spreads (`rgb(243, 244, 246)` dark, `rgb(17, 24, 39)` light). Screenshots inspected via `read_file`. |
| AC-2 | Run unit test calling `bindCanesBoxShareControl` with fake timers for double-click and error paths, plus Playwright double-click check on `#canesBoxShareBtn`. | PASS | Node tests verified double-click timer cancellation, error-while-Copied timer preservation, and unavailable-clipboard alert. Playwright double-click returned `Copied`, `Copied`, then `Copy link` after `1850ms`. |
| AC-3 | Run regression tests in `canes-box-tracker.test.js` with `price: null` store sample, `NaN`/`Infinity` CPI weeks, and narrow `computeChartScale` width. | PASS | Node regression tests passed for `price: null`/non-finite `storeSamples`, non-finite CPI weeks, and strict `>= 64px` `xLabels` gap (`width: 122` and `220`). Playwright verified chart label gaps `>= 64px` (`638px`). |
| AC-4 | Check line counts of split modules, import syntax with `node --check`, and run export-preservation test asserting all 29 original exports exist. | PASS | `node --check` passed on all 5 JS files. Line counts: `canes-box-tracker.js` 621, `canes-box-analytics.js` 724, `canes-box-chart.js` 145, `canes-box-views.js` 400. All 29 original exports verified as functions. |
| AC-5 | Render `/canes-box-tracker` at `390×844` in Playwright dark and light modes, verify `scrollWidth <= innerWidth` and unclipped `OFFICIAL_API`, and inspect screenshots via `read_file`. | PASS | At `390×844` dark and light: `scrollWidth` 390/390, `.table-responsive` 332/332, all `OFFICIAL_API` cells inside wrapper, selected row highlight and empty `colspan="6"` filter row verified visually. |
| AC-6 | Run `:website:jsTest`, full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, and all 10 non-Music feature groups against the isolated candidate. | PASS | Targeted Node tests passed (43/43). All 10 non-Music feature groups passed (13/13, seed 42, zero leftover listeners). Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passed (Case 1, `--timeout-seconds 900`). |

## Architecture

### Current Architecture
- `canes-box-tracker.js` imports `canes-box-analytics.js` and holds chart SVG builders, view markup builders, curl helpers, state, and DOM listeners in one 1,217-line file.
- `tools.css` defines `.canes-box-index-higher` and `.canes-box-index-lower` before `.canes-box-sample-price`, letting `.canes-box-sample-price` override delta colors.
- `tools.css` renders the six-column `Tracked Stores` table horizontally inside `.table-responsive` on narrow viewports.

```mermaid
flowchart TD
    Template["canes-box-tracker.html"] --> Entry["canes-box-tracker.js (1217 lines)"]
    Entry --> Analytics["lib/canes-box-analytics.js"]
    Entry --> Util["lib/util.js"]
    Template --> Css["tools.css"]
```

### New Architecture
- `lib/canes-box-analytics.js` owns pure analytics, CSV export, chart scale, and pure numeric/price formatting helpers (`formatUsd`, `formatSignedUsd`, `formatSignedPercent`, `normalizeMetroName`).
- `lib/canes-box-chart.js` owns `canesBoxChartPoints` and `canesBoxChartMarkup`.
- `lib/canes-box-views.js` owns period/quality/date formatting, official API curl helpers, market summary, movers, spreads, metro trend, ZIP result, and table row markup helpers.
- `canes-box-tracker.js` re-exports all 29 original public exports (plus `bindCanesBoxShareControl`) and keeps DOM state, fetch flow, event wiring, and `clearTimeout`-guarded copy-link handling.
- `tools.css` raises specificity for `.canes-box-sample-price` delta states and converts `.canes-box-table` to stacked `data-label` cards at `max-width: 720px`.

```mermaid
flowchart TD
    Template["canes-box-tracker.html"] --> Entry["canes-box-tracker.js"]
    Entry --> Views["lib/canes-box-views.js"]
    Entry --> Chart["lib/canes-box-chart.js"]
    Entry --> Analytics["lib/canes-box-analytics.js"]
    Views --> Chart
    Views --> Analytics
    Chart --> Analytics
    Analytics --> Util["lib/util.js"]
    Template --> Css["tools.css"]
```

#### Impact
- Zero circular module dependencies and zero HTML template edits.
- Existing callers and tests importing from `canes-box-tracker.js` continue working without import path changes.
- Mobile visitors read `Tracked Stores` rows without horizontal table clipping.

## Assumptions
- All 29 existing named exports from `canes-box-tracker.js` define the public JavaScript module contract.
- The local host runs the isolated MongoDB `test` candidate through `ops\local\Start-Candidate.ps1` and `ops\local\Stop-Candidate.ps1`.
- The `/music` feature group stays excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks
- Missing or renamed re-exports in `canes-box-tracker.js` break callers or tests. Mitigation: add an explicit export-preservation test.
- Moving pure formatters into `canes-box-analytics.js` introduces circular imports if done carelessly. Mitigation: keep the dependency graph strictly acyclic (`util -> analytics -> chart -> views -> tracker`).
- Stacked mobile table CSS can disturb the empty-state `colspan="6"` row or selected row highlight. Mitigation: exclude `td[colspan]` from flex layout and verify empty and selected rows visually at `390×844`.
- CSS specificity fix can accidentally color intra-metro spread gaps. Mitigation: scope delta colors strictly to `.canes-box-index-higher` and `.canes-box-index-lower`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] All 10 non-Music feature groups pass against the isolated MongoDB `test` candidate.
- [x] Dark and light desktop and `390×844` mobile screenshots are visually inspected via `read_file`.
- [x] `Stop-Candidate.ps1` completes with zero leftover listeners.
- [x] Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passes via `record_run.py run`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR preflight passes and PR is created without merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-26` for assignment `mgr-canes-polish` in project `christopherbell-dev`.
- Base revision: `ac991340c70fda62b3199dfe6c6b559c8a555922` (`origin/main`).
- Assigned worktree: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\canes-polish` on branch `work/canes-polish` (port `18004`).
- Step 2 spec review (`independent-reviewer`, `c0b2fcd5-4666-4e5e-89b7-046614899848`): `ready`, `0` blockers, fingerprint `a82c7901d3f155ecdee7a233466a17eb55178d4b4c284bd356d330e1259598ce`.
- Step 5 combined review (`independent-reviewer`, `47a09628-5edd-42f0-9eb2-28a62b6d9bc6`): `ready`, `0` blockers, candidate `50b0c34a36707f41d923b5cd23987627108e0de3` (later superseded by auto-update onto `main` `4c4001cb97ff180db1e689cb7863c03b0f480ad2`).
- Step 5 combined re-review (`independent-reviewer`, `47a09628-5edd-42f0-9eb2-28a62b6d9bc6`): `ready`, `0` blockers, candidate `69ac7cc9939178c554759c396878ff73bdb3b23f`, report `.git/builder-evidence/2026-12-26-16-55-christopherbell-dev-69ac7cc9-canes-box-index-visual-polish-reverify.md`.
- Delivery: PR #1693, verified candidate `69ac7cc9939178c554759c396878ff73bdb3b23f` (auto-updated from `50b0c34a36707f41d923b5cd23987627108e0de3` onto `4c4001cb`; diff vs `4c4001cb` byte-for-byte identical), merge SHA `aa0ee584a13705426bf41128578faebb5c4acac4`, live deployed SHA `aa0ee58`.
- Updated verification report: `.git/builder-evidence/2026-12-26-16-55-christopherbell-dev-69ac7cc9-canes-box-index-visual-polish-reverify.md`.
- Reviews: Step 2 `independent-reviewer` (`c0b2fcd5`) `ready`, `0` blockers; Step 5 `independent-reviewer` (`47a09628`) `ready`, `0` blockers on `69ac7cc9`.
