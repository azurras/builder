# Spec: Fix Canes Box Index quiet regressions and finish editorial styling

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`cf3b301f69605bd3304a19a3647eaab9cd401ec6a4a972e0933df73d1e475b19`)
- **Revision:** `2ac60f346956f460dfe0c676ab6274205f285085`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`<worktrees>/.scratch/canes-quiet-fix/plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Codex PR #1694 (`499e1e3cfab8892192f6f069dfe7deeaf13ec5a3`) partially applied the Quiet Japanese editorial style to `/canes-box-tracker` and introduced layout, chart, and specificity regressions. The lower half of the page still renders boxed Bootstrap cards and default blue or teal control styles.

- `.canes-box-metrics strong` overrides `.canes-box-index-higher` and `.canes-box-index-lower`, so MoM and YoY trends lose semantic color.
- `.canes-box-chart-dot` uses `opacity: 0`, hiding weekly data points until hover or focus, and the `$` mode area wash was removed.
- `renderMetroTrend()` omits container width, `ResizeObserver` skips `#canesBoxMetroTrendPanel`, and `.canes-box-metro-chart svg` keeps `min-width: 36rem`, overflowing `390x844` mobile screens.
- Mobile layout relies on `grid-area: 3 / 2` for `#canesBoxShareBtn`, creating fragile alignment with `.canes-box-summary`.
- Toolbar `:hover` shares the exact bold `2px` accent underline with `.is-active`, making two buttons appear active at once.
- Lower sections (KPIs, insights, calculator, ZIP lookup, Metro Trend strip, curl details, Tracked Stores table, inputs, and buttons) remain boxed Bootstrap components.

## Goals
- Restore semantic MoM and YoY delta colors across dark and light modes (`R-1`).
- Restore visible weekly chart points, subtle `$` mode area wash, and full Metro Trend responsiveness without mobile overflow (`R-2`, `R-3`).
- Replace the brittle share-button grid hack with a flex hero header row and separate active from hover toolbar styles (`R-4`, `R-5`).
- Complete the Quiet Japanese editorial aesthetic across the entire lower half of `/canes-box-tracker` without Bootstrap blue or teal rings (`R-6`).
- Preserve all existing tracker functionality, public JS exports, narrow-width chart invariants, and verify with unit and browser checks (`R-7`).

## Non-Goals
- Do not edit `main.css`, `quiet.css`, `void.css`, `whats-for-lunch.css`, `profile.css`, `messages.css`, `home-feed.js`, or other templates owned by sibling work.
- Do not alter backend Java controllers, MongoDB schemas, API contracts, or `/music`.
- Do not edit `docs/specs/`, push to Builder `main`, or merge pull requests during this worker run.
- Do not modify VIN Decoder, ZIP Coordinates, or Site Monitor styles in `tools.css`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `.canes-box-metrics strong.canes-box-index-higher`, `.canes-box-index-lower`, and `.canes-box-index-neutral` override `.canes-box-metrics strong` using `--cb-danger`, `--cb-success`, and `--cb-ink`. |
| R-2 | Every weekly chart point renders a visible `.canes-box-chart-dot` (`r="3.5"`, stroke `var(--cb-bg)`), highlights `:last-child`, `:hover`, and `:focus-visible`, and `$` mode renders `.canes-box-chart-area` with `var(--cb-accent-soft)`. |
| R-3 | `renderMetroTrend()` passes measured chart container width into `canesBoxMetroTrendMarkup` and `canesBoxChartMarkup`, `ResizeObserver` tracks both charts while preserving focus, and `.canes-box-metro-chart svg` drops `min-width: 36rem`. |
| R-4 | Hero title, subtitle, and `#canesBoxShareBtn` sit inside `.canes-box-hero-row` flex layout on desktop and mobile, removing `grid-area: 3 / 2` and `grid-area: 3 / 1`. |
| R-5 | Toolbar buttons (`3M`, `6M`, `1Y`, `All`, `$`, `% Change`, `vs. US Food CPI`) reserve the bold `2px` `--cb-accent` underline and medium weight for `.is-active`; `:hover` uses a muted shift only. |
| R-6 | All lower `/canes-box-tracker` sections, tables, mobile cards, inputs, `#canesZipLookupBtn`, secondary buttons, and focus states use cohesive Quiet hairline styling with zero Bootstrap blue `#0d6efd` or teal focus rings. |
| R-7 | All existing features, 29 JS exports, narrow `width: 334` label-gap invariant (`>= 64px`), and new unit and Playwright checks pass across dark and light `1440x900` and `390x844` viewports. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Computed color of MoM/YoY `strong` elements matches `--cb-danger` for `.canes-box-index-higher`, `--cb-success` for `.canes-box-index-lower`, and `--cb-ink` for `.canes-box-index-neutral` in both dark and light modes. |
| AC-2 | R-2 | Every `.canes-box-chart-dot` has `opacity: 1`, `r="3.5"`, and `stroke: var(--cb-bg)`; `:last-child`, `:hover`, and `:focus-visible` use `--cb-accent` with hover/focus radius `5.5`–`6`; `$` mode renders `.canes-box-chart-area` with `var(--cb-accent-soft)` only when `primary.length > 1`, and `% Change` omits it. |
| AC-3 | R-3 | Metro Trend SVG `viewBox` width matches container width without `min-width: 36rem`, `ResizeObserver` updates both charts while preserving focused element index and `<details>` open state, and `390x844` has zero horizontal overflow. |
| AC-4 | R-4 | Single-column `.canes-box-container` holds `.canes-box-hero-row` with `#canesBoxShareBtn` aligned top-right (`align-self: flex-start`) on `1440x900` and stacked below the subtitle on `390x844`, with zero `grid-area: 3 / 2` rule in `tools.css`. |
| AC-5 | R-5 | Active toolbar buttons show a `2px` `--cb-accent` underline and medium weight while hovered inactive buttons do not match the active underline or weight. |
| AC-6 | R-6 | Lower sections use transparent hairline Quiet styling, `#canesZipLookupBtn` uses `--cb-accent-fill`, focused inputs/buttons use `--cb-accent` without Bootstrap blue or teal rings, and `OFFICIAL_API` fits unclipped on `390x844`. |
| AC-7 | R-7 | All 29 JS exports, `width: 334` spacing invariant, Gradle `:website:check`, Node tests, isolated MongoDB startup/teardown (`0` leftover listeners), and Playwright checks/screenshots pass. |

## Verification
Run native Node/Gradle checks plus isolated runtime and real-browser Playwright checks covering both empty live responses and populated multi-week fixtures.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect CSS specificity and verify computed dark/light MoM/YoY colors in Playwright on populated fixture. | PASS | Real Chrome CDP verified dark/light higher (`rgb(248,113,113)`/`rgb(185,28,28)`), lower (`rgb(74,222,128)`/`rgb(22,101,52)`), and neutral (`rgb(237,234,223)`). |
| AC-2 | Assert chart SVG markup in Node tests and verify dot opacity, stroke, accent highlight, and `$` vs `% Change` area wash in Playwright. | PASS | Node tests passed `r="3.5"` dots and USD-only area wash. Real Chrome verified `opacity: 1`, `--cb-bg` stroke, hover/focus `r: 5.5` `--cb-accent`, and `% Change` omission. |
| AC-3 | Assert `width` forwarding in Node tests and verify Metro SVG `viewBox`, `ResizeObserver` focus retention, and `390x844` zero overflow in Playwright. | PASS | Node test passed `width: 358` forwarding. Chrome verified Metro `viewBox` matches container, no `min-width: 36rem`, resize keeps `<details open>` plus point/summary focus, and zero `390x844` overflow. |
| AC-4 | Inspect template/CSS and verify desktop top-right and mobile stacked `#canesBoxShareBtn` bounding boxes in Playwright without `grid-area: 3 / 2`. | PASS | Node test confirms `.canes-box-hero-row` and no `grid-area: 3 / 2`. Chrome verified top-right desktop placement and stacked mobile placement without collision. |
| AC-5 | Inspect CSS and verify computed `.is-active` vs `:hover` underline and font weight on toolbar buttons in Playwright. | PASS | Chrome verified `.is-active` uses weight `500` and `2px` `--cb-accent` underline while hovered `3M` uses weight `400` and `1px` `rgb(121, 126, 115)` underline. |
| AC-6 | Verify computed colors, borders, focus rings, button fills, table/mobile card layout, and `OFFICIAL_API` bounds in Playwright plus visual screenshot review. | PASS | Chrome verified transparent KPI/insight/table rows, terracotta `#canesZipLookupBtn`, zero blue/teal focus rings, unclipped `OFFICIAL_API` on `390x844`, and 7 inspected screenshots. |
| AC-7 | Run `:website:check`, `node --test`, `node --check`, isolated MongoDB `Start-Candidate.ps1`/`Stop-Candidate.ps1`, and Playwright suite at `1440x900` and `390x844`. | PASS | `62/62` Node tests, `:website:check :website:bootBuildInfo :website:bootJar`, isolated `test` MongoDB checks, Chrome CDP suite, and clean teardown (`0` listeners) all passed. |

## Architecture

### Current Architecture
- `canes-box-tracker.html` places `#canesBoxShareBtn` as a sibling grid child alongside `.canes-box-hero` and `.canes-box-summary`.
- `tools.css` mixes Quiet editorial styling above the fold with legacy boxed Bootstrap cards, `opacity: 0` dots, `min-width: 36rem` Metro SVG, and low-specificity trend classes.
- `canes-box-chart.js` omits the `$` mode area path and emits `r="4.5"` hidden dots.
- `canes-box-views.js` calls `canesBoxChartMarkup` without forwarding a `width` option.
- `canes-box-tracker.js` observes only `#canesBoxChart` and never passes container width to `renderMetroTrend()`.

```mermaid
flowchart TD
    Template["canes-box-tracker.html"] --> Grid["Brittle 2-col grid + grid-area 3/2"]
    Tracker["canes-box-tracker.js"] --> ChartOnly["ResizeObserver on #canesBoxChart only"]
    Tracker --> Views["canesBoxMetroTrendMarkup (default width 720)"]
    Views --> Chart["canesBoxChartMarkup (no area wash, hidden dots)"]
    ToolsCss["tools.css"] --> Split["Editorial hero + boxed Bootstrap lower half"]
```

### New Architecture
- `canes-box-tracker.html` wraps `<header class="canes-box-hero">` and `#canesBoxShareBtn` inside `<div class="canes-box-hero-row">` inside a single-column `.canes-box-container`.
- `tools.css` aligns `#canesBoxShareBtn` top-right (`align-self: flex-start`) on desktop and stacks it on mobile. All Quiet overrides scope under `body.canes-box-tracker-page .canes-box-container` to beat `(0, 3, 1)` specificity.
- `canes-box-chart.js` emits `.canes-box-chart-area` on `$` mode when `primary.length > 1` and `r="3.5"` visible dots.
- `canes-box-views.js` accepts and forwards `width` into `canesBoxChartMarkup`.
- `canes-box-tracker.js` measures container width for Metro Trend and observes both `#canesBoxChart` and `#canesBoxMetroTrendPanel`, preserving keyboard focus (chart point, `<summary>`, or `.canes-box-copy-curl`) and open curl details on resize.

```mermaid
flowchart TD
    Template["canes-box-tracker.html"] --> HeroRow["Flex .canes-box-hero-row"]
    Tracker["canes-box-tracker.js"] --> BothObs["ResizeObserver on both charts + focus preserve"]
    Tracker --> Views["canesBoxMetroTrendMarkup (measured width)"]
    Views --> Chart["canesBoxChartMarkup (area wash on $, visible dots)"]
    ToolsCss["tools.css"] --> Unified["Unified Quiet editorial system + zero Bootstrap rings"]
```

#### Impact
- Changes only the 6 assigned `/canes-box-tracker` files; sibling Quiet pages and other tools stay untouched.
- Keeps all existing API endpoints, public named JS exports, DOM IDs, and interactive flows compatible.
- Fixes mobile horizontal overflow, invisible chart data points, lost MoM/YoY trend colors, and misleading toolbar hover state.

## Assumptions
- The worktree starts from `origin/main` at `499e1e3cfab8892192f6f069dfe7deeaf13ec5a3`.
- `quiet.css` continues to load after `main.css` and before `tools.css`, supplying `--quiet-serif` and Quiet palette tokens.
- `/music` remains excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.
- Local candidate verification uses isolated loopback MongoDB database `test` via `Start-Candidate.ps1` and `Stop-Candidate.ps1`.

## Risks
- Unintended style bleed into VIN Decoder, ZIP Coordinates, or Site Monitor in `tools.css`. Mitigation: scope every rule strictly under `.canes-box-*`.
- `main.css` sets teal focus shadows at `(0, 3, 1)` on `.form-control:focus` and `.form-select:focus`, `--bs-table-bg` at `(0, 2, 1)` on `.table`, and Bootstrap leaves `.btn-primary` blue (`#0d6efd`). Mitigation: match or exceed `(0, 3, 1)` specificity using `body.canes-box-tracker-page .canes-box-container ...` rules in `tools.css`.
- `ResizeObserver` re-rendering `#canesBoxMetroTrendPanel` risks looping if triggered by height changes. Mitigation: guard re-render on `clientWidth` inequality only.
- Existing `a11y-markup.test.js` regex checks `.canes-box-index-grid` inside `@media (max-width: 720px)`. Mitigation: preserve that exact breakpoint block and run Node tests.
- Re-rendering `#canesBoxMetroTrendPanel` on resize risks dropping keyboard focus on chart points, `<summary>`, or `.canes-box-copy-curl`, or closing `<details class="canes-box-curl-details">`. Mitigation: capture and restore focused element and `open` state.

## Definition of Done
- [x] All 6 assigned files implement `R-1` through `R-7` with zero edits outside owned paths.
- [x] Unit tests, JS syntax checks, and Gradle `:website:check` pass on the committed candidate SHA.
- [x] Isolated MongoDB candidate verification and Playwright dark/light checks (`1440x900` and `390x844`) pass with inspected screenshots and `0` leftover listeners.
- [x] Verification report is saved in `.git/builder-evidence/` and validated against this spec.
- [x] Independent combined review returns `ready` with zero blockers on the committed candidate SHA.

## Open Questions
- None.

## Implementation Notes
- Initial authority: dispatched by Chief of Staff (`b83ca505-8006-44cf-8774-8dc415be629c`) on `2026-12-27` for `christopherbell-dev`.
- Step 2 spec review: `independent-reviewer` (`29254d16-a26c-45be-9ab4-7405fecaf6b6`) returned `ready` with `0` blockers on fingerprint `cf3b301f69605bd3304a19a3647eaab9cd401ec6a4a972e0933df73d1e475b19`.
- Step 5 combined review: `independent-reviewer` (`23a9bf55-9850-440e-a1cb-923f664e3757`) returned `ready` with `0` blockers and `2` optional warnings on candidate `2ac60f346956f460dfe0c676ab6274205f285085`.
- Scope stops after committing on `work/canes-quiet-fix`, saving evidence, and passing Step 5 combined review (`ready`, `0` blockers). Do not touch `docs/specs/`, Builder `main`, or merge PRs.
- PR #1695 (`https://github.com/azurras/christopherbell.dev/pull/1695`) merged verified candidate `2ac60f346956f460dfe0c676ab6274205f285085` as `ac4d90c47b2c852db7595f43da7343f831562bed`. Production readback confirmed revision `ac4d90c`.
