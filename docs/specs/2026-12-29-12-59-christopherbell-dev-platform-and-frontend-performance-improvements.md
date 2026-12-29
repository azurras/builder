# Spec: Platform and Frontend Performance Improvements

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-1e1d5a33-0666-42fa-8fbc-1a895de468c1` (`327705b83571340a740e14c9510dd066d842a4345b97d7bf1c09e317a18c86fd`)
- **Revision:** `012ab21b0c03bbc2bbc2f67725e40620dc37fd47`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`.scratch/perf-platform-frontend/platform-and-frontend-performance-improvements-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Five platform and frontend bottlenecks remain on `christopherbell.dev` at baseline commit `13e35c69cb9ecf74195745d2fe00d4b6cef5e49e`.

- Spring Boot runs without Java 25 virtual threads (`spring.threads.virtual.enabled` is unset).
- Origin HTTP responses above 1 KB are uncompressed (`server.compression.enabled` is unset).
- Shared pages discover ES module imports sequentially through `/js/app.js` instead of preloading them from the HTML head.
- Ten Thymeleaf templates load `bootstrap.bundle.min.js` without `defer`, which blocks HTML parsing.
- `/robots.txt`, `/sitemap.xml`, and `/sitemap-{page}.xml` send no `ETag` header and cannot return `304 Not Modified`.
- Three obsolete music vendor files (`jsmediatags-3.9.7.min.js`, its license, and `static/vendor/README.md`) add 53 KB of dead assets.

## Goals
- Enable Java 25 virtual threads and origin gzip compression in `application.yml` (`R-1`, `R-2`).
- Add versioned ES module preload hints in `social-preview.html` (`R-3`).
- Add `defer` to all ten `bootstrap.bundle.min.js` script tags (`R-4`).
- Add deterministic weak `ETag` and `If-None-Match` `304 Not Modified` handling to public metadata endpoints (`R-5`).
- Delete the three unused `jsmediatags` files while keeping `/vendor/**` route matchers valid (`R-6`).

## Non-Goals
- Do not modify `prod-tools`, `DomainCollectionManifest.java`, migrations `V001..V015`, `SecurityConfig.java`, `canes-box-tracker.*`, `Restaurant*`, or `survive`.
- Do not remove `/vendor/**` security or resource-chain matchers.
- Do not enable compression for `text/event-stream` or modify SSE endpoint behavior.
- Do not modify `static/js/vendor/` Three.js assets used by Survive.
- Do not add Void or Survive image uploads or touch `/music`.
- Do not modify unowned files outside the assigned list (such as `configuration/README.md`).

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Set `spring.threads.virtual.enabled: true` in `website/src/main/resources/application.yml`. |
| R-2 | Set `server.compression.enabled: true`, `min-response-size: 1KB`, and `mime-types` to `application/json,text/html,text/xml,text/plain,text/css,text/javascript,application/javascript,image/svg+xml,application/xml,application/vnd.spring-boot.actuator.v3+json` (excluding `text/event-stream`) in `website/src/main/resources/application.yml`. |
| R-3 | Add versioned `<link rel="modulepreload">` tags with `href` and `th:href="@{...}"` (and no `crossorigin` attribute) in `social-preview.html` for `/js/app.js`, `/js/components/nav.js`, `/js/components/footer.js`, `/js/lib/theme.js`, `/js/lib/api.js`, and `/js/lib/util.js`. |
| R-4 | Add `defer` to the Bootstrap bundle `<script>` tag in `back-office.html`, `forgot-password.html`, `login.html`, `messages.html`, `notifications.html`, `post.html`, `profile.html`, `reset-password.html`, `signup.html`, and `user.html`. |
| R-5 | Return a deterministic weak SHA-256 `ETag` (`W/"<hex>"`) on `/robots.txt`, `/sitemap.xml`, and `/sitemap-{page}.xml`, preserve `Cache-Control: no-cache`, and return `304 Not Modified` with matching `ETag`, `Cache-Control: no-cache`, and empty body when `If-None-Match` matches. |
| R-6 | Delete `jsmediatags-3.9.7.min.js`, `jsmediatags-3.9.7.LICENSE.md`, and `README.md` under `website/src/main/resources/static/vendor/` and keep `/vendor/**` route matchers valid. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `application.yml` enables `spring.threads.virtual.enabled: true`, and SSE streams connect and remain responsive on the running `test` candidate. |
| AC-2 | R-2 | `application.yml` sets `server.compression.enabled: true`, `min-response-size: 1KB`, and the exact ten MIME types from `R-2`; a loopback `Accept-Encoding: gzip` request to `/` returns `Content-Encoding: gzip`, and `/api/posts/2026-07-29/stream` omits `Content-Encoding: gzip` and delivers `:connected`. |
| AC-3 | R-3 | All six ES module paths exist on disk, `social-preview.html` emits versioned `modulepreload` hints with `href` and `th:href` and no `crossorigin`, and `/` serves all six fingerprinted hints. |
| AC-4 | R-4 | All ten templates load `/webjars/bootstrap/5.3.8/js/bootstrap.bundle.min.js` with `defer`; Playwright confirms `window.bootstrap.Dropdown` exists and clicks both `#toolsDropdown` and the signed-in `/profile` avatar dropdown without console or CSP errors. |
| AC-5 | R-5 | `/robots.txt`, `/sitemap.xml`, and `/sitemap-{page}.xml` emit `Cache-Control: no-cache` and deterministic weak `ETag`; matching `If-None-Match` returns `304` with matching `ETag`, `Cache-Control: no-cache`, and empty body; mismatched headers return `200`; absent shards return `404`. |
| AC-6 | R-6 | The three obsolete `static/vendor/` files are absent from disk, `/vendor/**` matchers pass tests, and full `:website:check :website:bootBuildInfo :website:bootJar` passes. |

## Verification
Run targeted unit tests, Checkstyle, full Gradle build, isolated `db=test` HTTP checks, and Playwright browser checks on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Assert `spring.threads.virtual.enabled: true` in `PublicDeliveryConfigurationTest`, then verify `/api/posts/2026-07-29/stream` connects and sends `:connected` on the running `test` candidate. | PASS | `PublicDeliveryConfigurationTest` passed. Candidate `out.log` logged virtual thread `[omcat-handler-1]` and SSE returned `200`, `text/event-stream`, `:connected` (Case 2). |
| AC-2 | Assert `server.compression` settings and all ten MIME types in `PublicDeliveryConfigurationTest`. Curl `/` with `Accept-Encoding: gzip` for `Content-Encoding: gzip`. Curl `/api/posts/2026-07-29/stream` with `Accept-Encoding: gzip` to confirm no gzip header and immediate `:connected`. | PASS | All ten MIME types passed YAML test. `GET /` returned `Content-Encoding: gzip` (`1090` wire bytes vs `4637` decompressed). SSE stream returned no `Content-Encoding` and `:connected`. |
| AC-3 | Assert all six `modulepreload` links exist, use `href` and `th:href`, and omit `crossorigin` in `feature-stylesheets.test.js`, then inspect `/` HTML on the running candidate. | PASS | `feature-stylesheets.test.js` passed. Live `GET /` served all six links with version `/63b5cc11afe35e8b410c/` and no `crossorigin`. |
| AC-4 | Assert `defer` on all ten Bootstrap script tags in `a11y-markup.test.js`, then verify `/`, `/void`, `/login`, `/profile`, `/canes-box-tracker`, `/wfl`, and `/survive` in Playwright, confirming `window.bootstrap.Dropdown`, `#toolsDropdown`, and `/profile` avatar dropdown clicks. | PASS | `a11y-markup.test.js` passed for all ten templates. Playwright passed all seven routes (`0` console/page/HTTP/CSP errors) and opened `#toolsDropdown` and `/profile` `.avatar-btn`. |
| AC-5 | Run new `PublicMetadataControllerTest` for `ETag`, weak and strong `If-None-Match`, `*`, comma lists, mismatch, change, `304` headers/empty body, and `404`. Confirm live `ETag` and `304` with `curl` on `/robots.txt` and `/sitemap.xml`. Shards need >50,000 URLs and use unit tests. | PASS | `PublicMetadataControllerTest` passed. Live `/robots.txt` and `/sitemap.xml` emitted `Cache-Control: no-cache`, weak SHA-256 `ETag`, `304` empty body on match, and `200` on mismatch. |
| AC-6 | Assert the three vendor files are absent in `PublicDeliveryConfigurationTest`, verify `/vendor/**` matchers stay green, and run `Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar`. | PASS | All three dead vendor files removed and matcher checks passed. Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exited `0`. |

## Architecture

### Current Architecture
- `application.yml` leaves Tomcat thread scheduling on platform threads and leaves response compression disabled.
- `social-preview.html` loads `theme-init.js` without ES module preload hints.
- Ten templates load `bootstrap.bundle.min.js` synchronously after module script tags.
- `PublicMetadataController` serves `ClassPathResource` and rendered XML with `Cache-Control: no-cache` and no `ETag`.
- `static/vendor/` contains three unused `jsmediatags` files.

```mermaid
flowchart TD
    Browser["Browser"] -->|"GET / (uncompressed)"| App["Spring Boot (platform threads)"]
    App --> Head["social-preview.html (no modulepreload)"]
    App --> Script["bootstrap.bundle.min.js (blocking)"]
    Browser -->|"GET /robots.txt, /sitemap.xml"| Meta["PublicMetadataController (no ETag)"]
    Static["static/vendor/ (53 KB dead jsmediatags)"] --> App
```

### New Architecture
- `application.yml` enables virtual threads and gzip compression for responses of 1 KB or more across ten explicit MIME types.
- `social-preview.html` emits six versioned `<link rel="modulepreload">` hints without `crossorigin`, matching `PublicDeliveryConfigurationTest` regex conventions.
- Ten templates load `bootstrap.bundle.min.js` with `defer`, preserving execution before `DOMContentLoaded`.
- `PublicMetadataController` computes deterministic weak SHA-256 `ETag` headers and evaluates `If-None-Match` with RFC 9110 weak comparison, returning `304 Not Modified` with matching `ETag`, `Cache-Control: no-cache`, and empty body on match.
- `static/vendor/` dead files are deleted while `/vendor/**` security and cache matchers stay intact.

```mermaid
flowchart TD
    Browser["Browser"] -->|"GET / (Accept-Encoding: gzip)"| App["Spring Boot (virtual threads + gzip)"]
    App --> Head["social-preview.html (6 versioned modulepreload)"]
    App --> Script["bootstrap.bundle.min.js (defer)"]
    Browser -->|"GET /robots.txt, /sitemap.xml + If-None-Match"| Meta["PublicMetadataController (weak SHA-256 ETag -> 304)"]
```

#### Impact
- Lower origin bandwidth and faster first-load ES module discovery for all pages using `social-preview.html`.
- Non-blocking HTML parsing on all ten Bootstrap-enabled templates.
- Lower crawler bandwidth on `/robots.txt`, `/sitemap.xml`, and `/sitemap-{page}.xml`.
- Smaller repository and packaged JAR after deleting 53 KB of dead vendor code.
- No database schema, API payload, or security route changes.

## Assumptions
- Spring Boot `4.2.1` (pinned in `build.gradle.kts`) on Java 25 supports `spring.threads.virtual.enabled: true` cleanly with MongoDB and `SseEmitter`.
- Classic scripts with `defer` execute before `DOMContentLoaded`, when `app.js` mounts `app-nav` and initializes `window.bootstrap`.
- All six target ES module paths exist under `website/src/main/resources/static/js/` and are imported by `app.js` or `nav.js`.
- `PublicMetadataController` zero-arg methods remain callable for existing unit tests in `PublicDeliveryConfigurationTest`.
- `/music` verification is excluded locally because `-MusicMediaToolsRoot` is not available on this host.

## Risks
- Risk: `spring.threads.virtual.enabled: true` causes blocking or pin issues with MongoDB or SSE emitters. Mitigation: exercise SSE connectivity and full feature verification on the isolated `test` candidate.
- Risk: gzip compression buffers `text/event-stream` responses. Mitigation: exclude `text/event-stream` from `server.compression.mime-types` and verify live SSE streaming returns no gzip header and delivers `:connected`.
- Risk: `defer` on Bootstrap changes initialization timing on interactive controls. Mitigation: verify `window.bootstrap.Dropdown` and click both `#toolsDropdown` and `/profile` avatar dropdown in Playwright.
- Risk: gzip conversion alters `ETag` matching on `/sitemap.xml`. Mitigation: emit weak `W/"<sha256>"` ETags and compare weakly per RFC 9110.
- Risk: deleting `static/vendor/` breaks route matchers. Mitigation: retain `/vendor/**` matchers and assert both file removal and matcher behavior in `PublicDeliveryConfigurationTest`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Targeted Java tests, Checkstyle, JavaScript tests, and full `:website:check :website:bootBuildInfo :website:bootJar` pass.
- [x] Isolated `db=test` candidate verifies gzip, `ETag`/`304`, `modulepreload`, `defer`, SSE, and Playwright flows with clean teardown.
- [x] Verification report is rendered, validated, and saved under `.git/builder-evidence/`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR preflight passes and PR is open against `main` without merging or removing the worktree.

## Open Questions
- None.

## Implementation Notes
- Initial authority: assignment `mgr-perf-platform-frontend` on `2026-12-29` for project `christopherbell-dev`, base commit `13e35c69cb9ecf74195745d2fe00d4b6cef5e49e`.
- Prior draft fingerprint `5df30e86b5d78143be3ddfafb987939de8ead5e44bb7cae3fdeccf31a015fc0f` was amended after Step 2 review. Updates enumerate all ten MIME types and add the SSE non-gzip check. They also tighten `304` assertions, fix Spring Boot to `4.2.1`, and align the plan path.
- Verified `/js/app.js`, `/js/components/nav.js`, `/js/components/footer.js`, `/js/lib/theme.js`, `/js/lib/api.js`, and `/js/lib/util.js` exist and are imported by `app.js` or `nav.js`.
- Verified every template referencing `socialPreview` also loads `/js/app.js`; `templates/void/topic.html` and `templates/error/404.html` inline their head tags instead of using `social-preview.html`.
- `<link rel="modulepreload">` tags omit `crossorigin` so same-origin `<script type="module">` tags reuse the preloaded cache entry instead of double-fetching.
- Verified only `nav.js` reads `window.bootstrap`, inside `connectedCallback()` after `DOMContentLoaded`.
- `PublicDeliveryConfigurationTest` path-string assertions for `/vendor/jsmediatags-3.9.7.min.js` stay valid after file deletion because they test route matchers and cache filters rather than disk files.
- `website/src/main/java/dev/christopherbell/configuration/README.md` is outside the assigned owned paths and is left unchanged as a minor docs follow-up.
- Verified `Start-Candidate.ps1` on this branch accepts `-WithTestAdministrator` (no `-EnableSharedFolder` switch exists on this base commit).
- Step 5 combined review (`independent-reviewer-f2bfe3b4-d150-43f3-9819-62a9684d680d`) returned `ready` with `0` blockers and `3` non-blocking warnings (defensive `byte[]` clone in `CachedMetadata`, extra `If-None-Match` edge-case unit tests, and log excerpt traceability).
- Outcome: PR #1717 (`https://github.com/azurras/christopherbell.dev/pull/1717`) passed CI and merged verified head `012ab21b0c03bbc2bbc2f67725e40620dc37fd47` as `ce7c2293972d14d12b7e23a22520ffaeed4ae225`. Production readback confirmed revision `ce7c229`.
