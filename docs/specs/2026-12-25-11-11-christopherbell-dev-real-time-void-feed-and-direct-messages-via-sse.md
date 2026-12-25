# Spec: Real-time Void feed and direct messages via SSE

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `realtime-sse-spec-reviewer` (`af02938dfbdd5ec40670dfb02e6042d63f1862e02a82ded1f8d29d82038f912b`)
- **Revision:** `f8d1f8f4faea984d0d5f9c5eb4d8fb40e67e9490`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/realtime-sse-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void feeds and direct messages currently rely on manual refreshes and 15-second feed polling. Visitors miss live posts, likes, edits, deletes, and incoming messages.

- `home-feed.js` polls `/api/posts/2025-09-14/feed?limit=1` every 15 seconds and only reveals a banner.
- `post.js` reloads the page after replies and receives no live updates for edits, likes, or new replies.
- `messages.js` has no live push transport. Users see new direct messages only after reopening a thread or reloading.
- `SecurityConfig` already permits `DispatcherType.ASYNC` and `DispatcherType.ERROR`, so native Server-Sent Events (SSE) fit the existing Spring MVC stack.

## Goals
- Add a public Void feed SSE stream that broadcasts new posts, edits, likes, and deletes (`R-1`).
- Add an authenticated per-account direct-message SSE stream scoped strictly to participants (`R-2`).
- Bound emitter capacity, send heartbeats, prune dead emitters, and isolate mutation paths from stream failures (`R-3`).
- Add a CSP-safe native `EventSource` client outside the `app.js` static import graph (`R-4`).
- Update `home-feed.js`, `post.js`, and `messages.js` with live rendering, deduplication, and fallback polling (`R-5`).
- Preserve Spring Modulith boundaries, ArchUnit rules, strict CSP, and `/survive` and `/thebell` isolation (`R-6`).

## Non-Goals
- Do not add WebSockets, STOMP, Redis, external brokers, or npm dependencies.
- Do not change MongoDB schemas or add database change streams.
- Do not weaken Content Security Policy or expose private messages on public endpoints.
- Do not modify `/survive` (`survive.css`), `/thebell` (`thebell.css`), or `app.js` / `nav.js` imports.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `dev.christopherbell.post.stream` (`PostStreamEvent`, `PostStreamService`, `PostStreamController`) exposing `GET /api/posts/2026-07-29/stream` (`text/event-stream`, `Cache-Control: no-store`, `X-Accel-Buffering: no`). Add `"GET:/api/posts" + APIVersion.V20260729 + "/stream"` to `SecurityConfig.PUBLIC_URLS`. Broadcast `post-created` with a public `PostFeedItem` (`liked=false`) after reply rollback checks. Broadcast `post-updated` (`text`, `editedOn`, `linkPreviews`, unchanged `topics`), `post-liked` (`likesCount`, `expiresOn`, `lastExtendedOn` only when `delta != 0`), and `post-deleted` (`postId`, `rootId`, `parentId`). |
| R-2 | Add `dev.christopherbell.message.stream` (`MessageStreamEvent`, `MessageStreamService`, `MessageStreamController`) exposing `GET /api/messages/2026-07-29/stream` (`text/event-stream`, `Cache-Control: no-store`, `X-Accel-Buffering: no`) protected by `@PreAuthorize("@permissionService.hasAuthority('USER')")`. Read account ID from Spring Security `Authentication` without importing `PermissionService`. Do not add this route to `SecurityConfig.PUBLIC_URLS`; anonymous requests are rejected (HTTP `403` without credentials; HTTP `401` with an invalid bearer token). Publish `message-received` from `MessageDeliveryService.sendMessage` (`mine=true` to sender, `mine=false` to recipient). Publish `conversation-archived` with `otherUsername` and `otherAccountId` from `ConversationService.archiveConversationWith` to the archiving account only. |
| R-3 | Cap `PostStreamService` at `200` emitters and `MessageStreamService` at `5` emitters per account and `200` global emitters. Return `ResponseEntity` HTTP `503` directly when full. Synchronize in-memory cap checks, inserts, and removals without I/O inside locks. Send an initial `: connected` SSE comment and remove the emitter if that send fails. Use a 30-minute timeout and 25-second `: keepalive` `@Scheduled` heartbeats (reusing `SchedulingConfiguration`). Guard global counter decrements against duplicate completion and timeout callbacks, and prune empty account keys. Catch `IOException`, `IllegalStateException`, and feed-assembly failures without failing mutations. Call `emitter.complete()` outside locks in `@PreDestroy`. |
| R-4 | Add `API.posts.stream` and `API.messages.stream` in `static/js/lib/api.js`. Create `static/js/lib/sse.js` with `nextReconnectDelayMs` and `connectEventStream` using native `EventSource`, exponential backoff (`1s` to `30s`), malformed JSON tolerance, and cleanup on `pagehide` and `pubsub` `auth:logout`. Guard `EventSource`, `window.addEventListener`, and `window.removeEventListener` so Node unit tests run cleanly. Do not import `sse.js` from `app.js` or `nav.js`; keep `app-entry-budget.test.js` within `86,434` raw bytes. |
| R-5 | Wire `connectEventStream` into `home-feed.js`, `post.js`, and `messages.js`. In `home-feed.js`, prepend `post-created` at top on `all` plus `newest` with `id` dedupe, optimistic cleanup, and `LATEST_TS` update. Show `#newPostsBanner` when scrolled or filtered. Apply `post-updated`, `post-liked` (preserving viewer `liked`), and `post-deleted` (matching `postId` or deleted root subtree). Pause 15-second polling while connected. In `post.js`, bind `#replyBtn` once and use a dedicated `refreshThreadPreservingState()` helper that preserves `#replyText` and `collapsedBranches`. Show removed state when the current post is deleted. In `messages.js`, append and dedupe active-thread messages without forcing scroll when scrolled up, and guard quiet read-sync with `isCurrentConversationSelectionFor`. Dedupe background `message-received` by `id` before incrementing unread badges, guard `CustomEvent` dispatch for `notifications:changed`, and sync `conversation-archived` by `otherUsername`. Render quiet `#feedStreamStatus` and `#messagesStreamStatus` pills using `--cb-*` tokens. |
| R-6 | Keep all new Java classes inside existing `dev.christopherbell.post` and `dev.christopherbell.message` areas with zero new cross-area internal dependencies (`ModularMonolithArchitectureTest` passes). Leave `survive.css`, `thebell.css`, and CSP directives unchanged. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Anonymous `GET /api/posts/2026-07-29/stream` returns `200`, `text/event-stream`, `Cache-Control: no-store`, and `X-Accel-Buffering: no`. `PostStreamService` publishes `post-created` (`liked=false`), `post-updated`, `post-liked` (no `liked` field), and `post-deleted`. |
| AC-2 | R-2 | Anonymous `GET /api/messages/2026-07-29/stream` is rejected (`403` without credentials; `401` with an invalid bearer token). Authenticated `USER` requests return `200`, `text/event-stream`, `Cache-Control: no-store`, and `X-Accel-Buffering: no`. `message-received` delivers `mine=true` only to sender and `mine=false` only to recipient, never to a third account. `conversation-archived` delivers only to the archiving account. |
| AC-3 | R-3 | Full capacity returns `503` on both stream endpoints. Dead emitters are removed without throwing to HTTP mutations. Repeated timeout and completion callbacks decrement global DM count once. `@PreDestroy` completes emitters and local candidate stops cleanly with zero leftover listeners. |
| AC-4 | R-4 | `sse.js` reconnects with capped exponential backoff (`1s` to `30s`), ignores malformed JSON, closes cleanly on `pagehide` and `auth:logout`, and is excluded from `app.js` static imports (`app-entry-budget.test.js` passes within `86,434` bytes). |
| AC-5 | R-5 | Two-context Chrome tests verify live Void post, like, and delete updates within 3 seconds without reload. They verify live DM updates in open threads and unread badges on background threads within 3 seconds. Unit tests verify optimistic cleanup, banner fallback, draft preservation, and archive sync. |
| AC-6 | R-6 | `ModularMonolithArchitectureTest`, `AsyncDispatcherSecurityIntegrationTest`, `:website:jsTest`, `:website:test`, `:website:bootJar`, Python unit tests, and 10 available feature-map groups pass with zero console or CSP errors and zero changes to `survive.css` or `thebell.css`. |

## Verification
Run unit, security, architecture, and build suites plus an isolated local candidate session with disposable MongoDB `test`, 10 feature-map groups, and two-context Playwright SSE checks.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `PostStreamServiceTest` and `PostStreamControllerTest`. Check live `GET /api/posts/2026-07-29/stream` headers against the candidate. | PASS | `PostStreamServiceTest` and `PostStreamControllerTest` passed. Candidate returned `200`, `text/event-stream`, `Cache-Control: no-store`, `X-Accel-Buffering: no`, and initial `:connected` chunk. |
| AC-2 | Run `MessageStreamServiceTest`, `MessageStreamControllerSecurityTest`, and `SecurityConfigTest` matcher checks for both routes. Verify anonymous `GET /api/messages/2026-07-29/stream` returns `403` and an invalid bearer token returns `401` against the candidate. | PASS | `MessageStreamServiceTest`, `MessageStreamControllerSecurityTest`, and `SecurityConfigTest` passed. Candidate rejected anonymous requests with `403` and invalid bearer tokens with `401`. |
| AC-3 | Test capacity cap (`503`), dead-emitter pruning, double-callback counter guard, and `@PreDestroy` shutdown in unit tests. Confirm `Stop-Candidate.ps1` exits cleanly with zero listeners. | PASS | Unit and slice tests confirmed `503` caps, single-decrement cleanup, dead-emitter pruning, and shutdown. `Stop-Candidate.ps1` stopped cleanly with `0` listeners on all candidate and MongoDB ports. |
| AC-4 | Run `realtime-stream.test.js` and `app-entry-budget.test.js` inside `:website:jsTest`. | PASS | `realtime-stream.test.js` and `app-entry-budget.test.js` passed inside `:website:jsTest` (`521/521`) and as recorded case `JS / sse.js reconnect, state helpers, and app entry budget`. |
| AC-5 | Run two-context Playwright script `verify_realtime_sse.py` for live Void post/like/delete and live DM open/background unread updates, plus `realtime-stream.test.js`. Inspect screenshots. | PASS | `verify_realtime_sse.py` exited `0` on `f8d1f8f4`: Void post `0.06s`, like `1.38s`, delete `0.06s`, open DM `0.05s`, unread badge `0.05s`, zero console or CSP errors. Screenshots inspected (`void-live-post.png`, `messages-live-open.png`, `messages-live-unread.png`). |
| AC-6 | Run `node --check`, `:website:jsTest`, `:website:test`, `:website:bootJar`, `ops/local/features` tests, and 10 available feature-map groups. Confirm `git diff` leaves `survive.css`, `thebell.css`, and CSP unchanged. | PASS | `node --check`, `ops/local/features` (`6/6`), `:website:jsTest` (`521/521`), `:website:test` (including `ModularMonolithArchitectureTest`), and `:website:bootJar` passed. All 10 available feature-map groups (`13/13`) passed. `survive.css`, `thebell.css`, and CSP had zero diffs. Limit: `/music` requires `-MusicMediaToolsRoot`. |

## Architecture

### Current Architecture
- Void feed relies on 15-second polling in `home-feed.js` and full page reloads in `post.js`.
- Direct messages load only on initial visit, send, or thread switch in `messages.js`.

```mermaid
flowchart TD
    HomeJS["home-feed.js (15s poll)"] --> PostAPI["PostController REST"]
    MsgJS["messages.js (manual refresh)"] --> MsgAPI["MessageController REST"]
```

### New Architecture
- `post.stream` and `message.stream` live inside their owning domain modules and push JSON events over `SseEmitter`.
- `static/js/lib/sse.js` wraps native `EventSource` and is imported only by `home-feed.js`, `post.js`, and `messages.js`.

```mermaid
flowchart TD
    PostMut["PostCreation/Editing/Interaction"] --> PostStream["PostStreamService (cap 200)"]
    PostStream --> PostCtrl["GET /api/posts/2026-07-29/stream (public)"]
    PostCtrl --> HomeJS["home-feed.js & post.js"]
    MsgMut["MessageDelivery & ConversationService"] --> MsgStream["MessageStreamService (5/acct, 200 global)"]
    MsgStream --> MsgCtrl["GET /api/messages/2026-07-29/stream (USER)"]
    MsgCtrl --> MsgJS["messages.js"]
    SSE["lib/sse.js (EventSource)"] --> HomeJS
    SSE --> MsgJS
```

#### Impact
- Visitors see Void updates and incoming direct messages immediately without reloading.
- Existing REST endpoints, database schema, CSP policy, and `app.js` bundle size stay intact.

## Assumptions
- Single-instance in-memory `SseEmitter` registries cover the current single-node deployment.
- `SchedulingConfiguration` already enables `@Scheduled` tasks across the application.
- Public Void SSE broadcasts cannot enforce per-viewer mute, block, or hide-thread filtering. Filtered posts stay hidden again on the next full reload.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Reverse proxies can buffer SSE responses; mitigate with `Cache-Control: no-store`, `X-Accel-Buffering: no`, and 25-second `: keepalive` comments.
- Open SSE streams can delay shutdown; mitigate by completing all emitters in `@PreDestroy`.
- Broadcast bugs can leak private DMs or viewer-specific `liked` state; mitigate with strict per-account keying, `liked=false` on `post-created`, omitting `liked` from `post-liked`, and dedicated negative tests.
- Importing `sse.js` from `app.js` would inflate lightweight route bundles; mitigate by checking `app-entry-budget.test.js`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 3 of 3 requested improvements.
- Pre-edit spec review round 1 (`Realtime SSE Spec Reviewer`) returned `changes_requested` with four blockers. Updated `R-1` through `R-5` and `AC-2` to resolve every blocker and warning. `MessageStreamController` reads `Authentication` directly, and `conversation-archived` includes `otherUsername` and `otherAccountId`. Node test globals are guarded, and `post.js` uses `refreshThreadPreservingState()`.
- Pre-edit spec review round 2 (`Realtime SSE Spec Reviewer`) returned `ready` with zero blockers.
- Wording alignment (`403` without credentials, `401` invalid bearer token) confirmed `ready` by `Realtime SSE Spec Reviewer`.
- Combined code and evidence review (`Realtime SSE Combined Reviewer`): `ready` with zero blockers on commit `8059aed9bace9fbe8f96e710006380e58dda44d9`. Non-blocking follow-ups noted for deeper unit-test payload assertions and `onPage` ID dedupe.
- Fixed CI Checkstyle unused import (`SseEmitter`) in `PostStreamServiceTest.java` (`a2626610`) and elevated open `.post-menu` stacking order in `main.css` (`f8d1f8f4`). Re-verified all 15 cases on `f8d1f8f4`, and `Realtime SSE Combined Reviewer` confirmed `ready` with zero blockers.
- Spoke PR #1673 passed CI and squash-merged as `888b6ac4a70182d9c56a1577541f311d839b87f0`. Live production confirmed serving `888b6ac`.
