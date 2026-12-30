# Spec: Drop Bootstrap 5.3.8 CSS and JS in favor of Quiet CSS

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `26ffea2c-a8e4-4167-b7f6-9a4682ae3906` (`a9c416e02ebef33a70b29e9ba6d6be95cd480dd9d928e3a585f59f754783a67e`)
- **Revision:** `d8968e455479fe83db784cee80739f8ffc3619c3`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\drop-bootstrap-css-js\local-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Every non-Survive page downloads a render-blocking `@import` stylesheet waterfall for Bootstrap 5.3.8 CSS and parses unused Bootstrap bundle JavaScript on ten templates.

- `website/src/main/resources/static/css/main.css` opens with `@import url("/webjars/bootstrap/5.3.8/css/bootstrap.min.css");`, forcing a sequential CSS fetch before first paint.
- Ten HTML templates defer `/webjars/bootstrap/5.3.8/js/bootstrap.bundle.min.js` solely for navbar dropdowns, mobile collapse, and three Back Office pill tabs.
- `website/build.gradle.kts` packages `org.webjars:bootstrap:5.3.8` and security matchers expose `/webjars/bootstrap/5.3.8/**` publicly.
- `main.css`, `quiet.css`, and `tools.css` maintain `--bs-*` variable overrides that duplicate `--cb-*` Quiet design tokens.

## Goals
- Eliminate the render-blocking `@import` request and remove Bootstrap 5.3.8 CSS, JS, and WebJar packaging for `R-1` and `R-2`.
- Preserve Quiet visual layout, responsive behavior, and theme parity across all pages using compact local CSS for `R-3`.
- Replace Bootstrap JavaScript usage with minimal native handlers for navigation and Back Office tabs for `R-4`.
- Remove public WebJar security matchers, unused verification metadata entries, and stale documentation references for `R-5`.
- Prevent regression through updated unit tests, stylesheet budget checks, and real-browser Playwright checks for `R-6`.

## Non-Goals
- Do not redesign the Quiet color palette, typography, or layout across any page.
- Do not modify `/survive` dark visual isolation or its 3D asset routing.
- Do not change backend APIs, database schemas, or MapStruct `1.7.0` dependencies.
- Do not remove `/vendor/**` or `swagger-ui` WebJar dependencies.
- Do not introduce a CSS preprocessor, bundler, or external CDN stylesheet.
- Do not run local `/music` verification because `-MusicMediaToolsRoot` is unavailable on this host.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `@import url("/webjars/bootstrap/5.3.8/css/bootstrap.min.css");` from `main.css` and remove all Bootstrap CSS `@import` chains from owned stylesheets. |
| R-2 | Remove `implementation("org.webjars:bootstrap:5.3.8")` from `website/build.gradle.kts`, remove unused `org.webjars:bootstrap` entries from `gradle/verification-metadata.xml`, and remove all `/webjars/bootstrap/5.3.8/js/bootstrap.bundle.min.js` script tags from templates. |
| R-3 | Add compact local CSS primitives inside `main.css` within `45000` bytes LF. Remove obsolete `--bs-*` overrides from `main.css`, `quiet.css`, and `tools.css`. |
| R-4 | Replace `window.bootstrap` branches and `data-bs-*` attributes in `nav.js`, `back-office.html`, and `back-office.js` with native click, Escape, outside-click, and `aria-expanded` or `aria-selected` handlers. |
| R-5 | Remove `/webjars/bootstrap/5.3.8/**` from `SecurityConfig.java` and `StaticAssetRequestMatcher.java`, and update owned README references in `static/css/README.md` and `configuration/security/README.md`. |
| R-6 | Update Java and JavaScript tests to enforce zero Bootstrap WebJar references and pass full local Gradle checks plus Playwright dark, light, desktop, and mobile checks. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `website/src/main/resources/static/css/main.css` contains zero `@import` statements, and serving `/css/main.css` returns HTTP `200` with zero `@import` rules. |
| AC-2 | R-2 | `website/build.gradle.kts` omits `org.webjars:bootstrap`, `gradle/verification-metadata.xml` omits unused `org.webjars:bootstrap` entries, and all ten templates omit `bootstrap.bundle.min.js`. |
| AC-3 | R-3 | `main.css` stays at or below `45000` bytes LF, zero `--bs-*` declarations remain in `main.css`, `quiet.css`, or `tools.css`, and `feature-stylesheets.test.js` passes. |
| AC-4 | R-4 | `nav.js` contains zero `window.bootstrap` or `data-bs-*` references, toggles mobile collapse, Tools dropdown, and avatar dropdown with Escape and outside-click close, and updates `aria-expanded`. |
| AC-5 | R-4 | `back-office.html` and `back-office.js` contain zero `data-bs-*` or `shown.bs.tab` references, switch `#tab-reports`, `#tab-users`, and `#tab-operations` with `aria-selected`, and load Runtime Telemetry on Operations tab activation. |
| AC-6 | R-5 | `SecurityConfig.java` and `StaticAssetRequestMatcher.java` reject `/webjars/bootstrap/5.3.8/**` as public static assets, and both affected README files reflect Bootstrap removal. |
| AC-7 | R-6 | `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` exits `0`, and `git grep` finds zero `/webjars/bootstrap`, `data-bs-`, or `window.bootstrap` matches in `website/src/`. |
| AC-8 | R-6 | Playwright verifies `/`, `/void`, `/login`, `/signup`, `/canes-box-tracker`, `/wfl`, `/survive`, `/back-office`, `/profile`, `/messages`, and `/notifications`. Both themes pass at `1280x800` and `390x844` with zero overflow, zero errors, and zero `/webjars/bootstrap` requests. Screenshots pass visual inspection. |
| AC-9 | R-6 | Playwright exercises nav mobile toggle, Tools dropdown, avatar menu, Back Office tabs, Runtime Telemetry, Canes Export popover, ZIP modal, forms, and alerts. Teardown leaves `0` listening ports. |

## Verification
Run native Gradle and Node test checks alongside isolated MongoDB runtime verification and real-browser Playwright checks on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `main.css` and live `/css/main.css` response for `@import` rules. | PASS | `GET /css/main.css` returned HTTP `200` with zero `@import` rules and zero `--bs-*` variables. |
| AC-2 | Inspect `website/build.gradle.kts`, `gradle/verification-metadata.xml`, and all ten templates plus run `public-content.test.js` and `a11y-markup.test.js`. | PASS | Gradle build passed without `org.webjars:bootstrap` in `build.gradle.kts` or `verification-metadata.xml`. Zero templates load `bootstrap.bundle.min.js`. |
| AC-3 | Run `node --test` on `feature-stylesheets.test.js` and grep for `--bs-` in `main.css`, `quiet.css`, and `tools.css`. | PASS | `main.css` measured `44748` bytes LF (`<= 45000`). Zero `--bs-*` declarations remain. `feature-stylesheets.test.js` passed. |
| AC-4 | Inspect `nav.js`, run nav Node tests, and test mobile collapse, Tools dropdown, avatar menu, Escape, and outside-click close in Playwright. | PASS | `nav.js` contains zero `window.bootstrap` or `data-bs-*`. Playwright verified collapse, dropdowns, mutual exclusion, Escape, outside click, and `aria-expanded`. |
| AC-5 | Inspect `back-office.html` and `back-office.js`, and switch Reports, Users, and Operations tabs in Playwright verifying `aria-selected` and Runtime Telemetry load. | PASS | Zero `data-bs-*` or `shown.bs.tab` remain. Playwright verified tab switching, `aria-selected`, and live Runtime Telemetry load in dark and light themes. |
| AC-6 | Run `SecurityConfigTest` and `StaticAssetRequestMatcherTest`, and inspect `SecurityConfig.java`, `StaticAssetRequestMatcher.java`, and both README files. | PASS | Both tests passed. Live `GET /webjars/bootstrap/5.3.8/css/bootstrap.min.css` and `js/bootstrap.bundle.min.js` returned HTTP `403`. Owned READMEs updated. |
| AC-7 | Run `ops/local/Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` through `record_run.py` and run `git grep` negative checks. | PASS | `Invoke-Gradle.ps1` exited `0` (`checkstyleMain`, `checkstyleTest`, Java, JS, Pester, `bootBuildInfo`, `bootJar`). `git grep` returned `0` matches in `main`, `build.gradle.kts`, and `gradle/`. |
| AC-8 | Start isolated MongoDB `test` candidate with `-WithTestAdministrator`, run Playwright matrix across all 11 routes, both themes, and both viewports, and inspect screenshots via `read_file`. | PASS | `44/44` matrix checks passed with zero overflow, zero console errors, zero page errors, and zero `/webjars/bootstrap` requests. `37` screenshots captured and inspected. |
| AC-9 | Run interactive Playwright flows and verify `Stop-Candidate.ps1` teardown leaves `0` leftover listeners. | PASS | Nav toggle, Tools dropdown, avatar menu, Back Office tabs, Runtime Telemetry, Canes popover and ZIP modal, and login alert passed. Teardown reported `0` listeners. |

## Architecture

### Current Architecture
- `main.css` triggers a render-blocking `@import` fetch of `/webjars/bootstrap/5.3.8/css/bootstrap.min.css`.
- Ten templates load `/webjars/bootstrap/5.3.8/js/bootstrap.bundle.min.js` with `defer`.
- `nav.js` branches on `window.bootstrap.Dropdown` and `window.bootstrap.Collapse` with fallback DOM handlers.
- `back-office.html` declares `data-bs-toggle="pill"` tabs and `back-office.js` listens for `shown.bs.tab`.
- `SecurityConfig.java` and `StaticAssetRequestMatcher.java` permit public `GET` and `HEAD` requests to `/webjars/bootstrap/5.3.8/**`.

```mermaid
flowchart TD
    Template["HTML Templates (10 include BS JS)"] --> MainCss["main.css (@import BS CSS)"]
    MainCss --> WebJar["Bootstrap 5.3.8 WebJar"]
    Template --> WebJar
    NavJs["nav.js (window.bootstrap branches)"] --> WebJar
    BackOffice["back-office.html / .js (data-bs-toggle / shown.bs.tab)"] --> WebJar
    Security["SecurityConfig + StaticAssetRequestMatcher"] --> WebJar
```

### New Architecture
- `main.css` contains a compact base reset and only the utility and component classes used across templates and scripts, with zero `@import` rules.
- `main.css`, `quiet.css`, and `tools.css` style components directly with `--cb-*` tokens and zero `--bs-*` overrides.
- `nav.js` runs single-path native DOM handlers for mobile collapse, Tools dropdown, and avatar dropdown with Escape, outside-click, and `aria-expanded` state.
- `back-office.js` handles native tab switching for `#tab-reports`, `#tab-users`, and `#tab-operations`, updates `aria-selected`, and loads Runtime Telemetry on Operations activation.
- `website/build.gradle.kts`, `gradle/verification-metadata.xml`, `SecurityConfig.java`, and `StaticAssetRequestMatcher.java` omit Bootstrap 5.3.8 completely.

```mermaid
flowchart TD
    Template["HTML Templates (0 BS JS tags)"] --> MainCss["main.css (Quiet reset + primitives, <= 45 KB LF)"]
    NavJs["nav.js (native collapse + dropdowns)"] --> MainCss
    BackOffice["back-office.html / .js (native pill tabs + telemetry)"] --> MainCss
    Security["SecurityConfig + StaticAssetRequestMatcher (no /webjars/bootstrap)"] --> Static["/css, /js, /images, /vendor"]
```

#### Impact
- Removes one render-blocking CSS request and both Bootstrap CSS and JS payloads from every non-Survive page load.
- Eliminates dual CSS token maintenance between `--bs-*` and `--cb-*` variables.
- Preserves `/survive` dark isolation, Canes Box Tracker popovers and modals, and Back Office Runtime Telemetry behavior.
- Any external caller requesting `/webjars/bootstrap/5.3.8/**` no longer bypasses authentication and receives `404` or auth challenge.

## Assumptions
- The worktree starts at post-Wave-1 `origin/main` commit `89ea375f62aa6faae6a67d7a075cd00d7d83ea37`.
- No template or script uses Bootstrap modals, tooltips, popovers, offcanvas, carousels, or accordions.
- Only `website/build.gradle.kts` references `org.webjars:bootstrap`, and no transitive dependency requires `org.webjars:bootstrap` in `gradle/verification-metadata.xml`.
- Local Playwright runs against isolated MongoDB `test` with `-WithTestAdministrator` on slot port `18016`.
- `/music` stays excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks
- Risk: Adding Bootstrap replacement rules pushes `main.css` over the `45000` byte LF budget enforced by `feature-stylesheets.test.js`. Mitigation: Remove `--bs-*` overrides first and keep only used utility and component rules.
- Risk: Missing base reset or responsive grid rules causes horizontal overflow on `390x844` mobile or broken form alignment. Mitigation: Audit every Bootstrap class used in templates and scripts, add matching rules, and verify all 11 routes at `390x844` and `1280x800` in Playwright.
- Risk: Removing `window.bootstrap` drops keyboard Escape dismissal, outside-click dismissal, or mutual exclusion between nav menus. Mitigation: Wire Escape, outside-click, and sibling menu closing in `nav.js` and test them in Playwright.
- Risk: Removing `data-bs-toggle="pill"` breaks Back Office tab switching or skips Operations Runtime Telemetry loading. Mitigation: Add explicit native tab handler in `back-office.js`, manage `aria-selected`, and verify Runtime Telemetry renders on click in Playwright.
- Risk: Removing `org.webjars:bootstrap` entries from `gradle/verification-metadata.xml` breaks Gradle verification if another artifact needs them. Mitigation: Run full Gradle build with `--no-daemon check :website:bootBuildInfo :website:bootJar` to confirm dependency verification passes.
- Risk: Legacy `void/login.html` or `void/sign_up.html` placeholder pages lose styling for `jumbotron` or `display-3`. Mitigation: Include minimal rules for `.jumbotron` and `.display-3` in `main.css` or confirm visual rendering.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] `main.css` stays at or below `45000` bytes LF with zero `@import` rules.
- [x] Zero `/webjars/bootstrap`, `data-bs-*`, `window.bootstrap`, or `--bs-*` references remain in active source files.
- [x] Playwright checks pass on all 11 routes in dark and light themes at desktop and mobile viewports with screenshots visually inspected.
- [x] Candidate teardown leaves `0` leftover listeners on slot ports.
- [x] Validated verification report saved under `.git/builder-evidence/`.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev`.
- Worktree fast-forwarded to `origin/main` `89ea375f62aa6faae6a67d7a075cd00d7d83ea37` (`#1723`).
- Baseline audit confirmed zero Bootstrap modals, tooltips, popovers, offcanvas, carousels, or accordions.
- Baseline `main.css` size is `38008` bytes LF (`6992` bytes headroom under `45000` bytes LF limit before removing `--bs-*` blocks).
- Note: `gradle/verification-metadata.xml` contains both `org.webjars:bootstrap:5.3.3` and `5.3.8`; both will be checked and removed only if unreferenced by Gradle resolution.
- Offline STE rules applied because upstream skill fetch was skipped to avoid external network calls during Step 1.
- Outcome: PR #1724 merged verified head `d8968e455479fe83db784cee80739f8ffc3619c3` as `57c1bbb66af059f689ca0be1a0f7a62d04801546` (`57c1bbb`). Production readback confirmed live revision `57c1bbb`.
- Reviews: spec `26ffea2c-a8e4-4167-b7f6-9a4682ae3906` (`ready`, 0 blockers); combined `1d63a71d-feff-4b2d-b908-af2a84c8a902` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-29-20-46-christopherbell-dev-drop-bootstrap-5-3-8-css-and-js-in-favor-of-quiet-css.md`.
