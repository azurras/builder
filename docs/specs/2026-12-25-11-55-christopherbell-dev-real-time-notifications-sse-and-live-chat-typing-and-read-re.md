# Spec: Real-time notifications SSE and live chat typing and read receipts

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-4-spec-reviewer` (`6c5c488226fcb5c0c25aa8dd635fbeebc4606ad85da264d1f2d58b2fc8f9fa6e`)
- **Revision:** `9ba8e699a306bf0ddb39319be368973db2b8ae4f`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery4-notifications-chat-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Delivery 3 added SSE for Void posts and direct messages, but notifications and chat presence still lag behind.

- `nav.js` still polls `/api/notifications/2025-09-14/unread-count` every 30 seconds instead of streaming updates.
- `/notifications` requires manual reload to see new mentions, likes, replies, messages, or lunch invites.
- `/messages` shows no typing indicator and does not update outgoing `Seen` read receipts live.
- Delivery 3 review left three small follow-ups: a blank-ID guard in `MessageStreamService.publishMessage`, `onPage` ID dedupe in `home-feed.js`, and deeper payload-capturing stream tests.

## Goals
- Add an authenticated per-account notification SSE stream (`R-1`).
- Add live DM read receipts and ephemeral typing indicators (`R-2`).
- Lazily connect notification SSE in `nav.js` and live-update `/notifications` without growing `app.js` static imports (`R-3`).
- Wire throttled typing pings, auto-clearing `#typingIndicator`, and live `Seen` labels into `/messages` (`R-4`).
- Resolve all three non-blocking follow-ups from Delivery 3 review (`R-5`).
- Preserve Modulith boundaries, ArchUnit rules, strict CSP, Checkstyle, and `/survive` and `/thebell` isolation (`R-6`).

## Non-Goals
- Do not persist typing indicators to MongoDB.
- Do not add WebSockets, STOMP, Redis, external brokers, or npm packages.
- Do not weaken CSP or expose private notifications on public routes.
- Do not modify `survive.css`, `thebell.css`, or their templates.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `dev.christopherbell.notification.stream` (`NotificationStreamEvent`, `NotificationStreamService`, `NotificationStreamController`) exposing `GET /api/notifications/2026-07-29/stream` (`text/event-stream`, `Cache-Control: no-store`, `X-Accel-Buffering: no`, `@PreAuthorize("@permissionService.hasAuthority('USER')")`). Read account ID from Spring Security `Authentication` without importing `PermissionService`. Keep this route off `SecurityConfig.PUBLIC_URLS` (`403` anonymous, `401` invalid bearer token). Cap at `5` emitters per account and `200` global (`503` when full), send `:connected` initially, run 25-second `:keepalive` `@Scheduled` heartbeats, use `AtomicBoolean` single-decrement cleanup, and complete emitters outside locks in `@PreDestroy`. Publish `notification-created` with server-computed `unreadCount` after save in `NotificationDeliveryService.deliver` inside a best-effort `try/catch` so stream errors never release the fanout permit or fail delivery. In `NotificationInboxService`, publish `notification-read` with server-computed `unreadCount` only when transitioning from unread to read, and publish `notifications-read-all` with `unreadCount=0`. |
| R-2 | Extend `MessageStreamEvent` and `MessageStreamService` with `conversation-read` (`conversationWith`, `otherAccountId`, `messageIds`, `readAt`) and `typing` (`conversationWith`, `otherAccountId`). Return newly read message IDs from `ConversationService.markIncomingMessagesRead` and publish `conversation-read` to the sender when non-empty. Add `POST /api/messages/2026-07-29/conversation/{username}/typing` (`204 No Content`, `@PreAuthorize("@permissionService.hasAuthority('USER')")`) through `MessageService` and `MessageDeliveryService.notifyTyping`. Reuse `AccountTrustService` and reject self, suspended sender or recipient, and blocked targets with zero database writes. |
| R-3 | Add `API.notifications.stream` and `API.messages.typing` in `static/js/lib/api.js`. In `nav.js`, load `../lib/sse.js` via dynamic `import('../lib/sse.js')` only when signed in so `app.js` static imports stay within `86,434` bytes. Use a stream generation guard across the async `import()`, close any prior stream before opening, and gate the 30-second `notificationPoll` callback on `!this.notificationStreamConnected`. Apply authoritative server `unreadCount` and dedupe items by `id` on `notification-created`, `notification-read`, and `notifications-read-all`. Guard `loadNotifications()` against overwriting newer SSE updates, and close cleanly on `disconnectedCallback` and `auth:logout`. In `notifications.js`, connect `API.notifications.stream` to prepend new items (deduped by `id`) and sync read states live. |
| R-4 | In `messages.js`, export `applyConversationReadEvent` and `shouldSendTypingPing`. Throttle outgoing typing pings on `#messageText` input to at most once per `2.5s`. Render `#typingIndicator` (`@handle is typing...`) with `3.5s` auto-clear, clearing on incoming messages, `openConversation`, and `archiveActiveConversation`. Render `Seen` on read outgoing bubbles (`mine=true && read=true`) and update live on `conversation-read`. Add `#typingIndicator` (`aria-live="polite"`) in `templates/messages.html` and style with `--cb-*` tokens in `messages.css`. |
| R-5 | Guard `senderAccountId` and `recipientAccountId` against null or blank values before `MessageDetail.from` in `MessageStreamService.publishMessage` (skipping any blank branch safely). Export `mergeFeedPageItems` and dedupe `FEED_ITEMS` by `id` inside `home-feed.js`'s `SCROLLER.onPage`. Add package-private `createEmitter` hooks so `PostStreamServiceTest`, `MessageStreamServiceTest`, and `NotificationStreamServiceTest` verify exact event payloads, target isolation, and initial-send failure cleanup. |
| R-6 | Keep all new Java classes inside `dev.christopherbell.notification.stream` and `dev.christopherbell.message.stream`. Preserve `ModularMonolithArchitectureTest`, `SecurityConfigTest`, strict CSP, `survive.css`, and `thebell.css`. Pass `.\gradlew.bat check bootJar` (including Checkstyle main and test), Python unit tests, 10 available feature-map groups, and two-context Playwright verification. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Anonymous `GET /api/notifications/2026-07-29/stream` returns `403`, invalid bearer tokens return `401`, and `USER` requests return `200`, `text/event-stream`, `Cache-Control: no-store`, `X-Accel-Buffering: no`, and `:connected`. Full capacity returns `503`. `notification-created` delivery errors never fail notification persistence or release fanout permits. |
| AC-2 | R-2 | `POST /api/messages/2026-07-29/conversation/{username}/typing` is private (`403` anonymous), returns `204` for valid users, rejects self/suspended/blocked targets, and writes nothing to MongoDB. Opening a conversation sends `conversation-read` with newly read message IDs only to the sender. |
| AC-3 | R-3 | `app-entry-budget.test.js` passes within `86,434` bytes with dynamic `import('../lib/sse.js')` in `nav.js`. Two-context Chrome tests verify User B's navbar bell updates live on `/` within 3 seconds and `/notifications` prepends a new notification live within 3 seconds without reload. |
| AC-4 | R-4 | Two-context Chrome tests verify typing in User A's composer shows `@userA is typing...` on User B's screen within 3 seconds. They verify User B opening User A's message updates User A's bubble to `Seen` live within 3 seconds. Unit tests verify typing throttling and `applyConversationReadEvent`. |
| AC-5 | R-5 | `MessageStreamService.publishMessage` ignores null or blank participant IDs safely. `home-feed.js` `onPage` dedupes by `id`. Payload-capturing emitter tests verify `mine=true`/`mine=false`, third-account silence, archive/read/typing targeting, and initial `:connected` failure cleanup. |
| AC-6 | R-6 | `.\gradlew.bat check bootJar`, `ops/local/features` tests, 10 available feature-map groups, and screenshot inspection pass with zero console/CSP errors and zero edits to `survive.css`, `thebell.css`, or CSP. |

## Verification
Run unit, security, architecture, Checkstyle, and build suites plus an isolated candidate session with disposable MongoDB `test`, 10 feature-map groups, and two-context Playwright checks.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `NotificationStreamServiceTest`, `NotificationStreamControllerSecurityTest`, `NotificationDeliveryServiceTest`, and `SecurityConfigTest`. Check live stream headers and `403`/`401` rejections on the candidate. | PASS | `NotificationStreamServiceTest`, `NotificationStreamControllerSecurityTest`, `NotificationDeliveryServiceTest` (including permit-safety test), and `SecurityConfigTest` passed. Candidate rejected anonymous with `403` and invalid bearer token with `401`. |
| AC-2 | Run `MessageStreamServiceTest`, `MessageServiceTest`, and `SecurityConfigTest` matcher checks for `/typing`. Verify live typing and read receipts in Chrome. | PASS | `MessageStreamServiceTest`, `MessageServiceTest` (self and suspended recipient rejected with zero DB writes), and `SecurityConfigTest` passed. Candidate rejected anonymous `/typing` with `403` and delivered live typing and `conversation-read`. |
| AC-3 | Run `app-entry-budget.test.js` and `realtime-notifications-chat.test.js`. Run two-context Playwright checks on `/` (live bell badge) and `/notifications` (live prepend). | PASS | `app-entry-budget.test.js` passed within `86,434` bytes with dynamic `import('../lib/sse.js')` in `nav.js`. Chrome confirmed live bell badge on `/` (`0.06s`) and live notification prepend on `/notifications` (`0.22s`). |
| AC-4 | Run `realtime-notifications-chat.test.js` for typing throttling and read-receipt helpers. Verify live `#typingIndicator` and `Seen` label in two-context Chrome tests and inspect screenshots. | PASS | `realtime-notifications-chat.test.js` passed. Chrome confirmed `@handle is typing...` (`0.05s`) and live `Seen` read receipt (`0.14s`). All 4 screenshots visually inspected. |
| AC-5 | Run `MessageStreamServiceTest`, `PostStreamServiceTest`, and `home-feed` dedupe unit tests. | PASS | Payload-capturing emitter tests verified `mine=true`/`mine=false`, third-account silence, archive/read/typing targeting, blank-ID guards, and initial `:connected` failure cleanup. `mergeFeedPageItems` passed. |
| AC-6 | Run `node --check`, `.\gradlew.bat check bootJar`, Python unit tests, and 10 available feature-map groups. Confirm `git diff` leaves `survive.css`, `thebell.css`, and CSP unchanged. | PASS | `node --check`, Python tests (`6/6`), `:website:automationPester` (`189/189`), `:website:jsTest`, `:website:checkstyleMain`, `:website:checkstyleTest`, `:website:test` (updated stream tests rerun green), and `:website:bootJar` passed. All 10 available feature-map groups (`13/13`) passed with `0` leftover listeners. Limit: `/music` requires `-MusicMediaToolsRoot`. |

## Architecture

### Current Architecture
- `nav.js` polls `unread-count` every 30 seconds; `/notifications` loads only on page visit.
- `/messages` streams new messages and archive events, but lacks typing pings and live read receipts.

```mermaid
flowchart TD
    Nav["nav.js (30s poll)"] --> NotifAPI["NotificationController REST"]
    NotifPage["notifications.js (load only)"] --> NotifAPI
    MsgJS["messages.js (SSE messages only)"] --> MsgStream["MessageStreamService"]
```

### New Architecture
- `notification.stream` mirrors `message.stream` inside the `notification` domain with zero cross-area bytecode dependencies.
- `message.stream` adds ephemeral `typing` and `conversation-read` events on the existing DM SSE channel.
- `nav.js` dynamically imports `lib/sse.js` on sign-in so `app.js` static graph weight stays unchanged.

```mermaid
flowchart TD
    NotifMut["NotificationDelivery & Inbox"] --> NotifStream["NotificationStreamService (5/acct, 200 global)"]
    NotifStream --> NotifCtrl["GET /api/notifications/2026-07-29/stream (USER)"]
    NotifCtrl --> Nav["nav.js (dynamic import sse.js)"]
    NotifCtrl --> NotifPage["notifications.js"]
    MsgMut["ConversationService & MessageDelivery"] --> MsgStream["MessageStreamService (+typing, +read)"]
    MsgStream --> MsgJS["messages.js (#typingIndicator, Seen)"]
```

#### Impact
- Instant bell badges, live notification log, typing feedback, and live read receipts.
- Zero database schema changes, zero `app.js` static bundle growth, and zero ArchUnit regressions.

## Assumptions
- Single-instance in-memory `SseEmitter` registries cover the current single-node deployment.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Stream failures during `NotificationDeliveryService.deliver` can release a fanout permit if placed inside the save `try/catch`. Mitigate by publishing strictly after save succeeds and catching `RuntimeException`.
- Importing `sse.js` statically from `nav.js` would grow `app.js` initial bundle; mitigate with dynamic `import('../lib/sse.js')` verified by `app-entry-budget.test.js`.
- Typing pings can spam requests. Mitigate with `2.5s` client throttling and zero database writes.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 4 (item #1 of 6 requested upgrades: notifications SSE, typing/read receipts, and Delivery 3 follow-ups).
- Pre-edit spec review round 1 (`Delivery 4 Spec Reviewer`) returned `changes_requested` with four blockers. Updated `R-1` through `R-5` to keep `conversationWith` on `MessageStreamEvent`, send authoritative `unreadCount` on notification events, reject suspended recipients on typing, and guard async dynamic import races in `nav.js`.
- Pre-edit spec review round 2 (`Delivery 4 Spec Reviewer`) returned `ready` with zero blockers.
- Combined code and evidence review (`Delivery 4 Combined Reviewer`): `ready` with zero blockers on commit `9ba8e699a306bf0ddb39319be368973db2b8ae4f`.
- Spoke PR #1674 passed CI and squash-merged as `2ce1b11343efb487bb4e26055c3bfce667c683f5`. Live production confirmed serving `2ce1b11`.
