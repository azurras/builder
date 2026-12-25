# Spec: CSS architecture cleanup and token consolidation

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `css-cleanup-spec-reviewer` (`b3cbec8d4fff49c1738b8a623fc95c4c30a2c2eee62077c5e44e5fa96aaaca19`)
- **Revision:** `0ada832574daad0c213bbbdf5d5bb9b11fd58bee`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/css-architecture-cleanup-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
`main.css` is 5,814 lines and holds feature-only rules for Back Office, Messages, Notifications, and public tools alongside shared shell styles. Six split feature stylesheets also hardcode dark hex values instead of consuming shared `--cb-*` custom properties.

- Back Office, Messages/Notifications, and tool styles (`VIN`, `ZIP`, `Canes`, `Site Monitor`) live inside `main.css`.
- Adding a light/dark/system theme toggle requires duplicating hex overrides across six feature stylesheets unless they consume `--cb-*` tokens.
- Unreferenced legacy files `blog.css` and `simple.css` remain in `static/css/`.
- Base `.post-avatar` keeps an overridden `box-shadow: 0 0 0 5px #ffffff;` rule.

## Goals
- Split Back Office, Messages/Notifications, and tool styles out of `main.css` into three dedicated stylesheets (`R-1`).
- Convert all six existing split feature stylesheets to consume `--cb-*` tokens with dark fallbacks (`R-2`).
- Fix the base `.post-avatar` shadow ring and remove dead duplicate rules from `main.css` (`R-3`).
- Delete unreferenced legacy stylesheets `blog.css` and `simple.css` (`R-4`).
- Keep `/survive` (`survive.css`), `/thebell` (`thebell.css`), and all visual output unchanged (`R-5`).
- Update stylesheet ownership tests, a11y test paths, and `static/css/README.md`, and verify locally in Chrome (`R-6`).

## Non-Goals
- Do not change Java backend code, REST APIs, routes, or JavaScript behavior.
- Do not add a theme toggle in this delivery. That work belongs to the next delivery.
- Do not change `/survive` (`survive.css`) or `/thebell` (`thebell.css`).
- Do not change visual appearance, spacing, colors, or responsive breakpoints.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Extract feature-only rules from `main.css` into three dedicated stylesheets: `back-office.css`, `messages.css`, and `tools.css`. Link `back-office.css` in `back-office.html` after `main.css`, keeping `command-center.css` before `main.css`. Link `messages.css` in `messages.html` and `notifications.html` after `main.css`. Link `tools.css` in `vin-decoder.html`, `zip-coordinates.html`, `canes-box-tracker.html`, and `site-monitor.html` after `main.css`. |
| R-2 | Update `void-discovery.css`, `whats-for-lunch.css`, `command-center.css`, `shared-folder.css`, `music.css`, and `site-media-player.css` to consume `--cb-*` custom properties with dark fallback values. Preserve exact dark colors, focus outlines, contrast, and responsive rules. |
| R-3 | Keep `@import url("/webjars/bootstrap/5.3.8/css/bootstrap.min.css");` on line 1 of `main.css`. Change base `.post-avatar` `box-shadow: 0 0 0 5px #ffffff;` to `box-shadow: 0 0 0 4px var(--cb-surface);`. Remove redundant duplicate rules inside `main.css` without changing computed styles. Keep all `.post-*`, `.void-thread-*`, and `.wfl-list-card .lunch-vote-*` invariants intact. |
| R-4 | Delete unreferenced legacy files `website/src/main/resources/static/css/blog.css` and `website/src/main/resources/static/css/simple.css`. |
| R-5 | Leave `survive.css`, `thebell.css`, and their templates untouched. Confirm zero visual regressions across desktop (`1280x800`) and mobile (`375x812`) routes. |
| R-6 | Update `feature-stylesheets.test.js` to enforce single-file ownership and template links for `back-office.css`, `messages.css`, and `tools.css`. Update `a11y-markup.test.js` to check `.canes-box-index-grid` in `tools.css`. Update `static/css/README.md` to document the three new files, remove `blog.css` and `simple.css`, and note shared `--cb-*` tokens. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `back-office.css`, `messages.css`, and `tools.css` exist and are linked by their matching templates. `main.css` no longer defines `.admin-dashboard-grid`, `.void-messages-page`, `.canes-box-index-grid`, `.vin-decoder-shell`, or `.zip-coordinate-main`. |
| AC-2 | R-2 | All six existing feature stylesheets consume `--cb-*` tokens with dark fallbacks. Computed dark colors match baseline across `/void/explore`, `/wfl`, `/back-office`, and `/shared`. |
| AC-3 | R-3 | `main.css` keeps the Bootstrap 5.3.8 WebJar import on line 1 and shrinks significantly from 5,814 lines. Base `.post-avatar` uses `var(--cb-surface)`. Zero visual or focus regressions appear in tests or Chrome. |
| AC-4 | R-4 | `blog.css` and `simple.css` no longer exist in `website/src/main/resources/static/css/`. No template, script, or Java file references them. |
| AC-5 | R-5 | `git diff origin/main..HEAD` shows zero edits to `survive.css` and `thebell.css`. `/survive` renders `rgb(7, 11, 16)` background with its light mobile toggler icon. |
| AC-6 | R-6 | `:website:jsTest`, `:website:test`, `:website:bootJar`, and `ops/local/features` unit tests exit `0`. All 10 available feature-map groups and Chrome checks pass with zero console errors, zero white leaks, zero contrast failures, and zero mobile overflow. |

## Verification
Run automated suites, the feature-map driver, and Chrome dark checks against a local isolated candidate using disposable MongoDB `test`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run updated `feature-stylesheets.test.js` and inspect template `<link>` tags and `main.css` line count. | PASS | `back-office.css` (524 lines), `messages.css` (696 lines), and `tools.css` (567 lines) exist and are linked in their templates. `command-center.css` stays before `main.css` in `back-office.html`. `feature-stylesheets.test.js` passed inside `:website:jsTest`. |
| AC-2 | Inspect the six split stylesheets for `--cb-*` tokens with dark fallbacks. Verify rendered surfaces in Chrome on `/void/explore`, `/wfl`, `/back-office`, and `/shared`. | PASS | Token counts: `void-discovery.css` (29), `whats-for-lunch.css` (32), `command-center.css` (45), `shared-folder.css` (64), `music.css` (31), `site-media-player.css` (31). Chrome and screenshots verified exact dark rendering across `/void/explore`, `/wfl`, `/back-office`, and `/shared`. |
| AC-3 | Verify `main.css` line 1 import, `.post-avatar` base shadow rule, and `a11y-markup.test.js`. Confirm line count reduction. | PASS | `main.css` keeps the Bootstrap 5.3.8 import on line 1 and dropped from 5,814 to 4,044 lines. Base `.post-avatar` uses `box-shadow: 0 0 0 4px var(--cb-surface);`. `a11y-markup.test.js` passed. |
| AC-4 | Verify `blog.css` and `simple.css` are deleted and grep confirms zero references in `src/`. | PASS | Both files are deleted. Recursive scan across `website/src` found `0` remaining references to `blog.css` or `simple.css`. |
| AC-5 | Verify `git diff` leaves `survive.css` and `thebell.css` untouched. Check `/survive` in Chrome at `1280x800` and `375x812`. | PASS | `git diff origin/main..HEAD` shows zero edits to `survive.css` and `thebell.css`. Chrome verified `/survive` at `1280x800` and `375x812` with `rgb(7, 11, 16)` background and light mobile toggler icon. |
| AC-6 | Run `:website:jsTest`, `:website:test`, `:website:bootJar`, `ops/local/features` unit tests, 10 feature-map groups, Chrome checks, and screenshot visual inspection. | PASS | Python `ops/local/features` (6/6), `:website:jsTest`, `:website:test`, and `:website:bootJar` exited `0`. All 10 available feature-map groups (13/13 cases) and `css-cleanup-ui` passed with zero unexpected errors and zero listeners left (`63229`, `63228`). Limit: `/music` live route requires `-MusicMediaToolsRoot`. |

## Architecture

### Current Architecture
- `main.css` mixes shared shell styles with Back Office, Messages/Notifications, and tool styles across 5,814 lines.
- Six split stylesheets hardcode dark hex values directly.
- Unused `blog.css` and `simple.css` remain on disk.

```mermaid
flowchart TD
    Templates["Thymeleaf Templates"] --> MainCSS["main.css (5,814 lines: shell + features)"]
    Templates --> SplitCSS["6 Split CSS (hardcoded dark hex)"]
    Legacy["blog.css, simple.css (unused)"]
```

### New Architecture
- `main.css` owns only tokens, Bootstrap overrides, shared nav/footer/shell, home directory, Void feed, threads, profiles, auth, and WFL list primitives.
- Nine dedicated feature stylesheets own feature-specific rules and consume `--cb-*` tokens with dark fallbacks.
- Unused `blog.css` and `simple.css` are removed.

```mermaid
flowchart TD
    Tokens["main.css (--cb-* tokens + shared shell)"] --> NewSplit["back-office.css, messages.css, tools.css"]
    Tokens --> ExistingSplit["6 Existing Feature CSS (--cb-* + dark fallbacks)"]
    Templates["Feature Templates"] --> NewSplit
    Templates --> ExistingSplit
```

#### Impact
- Smaller `main.css` with clean single-file ownership per feature.
- Zero duplication when Delivery 2 adds `:root[data-theme="light"]`.
- No backend or user-facing behavior change.

## Assumptions
- Spoke `C:\Users\Christopher\Developer\christopherbell.dev` starts clean on `origin/main` at `c2d331cbcc3b60ca497cc08290dea9157877e6e3`.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` is verified via `music.test.js` and token audit.

## Risks
- Moving CSS rules between files can shift cascade order on shared classes. Mitigate by preserving rule order, keeping `command-center.css` before `main.css` and new feature sheets after `main.css`, and checking every route in Chrome.
- Regex checks in `a11y-markup.test.js`, `feature-stylesheets.test.js`, `shared-folder.test.js`, and `music.test.js` enforce specific selectors. Mitigate by running `:website:jsTest`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 1 of 3 requested improvements: CSS architecture cleanup, light/dark/system theme toggle, and real-time feed and messages.
- Pre-edit spec review (`css-cleanup-spec-reviewer`): `ready` with zero blockers. Kept shared classes (`.profile-label`, `.thread-label`, `.thread-status-pill`, `.feed-empty-state`, `.site-hero*`) inside `main.css` and preserved all JS regex invariants.
- Combined independent review (`CSS Cleanup Combined Reviewer`): `ready` with zero blockers on `0ada832574daad0c213bbbdf5d5bb9b11fd58bee`. Minor non-blocking notes (muted contrast on hovered rows, `music.css` sidebar fill, remaining raw hexes in extracted files) deferred cleanly to Delivery 2.
- Published [PR #1671](https://github.com/azurras/christopherbell.dev/pull/1671) at verified head `0ada832574daad0c213bbbdf5d5bb9b11fd58bee`. Required CI passed and PR squash-merged as `56b6c1d3657d18644d5edab1cc9f23b6a021afce`. Production readback confirmed live revision `56b6c1d3657d18644d5edab1cc9f23b6a021afce`.
