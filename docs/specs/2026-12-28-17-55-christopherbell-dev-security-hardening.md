# Spec: Security hardening

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `170178f6-9791-4509-8e4c-f046e9384f69` (`76b6d9b213a369660b161cc4a2ae1a15747bd45e915ca1e16c10b6925846bc54`)
- **Revision:** `2214967d01f07e432938056d44b345ae81fe5871`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\security-hardening\security-hardening-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
`christopherbell.dev` has five source-verified security hardening gaps at commit `2776f50a9e6fd61126c2b3d78554c45174a1ff70`.

- Account login applies IP rate limiting but lacks per-account failed-login throttling.
- Public Void feed SSE stream `GET /api/posts/2026-07-29/stream` enforces only a global cap of 200 connections.
- Unauthenticated endpoints for Survive joins, SSE streams, WFL lookups, and general `/api/**` reads fall into the `10000/min` default bucket.
- `SecurityConfig` omits explicit CSRF cookie `SameSite=Lax`, COOP, CORP, `X-Permitted-Cross-Domain-Policies`, `style-src-elem 'self'`, and method scopes on public routes.
- `error/404.html` contains the last inline `<style>` block in templates, blocking `style-src-elem 'self'`.
- `ProductionSettingsApplicationContextInitializer` accepts the local default JWT secret, insecure cookie or HSTS overrides, non-HTTPS base URLs, and wildcard trusted proxy CIDRs.

## Goals
- Add bounded per-account failed-login throttling with constant-time anti-enumeration (`R-1`).
- Cap concurrent public Void feed SSE connections per client IP without leaking slots (`R-2`).
- Apply tighter endpoint-specific rate limits before `api-mutations` and `default` (`R-3`).
- Harden security headers, CSRF cookie `SameSite`, CSP `style-src-elem 'self'`, `error.css`, and method-scoped public routes (`R-4`).
- Reject unsafe JWT, cookie, HSTS, public base URL, and trusted-proxy settings at `prod` startup (`R-5`).
- Preserve existing API contracts, static asset limits, embeds, and probe behavior with zero database changes (`R-6`).

## Non-Goals
- Database schema changes, migrations `V001..V015`, `DomainCollectionManifest.java`, `BrowserSessionRepository`, or new MongoDB collections.
- Changes to the primary spoke checkout `C:\Users\Christopher\Developer\christopherbell.dev` or the `retire-void-explore` branch.
- Void or Survive image uploads or local `/music` runtime verification (`-MusicMediaToolsRoot` is unavailable on this host).
- Merging the pull request or removing the `security-hardening` worktree.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add thread-safe, bounded `LoginAttemptGuard` (10,000 accounts max, 5 failures in 15 minutes, 15-minute lockout, injectable `Clock`) wired into `AccountAuthenticationService.loginAccount`. Key by sanitized lowercase email. Run dummy PBKDF2 verification when locked, log `category=throttled` without raw email or password, and throw `InvalidTokenException("Login failed.")`. Record failures on unknown, wrong-password, and inactive outcomes. Clear state on successful active login. Keep the 5-arg constructor compatible. |
| R-2 | Add per-client-IP concurrent emitter cap (`DEFAULT_MAX_EMITTERS_PER_CLIENT = 5`, keeping `DEFAULT_MAX_EMITTERS = 200`) to `PostStreamService` with sealed `SubscribeResult` (`Subscribed`, `ClientLimitReached`, `GlobalLimitReached`), idempotent `AtomicBoolean` slot removal, and preserved zero-arg `subscribe()`. Wire `ClientIpResolver` into `PostStreamController.stream(HttpServletRequest)` returning `200`, `429` with `Retry-After: 30`, or `503` with `Cache-Control: no-store` and `X-Accel-Buffering: no`. |
| R-3 | Add ordered `RateLimitProperties` rules before `api-mutations` and `default`: `survive-join` (`20/1m`, `POST`, `/api/survive/v1/game`), `sse-streams` (`30/1m`, `GET`, `/api/posts/*/stream`, `/api/messages/*/stream`, `/api/notifications/*/stream`), `wfl-public-lookups` (`60/1m`, `GET`, nearby, nearby/zip, today, top-liked, profile), and `public-api-reads` (`300/1m`, `GET`, `/api/**`). Keep `auth-mutations`, `canes-zip-lookup`, `survive-movement`, `api-mutations`, `static-assets`, and `default` unchanged. |
| R-4 | Configure `CookieCsrfTokenRepository` with `.sameSite("Lax")`. Emit `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, and `X-Permitted-Cross-Domain-Policies: none`. Extract the inline `<style>` from `templates/error/404.html` into `static/css/error.css` linked via `th:href="@{/css/error.css}"`. Add `style-src-elem 'self'` and `style-src-attr 'unsafe-inline'` to CSP while keeping existing `frame-src` embeds. Method-scope the five auth API routes to `POST:`, public HTML page routes to `GET:`, and `/` to `GET:/` plus `HEAD:/`. |
| R-5 | Extend `ProductionSettingsApplicationContextInitializer` in `prod` to reject `APP_JWT_SECRET` equal to `local-development-jwt-secret-change-me-at-least-32-bytes` or containing `local-development`, reject explicitly configured non-`true` `app.browser-security.authentication-cookie-secure` or `app.browser-security.hsts-enabled`, reject explicitly configured non-`https://` `app.browser-security.public-base-url` (or `APP_PUBLIC_BASE_URL`), and reject wildcard trusted proxies `0.0.0.0/0` or `::/0`. |
| R-6 | Change only assigned owned files. Keep existing tests, `HEAD` probes, static asset limits, iframe embeds, and MongoDB schema unchanged. Verify build, tests, live isolated runtime security probes, and Playwright checks with clean teardown. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Five failed logins for the same normalized email lock that email for 15 minutes. During lockout, even the correct password runs dummy verification, logs `category=throttled` without email or password, and throws `InvalidTokenException("Login failed.")`. Successful login clears prior failures. State stays bounded at 10,000 entries and resets after window or lockout expiry. |
| AC-2 | R-2 | `PostStreamService` caps one client IP at 5 concurrent emitters and globally at 200. `PostStreamController` returns `200` within cap, `429` with `Retry-After: 30` on the 6th concurrent connection from one IP, and `503` at global capacity. Closing one slot frees capacity immediately and duplicate completion/timeout callbacks never underflow counters. |
| AC-3 | R-3 | `RateLimitProperties` defines unique rule names in precedence order for `survive-join` (`20/1m`), `sse-streams` (`30/1m`), `wfl-public-lookups` (`60/1m`), and `public-api-reads` (`300/1m`) while preserving `auth-mutations`, `canes-zip-lookup`, `survive-movement`, `api-mutations`, `static-assets`, and `default`. `RateLimitFilter` routes matching requests to the expected bucket and returns `429` with `RATE_LIMITED` when exhausted. |
| AC-4 | R-4 | Responses on `/`, `/robots.txt`, `/nonexistent-404`, and `/api/posts/2026-07-29/feed` include `style-src-elem 'self'`, `style-src-attr 'unsafe-inline'`, `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Resource-Policy: same-origin`, and `X-Permitted-Cross-Domain-Policies: none`. `XSRF-TOKEN` includes `SameSite=Lax`. Zero `<style>` tags remain under `templates/` or `static/js/`. `DELETE /api/accounts/2024-12-15/login` and `POST /canes-box-tracker` are denied while `GET /` and `HEAD /` remain public. |
| AC-5 | R-5 | In `prod`, `ProductionSettingsApplicationContextInitializer` rejects local-default JWT secrets, non-`true` `authentication-cookie-secure`, non-`true` `hsts-enabled`, non-HTTPS `public-base-url`, and `0.0.0.0/0` or `::/0` trusted proxy CIDRs without leaking raw values, while valid `prod` and `local` contexts pass. |
| AC-6 | R-6 | Incremental `:website:check :website:bootBuildInfo :website:bootJar` passes. Live security probes pass on the isolated MongoDB `test` candidate (disposable login lockout, 6th SSE `429`, headers, cookies, method rejections). Playwright checks pass on `/nonexistent-404`, `/`, `/void`, `/canes-box-tracker`, `/wfl`, and `/survive` in dark and light desktop and `390x844` mobile with zero CSP violations and zero console errors. `Stop-Candidate.ps1` leaves zero stray listeners. |

## Verification
Run targeted JUnit and JS checks during iteration, full incremental Gradle verification, and live isolated runtime plus Playwright checks on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `LoginAttemptGuardTest` and `AccountServiceTest`, then probe 5 failed logins and a 6th valid-password attempt against a disposable account on the isolated candidate. | PASS | `LoginAttemptGuardTest` and `AccountServiceTest` (including suspended-account lockout) passed. Five failed logins (`45.5–65.7 ms`) and the 6th valid-password attempt (`59.7 ms`) returned identical `401` `INVALID_TOKEN` envelopes. Logs recorded `category=throttled` without email or password. |
| AC-2 | Run `PostStreamServiceTest` and `PostStreamControllerTest`, then open 6 concurrent SSE connections to `GET /api/posts/2026-07-29/stream` on the isolated candidate and verify `429`, `Retry-After: 30`, and slot recovery after closing one stream. | PASS | `PostStreamServiceTest` and `PostStreamControllerTest` passed. Five live streams opened (`200`, `X-RateLimit-Limit: 30`). Stream 6 returned `429` with `Retry-After: 30` and `X-Accel-Buffering: no`. Slot reopened (`200`) after dead-socket pruning. |
| AC-3 | Run `RateLimitPropertiesTest` and `RateLimitFilterTest` verifying rule uniqueness, precedence, preserved capacities, and `429` bucket isolation for each new rule. | PASS | `RateLimitPropertiesTest` and `RateLimitFilterTest` passed. Live `X-RateLimit-Limit` headers matched: `300` on `/api/posts/2026-07-26/feed`, `60` on `/api/whatsforlunch/restaurant/2026-05-17/today`, `30` on `/api/posts/2026-07-29/stream`, `20` on `/api/canes-box-tracker/2026-06-04/nearby/zip/78701`, and `10000` on `/css/error.css`. |
| AC-4 | Run `SecurityConfigTest` (both packages) and `feature-stylesheets.test.js`, scan templates/JS for `<style>`, verify headers and `XSRF-TOKEN` `SameSite=Lax` live, and verify `DELETE /api/accounts/2024-12-15/login`, `POST /canes-box-tracker`, and `HEAD /`. | PASS | Both `SecurityConfigTest` classes and `feature-stylesheets.test.js` (6/6) passed. `<style>` scan under `templates/` and `static/js/` returned `0`. Live responses emitted `style-src-elem 'self'`, `style-src-attr 'unsafe-inline'`, COOP `same-origin`, CORP `same-origin`, `X-Permitted-Cross-Domain-Policies: none`, and `XSRF-TOKEN=...;Path=/;SameSite=Lax`. `HEAD /` returned `200`; `DELETE`/`GET` auth login and `POST` `/canes-box-tracker`/`/` returned `403`. |
| AC-5 | Run `ProductionSettingsApplicationContextInitializerTest` covering each rejected and accepted `prod` and `local` configuration case without leaking raw values. | PASS | `ProductionSettingsApplicationContextInitializerTest` passed inside `:website:check`. It verified rejection of local-dev JWT secrets, non-`true` cookie/HSTS flags, non-HTTPS base URLs, and `/0` wildcard proxies without leaking values. |
| AC-6 | Run `:website:check :website:bootBuildInfo :website:bootJar`, run Playwright dark/light desktop and `390x844` mobile checks across `/nonexistent-404`, `/`, `/void`, `/canes-box-tracker`, `/wfl`, and `/survive`, inspect screenshots via `read_file`, run `Stop-Candidate.ps1`, and confirm `0` leftover listeners. | PASS | Incremental `:website:check :website:bootBuildInfo :website:bootJar` exited `0` (ArchUnit, Checkstyle, `jsTest`, JUnit). Isolated `db=test` suite passed `46/46`, including all 24 Playwright checks across all 6 routes in dark/light desktop and `390x844` mobile with zero CSP violations, console errors, or overflow. `Stop-Candidate.ps1` confirmed `0` listeners on ports `63278` and `63277`. |

## Architecture

### Current Architecture
- `AccountAuthenticationService` checks password hashes directly without per-account failure tracking.
- `PostStreamService` stores emitters in an unkeyed list with only a global cap of 200.
- `RateLimitProperties` sends WFL lookups, Survive joins, SSE streams, and public `/api/**` reads into `default`.
- `SecurityConfig` sets `style-src 'self' 'unsafe-inline'`, omits COOP/CORP/XPCDP and CSRF `SameSite`, and leaves public routes without HTTP method scopes.
- `templates/error/404.html` embeds an inline `<style>` tag.
- `ProductionSettingsApplicationContextInitializer` checks only Mongo URI, JWT length/placeholder words, and mail settings.

```mermaid
flowchart TD
    Client["Client Request"] --> RateLimit["RateLimitFilter (broad default)"]
    RateLimit --> Security["SecurityFilterChain (un-scoped public routes)"]
    Security --> Login["AccountAuthenticationService (no account throttle)"]
    Security --> Stream["PostStreamController -> PostStreamService (global cap 200)"]
    Security --> Error404["error/404.html (inline style tag)"]
    Boot["prod startup"] --> ProdInit["ProductionSettingsInitializer (Mongo/JWT/Mail)"]
```

### New Architecture
- `LoginAttemptGuard` enforces bounded per-account lockout with an injectable `Clock` inside `AccountAuthenticationService`.
- `PostStreamService` tracks `EmitterSlot` entries per resolved client IP with `AtomicBoolean` single-removal cleanup and sealed `SubscribeResult`.
- `RateLimitProperties` matches `survive-join`, `sse-streams`, `wfl-public-lookups`, and `public-api-reads` before `api-mutations` and `default`.
- `SecurityConfig` sets `SameSite=Lax`, COOP, CORP, `X-Permitted-Cross-Domain-Policies`, `style-src-elem 'self'`, `style-src-attr 'unsafe-inline'`, and method-scoped public routes.
- `templates/error/404.html` links `static/css/error.css`.
- `ProductionSettingsApplicationContextInitializer` validates default JWT strings, cookie security, HSTS, HTTPS public base URL, and wildcard trusted proxies.

```mermaid
flowchart TD
    Client["Client Request"] --> RateLimit["RateLimitFilter (scoped API & SSE rules)"]
    RateLimit --> Security["SecurityFilterChain (method-scoped, COOP/CORP/CSP/SameSite)"]
    Security --> Login["AccountAuthenticationService -> LoginAttemptGuard (5/15m)"]
    Security --> Stream["PostStreamController (ClientIpResolver) -> PostStreamService (5/IP, 200 global)"]
    Security --> Error404["error/404.html -> /css/error.css"]
    Boot["prod startup"] --> ProdInit["ProductionSettingsInitializer (strict security gates)"]
```

#### Impact
- Automated brute-force attempts against one account lock out quickly without leaking account existence.
- One client IP cannot exhaust all 200 public Void feed SSE slots.
- Expensive unauthenticated endpoints receive bounded rate limits without reducing static asset, Survive movement, or existing API allowances.
- Responses gain stronger browser isolation and CSP `<style>` enforcement without removing inline `style` attributes needed by scripts or libraries.
- Unsafe production security overrides fail fast before the Spring context refreshes.

## Assumptions
- Local isolated MongoDB uses database `test` via `ops\local\Start-Candidate.ps1 -WithTestAdministrator`.
- Shared Playwright venv exists at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv`.
- No existing client sends non-`GET` requests to HTML page routes or non-`POST` requests to the five auth API routes.
- `Test-ProductionSite.ps1` sends `GET` probes to `/actuator/health/readiness`, `/`, `/void`, and `/actuator/info`.

## Risks
- `style-src-elem 'self'` can trigger CSP violations if Bootstrap, Cloudflare Insights, or any template injects a `<style>` element; mitigate via Playwright across all core pages and stop if triggered.
- COOP or CORP `same-origin` can interfere with cross-origin iframes (YouTube, Spotify, SoundCloud); mitigate by checking live pages and existing CSP tests and stop if broken.
- In-memory `LoginAttemptGuard` and `PostStreamService` state is process-local, matching the single-instance deployment model and existing `RateLimitBucketStore` design.
- Testing login lockout against the test admin account can block later tests; mitigate by creating and testing a disposable account on the isolated `test` database.
- `GET /api/**` rate limiting can shadow a more specific rule if misordered; mitigate by placing `public-api-reads` after `canes-zip-lookup`, `sse-streams`, and `wfl-public-lookups`.

## Definition of Done
- [x] Step 2 independent spec review returns `ready` with zero blockers.
- [x] All five security hardenings and unit tests are implemented strictly inside owned files.
- [x] All acceptance criteria pass verification on the committed candidate SHA.
- [x] Live Playwright checks confirm dark/light desktop and `390x844` mobile rendering with zero CSP violations and zero console errors.
- [x] `Stop-Candidate.ps1` leaves zero stray listeners on candidate ports.
- [x] Verification report is saved and validated under `.git/builder-evidence/`.
- [x] Step 5 independent combined review returns `ready` with zero blockers.
- [x] `preflight_spoke_pr.py --fetch` passes, branch `work/security-hardening` is pushed, and the pull request is open against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: authorized security hardening request on `2026-12-28` for project `christopherbell-dev`.
- Base revision: `2776f50a9e6fd61126c2b3d78554c45174a1ff70` (`origin/main`).
- Worktree slot: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\security-hardening` on branch `work/security-hardening`, port `18000`.
- Step 2 review (`170178f6-9791-4509-8e4c-f046e9384f69`): `ready`, 0 blockers, 7 non-blocking warnings addressed during implementation. READMEs stay outside assigned owned files.
- ArchUnit note (`ModularMonolithArchitectureTest`): `post` cannot import `configuration.ClientIpResolver`. `SecurityConfig` populates request attribute `dev.christopherbell.clientIp` via `ClientIpResolver` before `RateLimitFilter`; `PostStreamController` reads that attribute with `request.getRemoteAddr()` fallback.
- Verified on committed candidate `2214967d01f07e432938056d44b345ae81fe5871`: full incremental `:website:check :website:bootBuildInfo :website:bootJar` exited `0`, live probes plus full 24-check Playwright matrix passed `46/46`, and `Stop-Candidate.ps1` left `0` listeners.
- Route note on `AC-4`: the real public feed route is `/api/posts/2026-07-26/feed` (`V20260729` exposes `/stream` only); both emit all required security headers.
- Step 5 round 1 (`99dcbda5-be57-4634-964d-2cb819395f1e`) flagged missing dark/light/mobile coverage on 5 Playwright routes plus `isWildcardCidr` prefix overflow (`prefix.matches("0+")`). Fixed and re-verified on `2214967d01f07e432938056d44b345ae81fe5871`.
- Step 5 round 2 (`99dcbda5-be57-4634-964d-2cb819395f1e`): `ready`, 0 blockers, 3 non-blocking warnings.
- PR opened: `https://github.com/azurras/christopherbell.dev/pull/1707` (#1707, `headRefOid`: `2214967d01f07e432938056d44b345ae81fe5871`, not merged; worktree retained for merge queue).
- Outcome: PR #1707 (`https://github.com/azurras/christopherbell.dev/pull/1707`) passed CI and merged verified head `2214967d01f07e432938056d44b345ae81fe5871` as `684ba5f1cb622cc7362c09aae8cacfc7b5147bbc`. Production readback confirmed revision `684ba5f` on both `christopherbell.dev` and `www.christopherbell.dev`.
