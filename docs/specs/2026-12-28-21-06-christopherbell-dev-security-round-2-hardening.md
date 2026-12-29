# Spec: Security Round 2 Hardening

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `c3f7affc-e897-4906-bbb7-d259a64432fd` (`28dceb9a4f80e40b2b31de1a3b5ca4a0e096ac0697a8fd7a9d3f7b8cccc0ecb7`)
- **Revision:** `a019e8094daa32a001fb322163e3978d2545abf3`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:/Users/Christopher/Developer/christopherbell.dev-worktrees/.scratch/security-round-2/implementation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Four security and maintainability gaps exist on `christopherbell.dev` at commit `684ba5f1cb622cc7362c09aae8cacfc7b5147bbc`.

- Members cannot revoke all active browser sessions from `/profile`.
- Unvalidated `@RequestBody` endpoints in six controllers omit `@Valid` and Bean Validation constraints.
- Login throttling rejections log only to stdout, so administrators cannot see spikes in Back Office Activity.
- `ops/production/windows/config/app.env.example` contains dead removed-feature keys and commented root paths.

## Goals
- Let signed-in users revoke all browser sessions from `/profile` (`R-1`).
- Enforce backward-compatible `@Valid` Bean Validation on unvalidated `@RequestBody` endpoints (`R-2`).
- Record sanitized non-PII login throttling events in Back Office Activity (`R-3`).
- Remove genuinely dead removed-feature keys from `app.env.example` without breaking active scripts or tests (`R-4`).

## Non-Goals
- Do not modify `DomainCollectionManifest.java`, migrations `V001` through `V015`, or `ControllerExceptionHandler.java`.
- Do not touch primary spoke checkout `C:\Users\Christopher\Developer\christopherbell.dev` or sibling wave files.
- Do not remove `APP_SHARED_FOLDER_ENABLED=false` because `Production.Install.Tests.ps1` asserts it.
- Do not add `@NotNull` to `RestaurantVoteRequest`, `RestaurantVoteSetRequest`, or `RestaurantUpdateRequest.id`.
- Do not alter `LoginAttemptGuard` lockout thresholds or anti-enumeration responses.
- Do not expose raw emails, passwords, hashes, or account identifiers in throttling audit records.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add CSRF-protected `POST /api/accounts/2026-07-29/sessions/revoke-all` for `USER` authority returning `200` with `Cache-Control: no-store`, revoking all browser sessions, clearing auth cookies, and wiring a Quiet **Sessions** card on `/profile`. |
| R-2 | Audit every unvalidated `@RequestBody` endpoint and DTO across `AccountController`, `AccountTrustController`, `MessageController`, `NotificationController`, `CanesBoxTrackerController`, and `RestaurantController`; add `@Valid` and backward-compatible Bean Validation constraints while preserving existing controller contracts. |
| R-3 | Publish immutable `LoginThrottledEvent` (timestamp and generic category only) in `dev.christopherbell.account.api` when `AccountAuthenticationService` rejects with `category=throttled`, and persist a sanitized `AdminActivity` entry through an `@EventListener` in `dev.christopherbell.admin.activity`. |
| R-4 | Remove dead `APP_DISK_FEATURES_BACKEND_ENABLED`, `APP_DISK_FEATURES_FRONTEND_ENABLED`, `APP_MUSIC_ENABLED`, and commented removed-feature root lines from `ops/production/windows/config/app.env.example`, keeping `APP_SHARED_FOLDER_ENABLED=false` and every active key. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Authenticated `POST /api/accounts/2026-07-29/sessions/revoke-all` with CSRF returns `200`, `Cache-Control: no-store`, clears `CBELL_AUTH` and `CBELL_AUTH_STATE`, and calls `browserSessions.revokeAll(currentAccountId)`. Anonymous requests return `401`. Missing CSRF returns `403`. |
| AC-2 | R-1 | `/profile` **Account** tab shows a Quiet **Sessions** section with **Sign out all devices**, confirmation prompt, status/error handling, and redirect to `/login` on success. Desktop (`1440x900`) and mobile (`390x844`) dark/light layouts render cleanly without overflow or console errors. |
| AC-3 | R-2 | Valid requests continue to succeed across all six controllers and existing controller tests stay green. Invalid or oversized DTO payloads are rejected with `400` by Bean Validation before service execution. |
| AC-4 | R-3 | When `AccountAuthenticationService` rejects a locked-out login, it publishes `LoginThrottledEvent` with `occurredOn` and `"throttled"` only. `LoginThrottledActivityListener` persists an `AdminActivity` record containing no email, password, or hash. ArchUnit modulith rules pass with zero new violations. |
| AC-5 | R-4 | `ops/production/windows/config/app.env.example` retains `APP_JWT_SECRET`, `APP_MAIL_ENABLED`, `RESEND_API_KEY`, `APP_MAIL_FROM`, `SPRING_MONGODB_URI`, `CLIENT_IP_TRUSTED_PROXIES`, and `APP_SHARED_FOLDER_ENABLED=false`, and drops the three unused toggles and six commented root paths. |

## Verification
Run targeted JUnit, JS, ArchUnit, Checkstyle, full incremental Gradle build, and isolated MongoDB `test` runtime with Playwright browser checks.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `AccountControllerTest` for `revoke-all` (`200`, `no-store`, cookie clear, `401`, missing CSRF) and live isolated runtime cookie revocation check (`401` after revoke). | PASS | `AccountControllerTest` passed; live candidate returned `403` without CSRF, `200` pre-revoke, `401` post-revoke, and cleared cookies. |
| AC-2 | Run `node --check`, `:website:jsTest`, and Playwright checks on `/profile` **Account** tab at `1440x900` dark/light and `390x844` mobile, including revoke confirmation and redirect. Inspect screenshots with `read_file`. | PASS | `node --check` and `profile-sessions.test.js` passed; Chrome Playwright confirmed 0 overflow, 0 console/network errors, confirm dialog, and `/login` redirect. All 4 screenshots inspected via `read_file`. |
| AC-3 | Run targeted controller tests with invalid/oversized payloads asserting `400`, plus full `:website:check` confirming all existing controller tests pass. Probe live runtime invalid `@RequestBody` returning `400`. | PASS | All 1302 JUnit tests passed (82 skipped), including new negative tests across all 6 controllers; 6 live invalid `@RequestBody` probes returned `400`. |
| AC-4 | Run unit tests for `AccountAuthenticationService` event publication, `LoginThrottledActivityListener`, and `ModularMonolithArchitectureTest`. Trigger 6 failed logins on runtime and confirm Back Office Activity omits email and password. | PASS | Unit tests and `ModularMonolithArchitectureTest` passed; 6 failed logins produced 1 `LOGIN_THROTTLED` activity record with `category=throttled` and zero email/password in DB or logs. |
| AC-5 | Inspect `ops/production/windows/config/app.env.example` diff and run Pester check or grep verification against `Production.Install.Tests.ps1` assertions. | PASS | All 4 Pester suites passed (`191`, `208`, `208`, `77` tests); `app.env.example` retains 7 active lines including `APP_SHARED_FOLDER_ENABLED=false` and drops dead keys. |

## Architecture

### Current Architecture
- `AccountController` exposes `POST /logout` for single-cookie revocation only; no self-service revoke-all endpoint exists.
- `/profile` **Account** tab renders read-only account details without session controls.
- Six controllers accept unvalidated `@RequestBody` DTOs without `@Valid`, relying solely on ad hoc service checks.
- `AccountAuthenticationService` logs `category=throttled` without publishing a domain event to `admin.activity`.
- `app.env.example` lists removed disk/music toggles and commented root paths alongside active settings.

```mermaid
flowchart TD
    Profile["/profile Account tab"] --> NoAction["No revoke-all control"]
    Controllers["Six REST controllers"] --> RawBody["Unvalidated @RequestBody"]
    Auth["AccountAuthenticationService"] --> LogOnly["Info log only"]
    EnvEx["app.env.example"] --> DeadKeys["Removed disk/music keys"]
```

### New Architecture
- `AccountController.revokeAllSessions` calls `browserSessions.revokeAll(permissionService.getSelfId())`, clears auth cookies, and sets `Cache-Control: no-store`.
- `API.accounts.revokeAllSessions` in `api.js` feeds a Quiet **Sessions** card in `profile.html`, `profile.js`, and `profile.css`.
- Backward-compatible Bean Validation annotations guard DTOs across the six controllers; `RestaurantVoteRequest`, `RestaurantVoteSetRequest`, and `RestaurantUpdateRequest.id` keep existing contracts.
- `LoginThrottledEvent` lives in published package `dev.christopherbell.account.api` so `admin.activity` listens without violating `LegacyModuleDependencyRules`.
- `app.env.example` drops dead toggles and commented root paths while keeping `APP_SHARED_FOLDER_ENABLED=false` for test compatibility.

```mermaid
flowchart TD
    Profile["/profile Sessions card"] --> Api["POST /api/accounts/2026-07-29/sessions/revoke-all"]
    Api --> Revoke["browserSessions.revokeAll + cleared cookies"]
    Controllers["Six REST controllers (@Valid)"] --> Validated["DTO Bean Validation -> 400 on invalid"]
    Auth["AccountAuthenticationService"] --> Event["LoginThrottledEvent (account.api)"]
    Event --> Listener["LoginThrottledActivityListener (admin.activity)"]
    Listener --> Repo["AdminActivityRepository (non-PII record)"]
    EnvEx["app.env.example"] --> ActiveOnly["Active keys + tested flag"]
```

#### Impact
- Users gain one-click revocation of all active browser sessions with cookie clearing and redirect to `/login`.
- Malformed and oversized JSON payloads fail fast with `400` at the MVC boundary.
- Administrators see login-throttling spikes in Back Office Activity without raw credentials or emails.
- Operators copy a cleaner `app.env.example` while existing Windows Pester tests remain green.

## Assumptions
- `SecurityConfig` already requires authentication and CSRF protection for `/api/accounts/2026-07-29/sessions/revoke-all`.
- `dev.christopherbell.account.api` is the published module API package permitted by `LegacyModuleDependencyRules`.
- `Start-Candidate.ps1 -WithTestAdministrator` runs an isolated loopback MongoDB `test` database on this host.
- Shared Playwright virtual environment exists at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv`.

## Risks
- Strict DTO annotations can reject valid payloads or change asserted error codes (`INVALID_REQUEST` vs `REQUEST_ERROR`). Mitigation: skip `@NotNull` on `RestaurantVoteRequest`, `RestaurantVoteSetRequest`, and `RestaurantUpdateRequest.id`, and run all controller tests.
- Placing `LoginThrottledEvent` in `account.auth` would fail ArchUnit `frozenCrossAreaAccessRule`. Mitigation: place it in published `dev.christopherbell.account.api` and run `ModularMonolithArchitectureTest`.
- A listener persistence error can disrupt login anti-enumeration responses. Mitigation: catch `RuntimeException` inside `LoginThrottledActivityListener` and log a non-PII warning.
- Removing `APP_SHARED_FOLDER_ENABLED=false` would break `Production.Install.Tests.ps1`. Mitigation: keep that line until ops test cleanup is separately scoped.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent spec review returns `ready` with zero blockers.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Full incremental `:website:check :website:bootBuildInfo :website:bootJar` passes with ArchUnit and Checkstyle.
- [x] Isolated runtime verification and Playwright dark/light desktop and mobile checks pass with screenshots inspected.
- [x] Candidate teardown leaves zero stray listeners.
- [x] Verification report saved and validated in `.git/builder-evidence/`.
- [x] `preflight_spoke_pr.py --fetch` passes and PR is opened against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-28` for `christopherbell-dev` Security Round 2 (`mgr-security-round-2`).
- Base commit: `684ba5f1cb622cc7362c09aae8cacfc7b5147bbc` (`origin/main`).
- Worktree branch: `work/security-round-2` at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\security-round-2`.
- `LoginThrottledEvent` placed in `dev.christopherbell.account.api` to comply with `LegacyModuleDependencyRules` and keep `architecture-baseline` unchanged.
- `RestaurantUpdateRequest.id` omits `@NotBlank` because `RestaurantStub.getRestaurantUpdateRequestStub()` and `restaurant-update-request.json` omit `id`.
- `RestaurantVoteRequest` and `RestaurantVoteSetRequest` omit `@NotNull` because `RestaurantControllerMemberSecurityTest` asserts `INVALID_REQUEST` from service validation.
- Step 2 independent spec review: `c3f7affc-e897-4906-bbb7-d259a64432fd` (`ready`, `0` blockers).
- Step 5 independent combined review: `1f1bf944-6913-4f6a-aae6-313286434a2d` (`ready`, `0` blockers, `fa10ac7a6454a450590c63c58bec6e027cc1da9e`).
- Merged `origin/main` (`38af3bdd4f4acfcad9506361ed65f7d546372d39`) cleanly with zero conflicts; new candidate `a019e8094daa32a001fb322163e3978d2545abf3`.
- Outcome: PR #1712 (`https://github.com/azurras/christopherbell.dev/pull/1712`) passed CI and merged verified head `a019e8094daa32a001fb322163e3978d2545abf3` as `351944526aa6db8b3cc950d811dca8ceeb9b345f`. Production readback confirmed revision `3519445`.
