# Spec: Fix notifications DOM XSS alert and SSE async disconnect errors

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `3d65ee9a-db29-4aba-bfc2-e375e21b6470` (`3ec9260c81b88f09bb8e91eda6ba6c357fd93bd248cb11bef13cadf63e6eb5c8`)
- **Revision:** `57cc543ead88b9e8390d3912298829c6217c18e9`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\fix-codeql-sse-async\fix-notifications-dom-xss-alert-and-sse-async-disconnect-err-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Two defects affect notification center security hygiene and server-sent event disconnect logging in `christopherbell.dev`.

- CodeQL High-Severity Alert #37 flags `js/xss-through-dom` at `website/src/main/resources/static/js/notifications.js:183`.
- `notifications.js` assigns `list.innerHTML` from template strings and assigns `window.location.href` from DOM `data-target-url` attributes.
- `renderNotificationSettings` also uses `settingsForm.innerHTML` instead of safe DOM construction.
- `NotificationStreamService`, `MessageStreamService`, and `PostStreamService` call `emitter.complete()` after a failed `send()`.
- In Spring WebMVC 7.1.1, `DefaultSseEmitterHandler.complete()` calls `outputMessage.flush()` on the broken response and triggers `setErrorResult(AsyncRequestNotUsableException)`.
- Prior candidate logs show `INTERNAL_SERVER_ERROR` stack traces from `AsyncRequestNotUsableException` during SSE teardown before commit `38af3bdd`.
- On baseline `57c1bbb6`, `SecurityConfig` permits `DispatcherType.ASYNC` and `DispatcherType.ERROR`, but omits `DispatcherType.INCLUDE` for `/error`.
- When an SSE response is already committed, Tomcat 11 `StandardHostValve.custom` dispatches `/error` via `ApplicationDispatcher.include()` (`DispatcherType.INCLUDE`).
- That caused `AuthorizationFilter` to throw `AuthorizationDeniedException` and `ExceptionTranslationFilter` to log `Unable to handle the Spring Security Exception because the response is already committed.`

## Goals
- Close CodeQL Alert #37 by removing DOM-to-navigation and `innerHTML` sinks from `notifications.js` (`R-1`, `R-2`).
- Preserve notification center markup, classes, datasets, unread state, settings toggles, mark-read calls, and navigation (`R-1`, `R-2`).
- Prevent redundant failing `flush()` calls and raw `IOException` error noise when SSE clients disconnect (`R-3`, `R-4`).
- Confirm zero `AuthorizationDeniedException` on authenticated SSE disconnect without weakening initial request authorization (`R-4`, `R-5`).

## Non-Goals
- Modifying Spring Security filter-chain authorization rules for initial `REQUEST` dispatches.
- Changing `components/nav.js`, which already uses `safeNotificationTarget` from commit `bad80a15`.
- Removing `notificationSettingsMarkup` export from `static/js/lib/notifications.js`, which existing tests import.
- Changing `cbell-lib` `ControllerExceptionHandler` unless live candidate verification exposes an unhandled disconnect exception.
- Changing Music, Shared Folder, or unrelated templates and scripts.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Refactor `notifications.js` to render notification items, the empty state, and category settings with safe DOM APIs only (`createElement`, `textContent`, `className`, `dataset`, `replaceChildren`). Remove `notificationItemHtml` and the unused `sanitize` import. Export `notificationPreferenceEntries` from `static/js/lib/notifications.js` to share category labels without duplication. |
| R-2 | Resolve notification click navigation from in-memory `notificationState.items` through `safeRedirectTarget(notificationTargetUrl(notification), '/notifications')`. Do not read `data-target-url` from the DOM into `window.location.href`. Keep `data-notification-id`, validated `data-target-url`, unread class, mark-read `POST`, and `notifications:changed` event behavior unchanged. |
| R-3 | Update `NotificationStreamService`, `MessageStreamService`, and `PostStreamService` so `IOException` failures from `send()` or eviction close the emitter with `completeWithError` carrying `AsyncRequestNotUsableException` instead of calling `emitter.complete()`. Preserve single-removal accounting and `IllegalStateException` handling. |
| R-4 | Keep `@PreAuthorize("@permissionService.hasAuthority('USER')")` and initial `REQUEST` authorization unchanged. Permit `DispatcherType.INCLUDE` strictly when `RequestDispatcher.INCLUDE_REQUEST_URI` equals `<contextPath>/error` via `SecurityConfig.isCommittedErrorInclude`. Add focused regression tests verifying anonymous SSE requests stay rejected, non-`/error` `INCLUDE` dispatches stay denied, authenticated SSE disconnects do not throw `AuthorizationDeniedException`, and failed `send()` calls avoid `emitter.complete()`. |
| R-5 | Add JS unit tests covering XSS payloads in actor, title, body, ID, and URL fields plus zero-`innerHTML` rendering via `support/fake-dom.js`. Verify locally on the committed candidate with full Gradle checks, isolated candidate startup, Playwright checks on `/notifications`, and SSE disconnect log inspection. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `website/src/main/resources/static/js/notifications.js` contains zero `innerHTML` assignments and preserves rendered markup, classes, `data-notification-id`, `data-target-url`, unread state, empty state, and settings checkboxes. |
| AC-2 | R-2 | Clicking a notification item navigates to the `safeRedirectTarget`-validated URL from in-memory state, ignores mutated DOM `data-target-url`, and falls back to `/notifications` for invalid or external URLs. |
| AC-3 | R-3 | When `SseEmitter.send()` throws `IOException` or `AsyncRequestNotUsableException` in `NotificationStreamService`, `MessageStreamService`, or `PostStreamService`, the slot is removed once and `completeWithError(AsyncRequestNotUsableException)` is called instead of `complete()`. |
| AC-4 | R-4 | Anonymous SSE requests remain denied (`403`), `INCLUDE` is permitted strictly for `<contextPath>/error` (non-`/error` `INCLUDE` and spoofed `REQUEST` with `INCLUDE_REQUEST_URI=/error` stay denied), and authenticated SSE disconnect/async dispatch regression tests pass with zero `AuthorizationDeniedException`. |
| AC-5 | R-5 | JS unit tests pass against XSS payloads in `actorUsername`, `postText`, `messageText`, `whatsForLunchSessionText`, `postId`, `whatsForLunchSessionId`, and `id`. |
| AC-6 | R-5 | `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar` passes on the committed candidate SHA, and isolated runtime verification on `/notifications` confirms zero console errors, zero `AuthorizationDeniedException` from SSE disconnect, and zero leftover listeners after teardown. |

## Verification
Run targeted checks during iteration and the full verification suite on the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `notifications.js` for zero `innerHTML` and run `notification-ui.test.js` using `support/fake-dom.js` (which throws on `innerHTML`). | PASS | Zero `innerHTML` hits in `notifications.js`; 21/21 JS tests passed including `support/fake-dom.js` DOM rendering and live Playwright `/notifications` desktop dark/light and `390x844` mobile screenshots. |
| AC-2 | Run unit tests in `notification-ui.test.js` that mutate `data-target-url` in the DOM and pass `javascript:`, protocol-relative, and external URLs. | PASS | `notification-ui.test.js` and live Playwright tampered `data-target-url="javascript:window.__xss=3"` click navigated to `/p/96178dd4-62aa-4732-8455-eb91bb310c01` with `window.__xss === null`. |
| AC-3 | Run unit tests in `NotificationStreamServiceTest`, `MessageStreamServiceTest`, and `PostStreamServiceTest` with failing emitters asserting `completeWithError(AsyncRequestNotUsableException)` and zero `complete()` calls on `IOException`. | PASS | All four targeted tests passed (`sendFailureCompletesWithAsyncRequestNotUsableInsteadOfFlushingComplete` in all 3 services plus `evictionSendFailureCompletesWithAsyncRequestNotUsableInsteadOfFlushingComplete` in `NotificationStreamServiceTest`). |
| AC-4 | Run `NotificationStreamControllerSecurityTest`, `MessageStreamControllerSecurityTest`, `PostStreamControllerTest`, and `AsyncDispatcherSecurityIntegrationTest` verifying `403` for anonymous requests, strict `INCLUDE` `/error` scoping, and clean `ASYNC` dispatch on `AsyncRequestNotUsableException`. | PASS | All targeted controller and `AsyncDispatcherSecurityIntegrationTest` tests passed; live candidate returned `403` for anonymous notification and message streams; `INCLUDE` permitted strictly for `<contextPath>/error`. |
| AC-5 | Run `node --check` on touched JS files and `./gradlew :website:jsTest` verifying XSS payload rendering as literal text with no executable DOM markup. | PASS | `node --check` passed on touched JS files; `:website:jsTest` passed inside full Gradle `check`; live XSS mention and DM payloads rendered as literal text with `badTagCount=0` and `window.__xss=null`. |
| AC-6 | Run `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar`, start the isolated candidate with `Start-Candidate.ps1 -WithTestAdministrator`, run Playwright checks on `/notifications` including SSE connect and abrupt disconnect, inspect logs for `AuthorizationDeniedException`, and verify zero leftover listeners after `Stop-Candidate.ps1`. | PASS | Full Gradle check + `bootBuildInfo` + `bootJar` exited `0` (67s). Isolated candidate (`db=test`, port `64277`) passed readiness, build info (`c06fcab6a3979899661d334d8eadb9921e0da03a`), Playwright/TCP-RST SSE test, and all `9/9` feature groups (`12/12` cases). Full logs had `0` `AuthorizationDeniedException`, `0` committed security exceptions, `0` `INTERNAL_SERVER_ERROR`, and `0` `ERROR` lines. Teardown left `0` listeners on ports `64277` and `64276`. |

## Architecture

### Current Architecture
- `notifications.js` formats notification rows and settings with HTML strings and assigns `innerHTML`.
- Click handlers read `data-target-url` from the DOM and assign it directly to `window.location.href`.
- `NotificationStreamService`, `MessageStreamService`, and `PostStreamService` call `emitter.complete()` after any `send()` failure.
- `DefaultSseEmitterHandler.complete()` calls `outputMessage.flush()` on broken responses, triggering `setErrorResult(AsyncRequestNotUsableException)`.

```mermaid
flowchart TD
    NotifData["Notification JSON"] --> HtmlStr["notificationItemHtml()"]
    HtmlStr --> InnerHtml["list.innerHTML"]
    InnerHtml --> DomAttr["DOM data-target-url"]
    DomAttr --> LocationHref["window.location.href (DOM XSS sink)"]
    SendFail["SseEmitter.send() throws IOException"] --> CompleteCall["emitter.complete()"]
    CompleteCall --> FlushFail["outputMessage.flush() throws AsyncRequestNotUsableException"]
    FlushFail --> AsyncError["Async error dispatch"]
```

### New Architecture
- `notifications.js` builds all notification rows, empty state, and settings controls using safe DOM APIs and `replaceChildren`.
- Click handlers call `safeNotificationTarget(notificationState.items, notificationId)` backed by `safeRedirectTarget`.
- All three stream services route `IOException` send failures to `completeAfterSendFailure`, passing `AsyncRequestNotUsableException` to `completeWithError` without calling `flush()`.
- `SecurityConfig` retains `.dispatcherTypeMatchers(DispatcherType.ASYNC, DispatcherType.ERROR).permitAll()`, adds `isCommittedErrorInclude` strictly for `DispatcherType.INCLUDE` targeting `<contextPath>/error`, and keeps `@PreAuthorize` guards unchanged.

```mermaid
flowchart TD
    NotifData["Notification JSON"] --> SafeDom["buildNotificationItem() via createElement/textContent"]
    SafeDom --> Replace["list.replaceChildren()"]
    SafeDom --> MemLookup["safeNotificationTarget(state.items, id)"]
    MemLookup --> ValidUrl["safeRedirectTarget() -> window.location.href"]
    SendFail["SseEmitter.send() throws IOException"] --> CompleteErr["emitter.completeWithError(AsyncRequestNotUsableException)"]
    CompleteErr --> DebugLog["ControllerExceptionHandler logs DEBUG"]
```

#### Impact
- Browser users see identical notification center layout, unread styling, settings toggles, and navigation.
- CodeQL Alert #37 dataflow path from DOM attribute to `window.location.href` is removed.
- Disconnected SSE clients skip redundant failing `flush()` calls and preserve clean `DEBUG`-level handling.
- Auth enforcement on initial SSE requests stays unchanged.

## Assumptions
- Baseline commit is `57c1bbb66af059f689ca0be1a0f7a62d04801546` in isolated worktree `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\fix-codeql-sse-async`.
- Spring Boot `4.2.1`, Spring Security `7.2.1`, Spring WebMVC `7.1.1`, and Tomcat `11.0.30` are active on this branch.
- `Start-Candidate.ps1 -WithTestAdministrator` provides isolated loopback MongoDB `test` on this host (without legacy `-EnableSharedFolder`).
- Local candidate verification excludes `/music` because legacy Music tooling was removed in commit `c4aaa44d`.

## Risks
- Risk: `notifications.js` click handler fails in headless Node when `window` is undefined. Mitigation: pass an explicit `windowRef` or guard `safeRedirectTarget` calls safely in unit tests.
- Risk: Removing `innerHTML` alters whitespace or CSS selectors relied upon by `messages.css`. Mitigation: preserve exact tag hierarchy, class names, `type="button"`, and `data-*` attributes, then inspect desktop and mobile screenshots in Playwright.
- Risk: A live authenticated SSE disconnect still emits `AuthorizationDeniedException` from an unforeseen Tomcat or Spring Security 7 path. Mitigation: verify against the real running candidate in Step 4; if a framework bug appears requiring filter-chain rewrites, stop and escalate before editing `SecurityConfig`.
- Risk: `completeWithError` with a raw `IOException` bypasses `handleAsyncRequestNotUsableException` and logs `INTERNAL_SERVER_ERROR`. Mitigation: always wrap non-`AsyncRequestNotUsableException` `IOException` send failures in `AsyncRequestNotUsableException`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Zero leftover listeners remain after candidate teardown.
- [x] Durable verification report is saved and validated against the reviewed spec.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev`.
- Worktree: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\fix-codeql-sse-async` on branch `work/fix-codeql-sse-async` (port `18012`, aux `18013..18015`).
- Bytecode inspection of `spring-security-web-7.2.1` (`AuthorizationFilter`) confirmed `filterErrorDispatch=true` and `filterAsyncDispatch=true` honor `SecurityConfig`'s `.dispatcherTypeMatchers(DispatcherType.ASYNC, DispatcherType.ERROR).permitAll()`.
- Bytecode inspection of `spring-webmvc-7.1.1` (`DefaultSseEmitterHandler.complete()`) confirmed `emitter.complete()` calls `outputMessage.flush()` and converts `IOException` into `deferredResult.setErrorResult(ex)`.
- Prior candidate log `bell-quiet/candidate.out.log` confirmed `AsyncRequestNotUsableException` escaping `PostStreamService.completeSafely` -> `emitter.complete()` -> `flushBuffer` before commit `38af3bdd`.
- Prior `WARN ACCESS_DENIED status=403 type=AuthorizationDeniedException` entries in test logs carried HTTP request correlation IDs from intentional negative-path 403 checks.
- Paused at Step 2 gate (`depth-1-review-by-chief-of-staff`) before editing code.
- Step 2 independent review (`3f913fc1-0b1d-4d45-9bed-416d525fab0b`) returned `ready` with `0` blockers for prior fingerprint `1cbb6754a4e482e4ac2757f04e00336b7fa52c41fac4e25cb705f10034a49039`.
- Live Tomcat verification on `581f0da06909633557805cd59288f7146796e6d9` proved `StandardHostValve.custom(363)` calls `ApplicationDispatcher.include()` (`DispatcherType.INCLUDE`, `INCLUDE_REQUEST_URI="/error"`) on committed SSE responses.
- Contract amendment approved by Chief of Staff: updated `R-4` and `AC-4` to add `SecurityConfig.isCommittedErrorInclude` strictly for `DispatcherType.INCLUDE` targeting `<contextPath>/error` (prior fingerprint `1cbb6754a4e482e4ac2757f04e00336b7fa52c41fac4e25cb705f10034a49039`).
- Step 5 independent spec-delta and combined review (`3d65ee9a-db29-4aba-bfc2-e375e21b6470`) returned `ready` with `0` blockers for candidate `c06fcab6a3979899661d334d8eadb9921e0da03a` and fingerprint `3ec9260c81b88f09bb8e91eda6ba6c357fd93bd248cb11bef13cadf63e6eb5c8`.
- Branch updated onto `origin/main` (`4861e8ae`, PR #1725) producing `57cc543ead88b9e8390d3912298829c6217c18e9` with identical 13-file diff; reverified full Gradle check, `bootBuildInfo`, `bootJar`, isolated runtime smoke, and TCP-RST SSE disconnect check (`0` `AuthorizationDeniedException`, `0` `ERROR`, `0` leftover listeners).
- Outcome: PR #1728 merged verified head `57cc543ead88b9e8390d3912298829c6217c18e9` (prior `c06fcab6a3979899661d334d8eadb9921e0da03a`) as `30ae4ffe75cc4fa08a375e1ca44205becb2da8c9` (`30ae4ff`). Live production now runs `5ea7048` (includes `30ae4ff`).
- Reviews: spec `3f913fc1-0b1d-4d45-9bed-416d525fab0b` (`ready`, 0 blockers); combined `3d65ee9a-db29-4aba-bfc2-e375e21b6470` (`ready`, 0 blockers); merge delta `3d08f957-5f32-4fdf-ae46-a1319247b065` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-christopherbell-dev-fix-notifications-dom-xss-alert-and-sse-async-disconnect-err.md`.
