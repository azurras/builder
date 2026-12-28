# Spec: Platform build speed, Quiet stragglers, static caching, and CSP tightening

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-0d0a8d57` (`8cffdcd1330e389db29c886df4a402fa6003179f98a33e0ca45b2b89441ebfd6`)
- **Revision:** `67c8ecd527291f03d6d48217ad360204624ba96f`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/platform-speed-polish-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The platform build, error page, Back Office styles, agent documentation, and Content Security Policy retain avoidable slowness and legacy leftovers.

- `:website:test` runs 201 Java test classes sequentially in one fork on a 20-core host.
- Developers have no `:website:fastTest` Gradle task to skip slow integration and Mongo contract tests during iteration.
- `theme-init.js`, `lib/theme.js`, and `error/404.html` still emit old `#0f1115` and `#fafafa` `theme-color` values instead of Quiet `#1c211f` and `#f8f7f1`.
- `templates/error/404.html` does not load `quiet.css` or apply the Quiet Japanese layout and serif typography.
- `static/css/back-office.css` still contains four legacy `rgba(23, 32, 42, ...)` border literals instead of Quiet CSS tokens.
- `AGENTS.md` still references the deleted `vehicle/README.md` file and `vehicle.vin` package.
- `SecurityConfig.java` still permits unused CSP sources: `gateway.raisingcanes.com`, `order.raisingcanes.com`, `www.youtube.com`, `media-src 'self' blob:`, and `worker-src 'self' blob:`.
- `application.yml` relies on the implicit default for `spring.web.resources.cache.use-last-modified` rather than declaring it explicitly.

## Goals
- Parallelize Gradle `Test` forks safely and add `:website:fastTest` (`R-1`, `R-2`).
- Align `theme-color`, `error/404.html`, `back-office.css`, and `AGENTS.md` with the Quiet palette and current packages (`R-3`, `R-4`, `R-5`, `R-6`).
- Confirm explicit static asset caching headers and preserve `no-store` on dynamic HTML and API routes (`R-7`).
- Tighten unused CSP directives in `SecurityConfig.java` without breaking Survive, Void embeds, or Canes Box Index (`R-8`).

## Non-Goals
- Do not modify `DomainCollectionManifest.java` or any migration `V001` through `V015`.
- Do not remove `net.java.dev.jna:jna-platform-jpms` because `gradle/verification-metadata.xml` is outside owned files.
- Do not edit templates or assets outside owned files, including `social-preview.html`, `topic.html`, `manifest.webmanifest`, `icon.svg`, or `css/README.md`.
- Do not add a global `ShallowEtagHeaderFilter` because buffering breaks server-sent event streams.
- Do not add Void image uploads or change surviving feature behavior in Lunch, Survive, Void, or Canes Box Index.
- Do not run Music runtime checks or modify `/music`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Configure `maxParallelForks = (Runtime.getRuntime().availableProcessors() / 2).coerceIn(1, 4)` on Gradle `Test` tasks in `website/build.gradle.kts`, and document process-only parallelism in `website/src/test/resources/junit-platform.properties`. |
| R-2 | Register `:website:fastTest` in `website/build.gradle.kts` to exclude `*IntegrationTest`, `*MongoContractTest`, `*MongoTest`, and `Mongo*ContractTest` classes while keeping `:website:test` and `:website:check` running all tests. |
| R-3 | Update `theme-color` values in `static/js/theme-init.js`, `static/js/lib/theme.js`, and `templates/error/404.html` from `#0f1115`/`#fafafa` to `#1c211f`/`#f8f7f1`, and update `website/src/test/js/theme.test.js`. |
| R-4 | Restyle `templates/error/404.html` with `quiet.css`, `quiet-page`, serif heading, hairline rule, dark and light theme support, and versioned Thymeleaf asset URLs while preserving `noindex,nofollow` and `Page not found`. |
| R-5 | Replace all four `rgba(23, 32, 42, ...)` literals in `static/css/back-office.css` with Quiet `--cb-border`, `--cb-border-strong`, and `color-mix` tokens, and guard against regressions in `website/src/test/js/nav-signal-dot-style.test.js`. |
| R-6 | Remove stale `vehicle/README.md` and `vehicle.vin` references from `AGENTS.md`, and verify zero empty legacy directories remain under `blog`, `federation`, `music`, `photo`, `sharedfolder`, `sitemonitor`, or `vehicle`. |
| R-7 | Set `spring.web.resources.cache.use-last-modified: true` explicitly in `website/src/main/resources/application.yml` while preserving `max-age: 1h`, `cache-public: true`, fixed versioned resource chain, immutable filter upgrades, and `no-store` headers on dynamic HTML and API routes. |
| R-8 | Tighten `SecurityConfig.CONTENT_SECURITY_POLICY` to `connect-src 'self'`, `frame-src 'self' https://www.youtube-nocookie.com https://open.spotify.com https://w.soundcloud.com`, `media-src 'none'`, and `worker-src 'none'`, and add `SecurityConfigTest.java` coverage. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `website/build.gradle.kts` sets `maxParallelForks = (Runtime.getRuntime().availableProcessors() / 2).coerceIn(1, 4)`, `junit-platform.properties` disables intra-JVM JUnit thread parallelism, and two consecutive `:website:test` runs pass with zero flakiness and recorded before/after timings. |
| AC-2 | R-2 | `:website:fastTest` completes with exit code 0, skips `*IntegrationTest` and Mongo contract test classes, and `:website:test` and `:website:check` execute the full test suite. |
| AC-3 | R-3 | `theme-init.js`, `lib/theme.js`, and `error/404.html` contain `#1c211f` and `#f8f7f1` with zero `#0f1115` or `#fafafa` literals, and `theme.test.js` passes. |
| AC-4 | R-4 | `GET /nonexistent-404-page` returns HTTP 404 with `quiet.css`, `quiet-page`, `noindex,nofollow`, `theme-color` `#1c211f`, and clean dark and light desktop and `390x844` mobile screenshots. |
| AC-5 | R-5 | `back-office.css` contains zero `rgba(23, 32, 42` literals, uses Quiet CSS tokens, and `nav-signal-dot-style.test.js` passes. |
| AC-6 | R-6 | `AGENTS.md` contains zero references to `vehicle/README.md` or `vehicle.vin`, and zero empty legacy package directories exist under `website/src` or `cbell-lib/src`. |
| AC-7 | R-7 | Static assets return `Cache-Control: max-age=3600, public` with `Last-Modified` unversioned and `max-age=31536000, public, immutable` when versioned, while `/void/explore` and `/api/survive/v1/game` retain `no-store`. |
| AC-8 | R-8 | Live HTTP responses and `SecurityConfigTest` confirm the tightened CSP header, and Playwright loads `/`, `/back-office`, `/survive`, and `/nonexistent-404-page` with zero CSP violations or console errors. |

## Verification
Run Gradle checks through `ops\local\Invoke-Gradle.ps1`, start the isolated MongoDB `test` candidate through `ops\local\Start-Candidate.ps1`, inspect headers and Playwright screenshots in dark and light modes, and confirm clean teardown.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Benchmark baseline `:website:test`, apply `maxParallelForks`, and run `:website:test` twice consecutively. Record both timings and exit codes. | PASS | Baseline single fork: `69.62s` (`201` suites, `1250` tests, `83` skipped, `0` failures). Parallel 4 forks run 1: `49.51s` (`202` suites, `1251` tests, `83` skipped, `0` failures). Run 2: `49.30s` (`202` suites, `1251` tests, `83` skipped, `0` failures). `junit-platform.properties` sets `parallel.enabled=false`. |
| AC-2 | Run `:website:fastTest` and verify excluded integration/contract tests are absent, then run `:website:check :website:bootBuildInfo :website:bootJar`. | PASS | `:website:fastTest` passed in `40.55s` (`175` suites, `1159` tests, `0` skipped, `27` integration/Mongo contract suites excluded). Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exited `0` in `129s`. |
| AC-3 | Run `.\ops\local\Invoke-Gradle.ps1 :website:jsTest` and grep owned files for `#0f1115` and `#fafafa`. | PASS | `:website:jsTest` passed including `theme.test.js`. Grep on `theme-init.js`, `lib/theme.js`, and `error/404.html` returned zero `#0f1115` or `#fafafa` matches. |
| AC-4 | Request `GET /nonexistent-404-page` on the isolated candidate, verify status 404 and markup, and inspect dark/light desktop and `390x844` mobile Playwright screenshots. | PASS | Live `GET /nonexistent-404-page` returned `404` with `quiet.css`, `quiet-page`, `noindex,nofollow`, and `theme-color` `#1c211f` (dark) / `#f8f7f1` (light). Inspected 4 Playwright 404 screenshots with zero overflow. |
| AC-5 | Run `nav-signal-dot-style.test.js` via `:website:jsTest` and grep `back-office.css` for `rgba(23, 32, 42`. | PASS | `nav-signal-dot-style.test.js` passed. Grep returned zero `rgba(23, 32, 42` literals. Live light Back Office metric border resolved to `rgb(217, 217, 206)` (`--cb-border`). |
| AC-6 | Run read-only grep on `AGENTS.md` and directory scan for empty legacy package directories under `website/src` and `cbell-lib/src`. | PASS | Grep returned zero `vehicle/README.md` or `vehicle.vin` references in `AGENTS.md`. Directory scan found `0` empty directories under `website/src` and `cbell-lib/src`. |
| AC-7 | Query unversioned and versioned static assets (`paper.png`, `ridges.png`, `bell.svg`, `quiet.css`), `/void/explore`, and `/api/survive/v1/game` on the live candidate and inspect `Cache-Control` and `Last-Modified`. | PASS | Unversioned assets returned `200` with `public, max-age=3600` and `Last-Modified`. Versioned assets returned `200` with `public, max-age=31536000, immutable` and `Last-Modified`. `/void/explore` returned `no-store, max-age=0`; `/api/survive/v1/game` returned `204` with `no-store`. |
| AC-8 | Run `SecurityConfigTest` and `ViewControllerTest`, verify the live `Content-Security-Policy` header, and load `/`, `/back-office`, `/survive`, and `/nonexistent-404-page` in Playwright with zero CSP errors. | PASS | `SecurityConfigTest`, `ViewControllerTest`, and live HTTP responses emitted tightened CSP (`connect-src 'self'`, `media-src 'none'`, `worker-src 'none'`, no `youtube.com` or `raisingcanes.com`). Playwright loaded `/`, `/void`, `/canes-box-tracker`, `/survive`, `/back-office`, and `/nonexistent-404-page` (13 PNGs) with zero CSP/console/page/network errors. |

## Architecture

### Current Architecture
- Gradle runs `:website:test` in a single JVM fork with no `:website:fastTest` task.
- `theme-init.js`, `lib/theme.js`, `error/404.html`, and `back-office.css` carry pre-Quiet colors and borders.
- `SecurityConfig.java` emits CSP directives allowing unused Raising Cane's browser origins, `www.youtube.com`, `media-src blob:`, and `worker-src blob:`.
- `application.yml` configures 1-hour public caching and a fixed asset fingerprint chain; `VersionedStaticAssetCacheFilter` upgrades versioned paths to immutable 1-year caching.

```mermaid
flowchart TD
    Gradle["Single-fork :website:test"] --> AllTests["All 201 Java test classes"]
    Browser["Browser"] --> Security["SecurityConfig (broad CSP)"]
    Browser --> Static["application.yml (implicit use-last-modified)"]
    Browser --> Error404["Legacy error/404.html (#0f1115)"]
```

### New Architecture
- Gradle forks up to four isolated test JVMs and exposes `:website:fastTest` while keeping `:website:test` and `:website:check` complete.
- `theme-init.js`, `lib/theme.js`, `error/404.html`, and `back-office.css` use Quiet tokens (`#1c211f`, `#f8f7f1`, `--cb-border`, `--cb-border-strong`).
- `SecurityConfig.java` removes unused CSP sources while keeping `youtube-nocookie.com`, `open.spotify.com`, `w.soundcloud.com`, `img-src blob: https:`, and `cloudflareinsights.com`.
- `application.yml` declares `use-last-modified: true` explicitly alongside the existing immutable versioned asset filter.

```mermaid
flowchart TD
    Gradle["Multi-fork Gradle Test (1..4 JVMs)"] --> Fast["fastTest (unit and slice tests)"]
    Gradle --> Full["test and check (100% suite)"]
    Browser["Browser"] --> Security["SecurityConfig (tightened CSP)"]
    Browser --> Static["application.yml (explicit use-last-modified + immutable filter)"]
    Browser --> Error404["Quiet error/404.html (#1c211f / #f8f7f1)"]
```

#### Impact
- Faster local test feedback with zero loss of CI or `:website:check` coverage.
- Consistent Quiet theme chrome across error pages, browser `theme-color`, and Back Office borders.
- Smaller browser attack surface via tightened CSP without breaking Void embeds, Survive audio/WebGL, or Canes Box Index.
- Explicit static asset caching config preserving `no-store` on dynamic HTML and API responses.

## Assumptions
- The worktree is isolated on `work/platform-speed-polish` from base `4e3d6e94d8d692b4be9578de5a80a13fa1f9bc7f`.
- Playwright reuses `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` without creating a per-worktree venv.
- `Canes` browser JS only displays copyable `curl` strings for `raisingcanes.com`; live fetches happen server-side.
- `Survive` uses procedural Web Audio API (`AudioContext`) and `URL.createObjectURL` for glTF textures (`img-src blob:`), not `<audio>`/`<video>` or Web Workers.
- `PublicDeliveryConfigurationTest` forbids setting `spring.web.resources.cache.cachecontrol.immutable: true` globally and expects `BASE_CACHE_CONTROL` to remain `max-age=3600, public`.

## Risks
- Parallel test JVMs can contend on fixed ports or shared temp paths; mitigate by running `:website:test` twice and checking isolation.
- Tightening `media-src` or `worker-src` to `'none'` can break hidden media or worker usage; mitigate with repo-wide grep and real Playwright browser checks on `/survive`, `/`, `/back-office`, and `/nonexistent-404-page`.
- Removing `https://www.youtube.com` from `frame-src` can break legacy iframes; mitigate by verifying `feed-render.js` normalizes all YouTube embeds to `https://www.youtube-nocookie.com/embed/...`.
- Editing `application.yml` can break `PublicDeliveryConfigurationTest`; mitigate by running `:website:check` and inspecting live HTTP headers.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Baseline and parallel `:website:test` timings are recorded, with two consecutive passing `:website:test` runs.
- [x] Dark and light desktop and `390x844` mobile Playwright screenshots are inspected and clean.
- [x] Candidate teardown confirms zero leftover listeners on candidate and MongoDB ports.
- [x] Durable verification report is validated against this spec and saved under `.git/builder-evidence/`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `preflight_spoke_pr.py` passes and PR is opened without merging or removing the worktree.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev` (Wave 1 PR: build speed, Quiet stragglers, static caching, and CSP tightening).
- Pre-edit audit confirmed zero empty legacy directories exist under `blog`, `federation`, `music`, `photo`, `sharedfolder`, `sitemonitor`, or `vehicle`.
- Pre-edit audit confirmed `website/src/test/js/theme.test.js` owns the theme unit tests (no `theme-toggle.test.js` exists in the repository).
- `net.java.dev.jna:jna-platform-jpms` is retained because `gradle/verification-metadata.xml` is outside owned files.
- `isSafePublicHtmlPath` denylist entries for `/ap` and `/nodeinfo` are retained to prevent accidental exposure of removed namespaces.
- Baseline single-fork `:website:test` (base `4e3d6e94d8d692b4be9578de5a80a13fa1f9bc7f`): 201 suites, 1250 tests, 83 skipped, 0 failures, 48.43s suite sum, 69.62s cold Gradle wall time.
- Step 2 review (`0d0a8d57-b635-4409-b2b6-4773493e60e6`) returned `ready` with 0 blockers and 3 warnings. Implementation addresses all three: explicit `fastTest` classpath, page-scoped `error/404.html` styles, real CSP header tests, and `/void` plus `/canes-box-tracker` Playwright checks.
- Step 5 combined review (`0b8b152b-6a43-4b99-b85b-2cbe604f02bb`) returned `ready` with 0 blockers and 2 non-blocking warnings. Warnings note substring CSP checks in `SecurityConfigTest` and empty/lobby states during Void and Survive Playwright loads.
- `preflight_spoke_pr.py` passed. Opened PR #1702 (`https://github.com/azurras/christopherbell.dev/pull/1702`) against `main` without merging or removing the worktree.
- Merged `origin/main` (`47e6f956`: PR #1700 Deep Void and PR #1703 Quiet bell icons) cleanly into `67c8ecd527291f03d6d48217ad360204624ba96f` with zero conflicts and re-verified.
- PR #1702 (`https://github.com/azurras/christopherbell.dev/pull/1702`) merged verified head `67c8ecd527291f03d6d48217ad360204624ba96f` as `ecd97aa0d84a9b5d0238f7b1f851a5f13da58698`. Production readback confirmed revision `ecd97aa`.
