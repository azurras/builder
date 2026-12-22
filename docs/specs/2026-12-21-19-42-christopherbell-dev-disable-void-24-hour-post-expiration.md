# Spec: Disable Void 24-hour post expiration

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spec-reviewer` (`3c74f865e0634e284188803436bad430c428693aa69961acb536273f86dcc922`)
- **Revision:** `9bf97c70b5d21dbf4cf5d3e0aa7b3883dca2f557`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/disable-void-24-hour-post-expiration-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void posts currently expire and disappear after 24 hours unless users add likes or replies. Low traffic leaves the Void empty and deletes past posts permanently.

- `posts.expiration.enabled` defaults to `true` in `application.yml`, so `PostExpirationService` assigns 24-hour deadlines and deletes expired post trees every 10 minutes.
- Discovery queries, people suggestions, and federation outbox queries filter by `expiresOn > now`, hiding legacy posts that carry past deadlines.
- Void templates, social previews, thread replies, and post cards show 24-hour rules, countdown timers, `Keep alive · +24h`, and `Expiring Soon` controls.
- `/void/explore` displays `Fading soon` and `Recently revived` sections that rely on expiration deadlines.

## Goals
- Make Void posts permanent by default by setting `posts.expiration.enabled` to `false` (`R-1`, `R-2`).
- Keep legacy posts with stored `expiresOn` timestamps visible and permanent while expiration is disabled (`R-2`).
- Present permanent Void copy, `Like` / `Liked` controls, Newest-only main feed sorting, and minimal Explore panels (`R-3`, `R-4`, `R-5`, `R-6`).
- Preserve full config-toggle reversibility when `posts.expiration.enabled` is set to `true` (`R-7`).

## Non-Goals
- Do not delete MongoDB indexes, migrations, `PostExpirationService`, or `DomainCollectionManifest` entries.
- Do not migrate or modify existing `expiresOn` fields in MongoDB documents.
- Do not rename the Void brand or alter the dark Lost Signal theme.
- Do not change the underlying `/like` API route, database vocabulary, or `PostFeedItem` record shape.
- Do not alter post editing windows (`posts.edit-window: 15m`), new-account rate limits, or thread hiding.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Set `posts.expiration.enabled` to `false` in `application.yml` so new posts store `expiresOn: null` and scheduled cleanup does not run. |
| R-2 | When `posts.expiration.enabled` is `false`, omit `expiresOn` filtering from discovery, people, and federation queries, and omit `expiresOn` from `PostFeedItem` responses. |
| R-3 | Update `/void` to show permanent copy, hide the 24-hour rules list, and hide the `Expiring Soon` sort selector while keeping the Lost Signal theme. |
| R-4 | Render post-card engagement as `Like` / `Liked` without `+24h` feedback, `Kept alive` chips, countdown timers, or expiry animations when `expiresOn` is absent. |
| R-5 | Update `/p/{postId}` composer copy, `VoidPostSocialPreview`, and `post-vanished.html` copy for permanent posts when expiration is disabled. |
| R-6 | Render only `New arrivals`, `Topics`, and `People` on `/void/explore`, omit `Fading soon` and `Recently revived`, and update `/void/topic/{topic}` copy. |
| R-7 | Keep all expiration behavior, timers, `Keep alive · +24h` UI, sort controls, and Explore panels active when `posts.expiration.enabled` is `true`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `application.yml` sets `posts.expiration.enabled: false`; creating a new root post or reply leaves `expiresOn` as `null` and scheduled cleanup deletes zero posts. |
| AC-2 | R-2 | With `posts.expiration.enabled=false`, `PostFeedItemAssembler` outputs `expiresOn == null` even for legacy posts carrying past `expiresOn` values. |
| AC-3 | R-2 | With `posts.expiration.enabled=false`, `VoidDiscoveryQueryRepository`, `VoidPeopleDiscoveryQueryRepository`, `FederationOutboxQueryRepository`, and `FederationOutboundCoordinator` do not filter out posts by `expiresOn`. `fadingSoon` returns an empty page without querying MongoDB. |
| AC-4 | R-3 | `GET /void` renders permanent Void copy, signed-out prompt referencing likes, zero 24-hour rule list items, and no `feedSort` / `Expiring Soon` dropdown. |
| AC-5 | R-4 | On permanent posts (`expiresOn` absent), feed cards show `Like` / `Liked` with accurate accessible count labels, no `+24h` flash, no `Kept alive` chip, and no countdown timer. |
| AC-6 | R-5 | `/p/{postId}` shows `Share a reply in this thread.` for signed-in users, `VoidPostSocialPreview` omits temporary/keep-alive text, and missing post 404 omits `Nothing lasts unless people care.`. |
| AC-7 | R-6 | `GET /void/explore` renders only `new`, `topics`, and `people` panels and makes zero browser requests to `/discovery/fading` or `/discovery/revived`. Topic pages show permanent copy and matching posts. |
| AC-8 | R-7 | Setting `posts.expiration.enabled=true` restores 24-hour rules, `feedSort`, `fading`/`revived` Explore panels, `expiresOn` in `PostFeedItem`, expiration query filters, lifespan preview copy, and `Keep alive · +24h` UI. |

## Verification
Run targeted unit tests, JavaScript tests, and isolated local runtime checks on the committed candidate before opening a pull request.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Update `PostExpirationConfigurationTest`. Add disabled-mode tests in `PostExpirationServiceTest` for root/reply `expirationForNewPost` returning `null` and `purgeExpiredPosts` deleting zero posts. In runtime, create a root post and reply; verify `expiresOn` is absent in MongoDB and `null` on `GET /api/posts/2025-09-14/{id}`. | PASS | `PostExpirationConfigurationTest` and `PostExpirationServiceTest` passed. Runtime created root and reply; MongoDB and `GET /api/posts/2025-09-14/{id}` showed `expiresOn` null/absent. |
| AC-2 | Add unit test in `PostFeedItemAssemblerTest` with legacy `expiresOn` and `expirationEnabled=false`; inspect feed API JSON in runtime with a seeded legacy post. | PASS | `PostFeedItemAssemblerTest` proved disabled mode strips legacy `expiresOn`. Runtime API returned `expiresOn: null` without direct DB writes. |
| AC-3 | Add disabled-mode unit tests in `VoidDiscoveryQueryRepositoryTest`, `VoidPeopleDiscoveryQueryRepositoryTest`, `FederationOutboxQueryRepositoryTest`, and `FederationOutboundCoordinatorTest`; verify seeded legacy post appears in runtime discovery. | PASS | All four unit test suites passed in disabled mode. Runtime `/discovery/fading` returned empty `items: []` and `nextCursor: null`. |
| AC-4 | Update `ViewControllerTest` for `/void`; inspect `/void` in browser signed out and signed in. | PASS | `ViewControllerTest` passed. Runtime HTTP and browser checks confirmed permanent copy and no 24-hour rules or `#feedSort`. |
| AC-5 | Update `feed-render-lifespan.test.js`; exercise create post, `Like`, and unlike in browser on `/void`, `/profile`, and `/u/{username}`. | PASS | `jsTest` (`510/510`) passed. Runtime `PUT`/`DELETE` like toggled `1`/`0` with `expiresOn: null`. Browser cards showed `Like 0` without timers. |
| AC-6 | Update `VoidPostSocialPreviewTest` and `ViewControllerTest`; check `/p/{postId}` reply composer, `og:description`, and `/p/does-not-exist` in runtime. | PASS | Unit tests passed. Runtime `/p/{id}` rendered permanent `og:description` and reply copy. `/p/does-not-exist` returned 404 without the old tagline. |
| AC-7 | Update `ViewControllerTest` and `a11y-markup.test.js`; inspect `/void/explore` panels, network requests, and `/void/topic/permanent` in browser. | PASS | Tests passed. Runtime `/void/explore` rendered 1 permanent `og:description`, 3 panels, and zero fading/revived calls. `/void/topic/permanent` worked; `bad.topic` returned 400. |
| AC-8 | Keep default `true` test constructors exercising enabled-mode filters; add enabled-mode tests in `ViewControllerTest` (`posts.expiration.enabled=true`), `PostFeedItemAssemblerTest`, `VoidPostSocialPreviewTest`, and `feed-render-lifespan.test.js`. | PASS | `VoidExpirationEnabledViewControllerTest`, `PostFeedItemAssemblerTest`, `VoidPostSocialPreviewTest`, `feed-render-lifespan.test.js`, and default-`true` repository tests passed. |

## Architecture

### Current Architecture
- `application.yml` enables `posts.expiration.enabled: true` across profiles.
- `PostExpirationService` assigns 24-hour deadlines and runs scheduled cleanup; `PostFeedItemAssembler` forwards `post.getExpiresOn()` unconditionally.
- Discovery, people discovery, and federation repositories filter on `expiresOn > now` unconditionally.
- Void templates and frontend scripts always display 24-hour copy, `Keep alive · +24h`, `Expiring Soon` sorting, and five Explore panels.

```mermaid
flowchart TD
    Config["application.yml (enabled: true)"] --> ExpSvc["PostExpirationService"]
    Config --> Feed["PostFeedItemAssembler (emits expiresOn)"]
    Queries["Discovery / People / Federation"] -->|"always filters expiresOn > now"| Mongo["MongoDB content"]
    Feed --> UI["Void Templates & feed-render.js (24h UI)"]
```

### New Architecture
- `application.yml` defaults `posts.expiration.enabled: false`; existing constructors keep `expirationEnabled = true` overloads for test compatibility, while `@Autowired` constructors inject the property.
- `PostFeedItemAssembler` emits `null` for `expiresOn` when disabled; query repositories and `FederationOutboundCoordinator` bypass `expiresOn` filtering when disabled.
- `VoidViewController` exposes `@ModelAttribute("postExpirationEnabled")` so Thymeleaf templates toggle 24-hour copy, rules, sort dropdown, and Explore panels.
- `VoidPostSocialPreview`, `feed-render.js`, and `post.js` derive permanent versus expiration presentation from the presence of `expiresOn`.

```mermaid
flowchart TD
    Config["application.yml (enabled: false)"] --> ExpSvc["PostExpirationService (no-op)"]
    Config --> Assembler["PostFeedItemAssembler (null expiresOn)"]
    Config --> Queries["Discovery / People / Federation (skip expiresOn filter)"]
    Config --> Ctrl["VoidViewController (postExpirationEnabled model attr)"]
    Ctrl --> Templates["Void Thymeleaf Templates (permanent default)"]
    Assembler --> JS["feed-render.js & post.js (Like / no timer)"]
```

#### Impact
- New and existing Void posts persist indefinitely and stop showing countdowns, expiry animations, or `Keep alive · +24h` prompts.
- `/void/explore` drops `Fading soon` and `Recently revived`; `void-discovery.js` skips requests for panels absent from the DOM.
- MongoDB schema, indexes, API paths, and `PostFeedItem` field shapes stay unchanged; setting `posts.expiration.enabled=true` restores expiration behavior.

## Assumptions
- `PostExpirationService` and `MongoPostExpirationStore` already treat `expirationEnabled = false` as no expiration creation, no deadline derivation, and no cleanup.
- Existing `Post` documents with stored `expiresOn` values remain intact in MongoDB.
- The Void `/like` endpoint continues to accept `PUT` and `DELETE` requests and update like edges and counts without deriving deadlines when disabled.
- `void-discovery.js` already ignores discovery panel definitions whose DOM container is absent.

## Risks
- Legacy documents with past `expiresOn` values disappear or trigger client expiry animations if any query or assembler misses the toggle. Mitigated by unit tests across assembler, discovery, people, and federation paths.
- Calling `GET /api/posts/2026-07-28/discovery/fading` directly while disabled sorts on `null` `expiresOn` and fails cursor encoding. Mitigated by returning an empty page immediately when disabled.
- Existing unit tests invoke 2-arg and 7-arg constructors directly. Mitigated by keeping backward-compatible constructors that delegate with `expirationEnabled = true` and marking the property-injecting constructors `@Autowired`.
- `PublicSitemapService` already checks `posts.expiration.enabled` when counting and querying posts. Confirmed during inspection.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke pull request merges to `main` with green required CI checks.
- [x] Live `christopherbell.dev` deployment reports the merged commit SHA on `/actuator/info`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-21` for project `christopherbell-dev`.
- Baseline inspected commit on `christopherbell.dev` `main`: `042af219`.
- User confirmed: permanent posts, Void name and dark Lost Signal theme with `Like` button, minimal Explore (`New arrivals`, `Topics`, `People`) and Newest-only main feed, and config-toggle reversibility (`posts.expiration.enabled: false`).
- The primary `christopherbell.dev` checkout contains unrelated uncommitted edits (including `templates/index.html`). Implementation uses a clean isolated worktree branched from `origin/main` (`042af219`).
- `MongoPostExpirationStore.incrementCounter` still records `lastExtendedOn` when disabled; `expiresOn` derivation stays guarded by `mutation.deriveDeadline()`. `FederationOutboundCoordinator.active` keeps the orphan-reply root check when disabled.
- `templates/index.html` uncommitted edits outside this scope contain temporary 24-hour copy; their owner must align that copy separately.
- Combined independent review (`combined-reviewer`) on `9bf97c70b5d21dbf4cf5d3e0aa7b3883dca2f557`: verdict `ready`, `0` blockers. Non-blocking notes: browser check ran on `8ba2ae63` before head-only meta fix in `9bf97c70` (HTTP verified); legacy past-`expiresOn` coverage is unit-tested; `:website:jsTest` was cached on the final run.
- Delivered via PR `#1667` (`https://github.com/azurras/christopherbell.dev/pull/1667`): verified head `9bf97c70b5d21dbf4cf5d3e0aa7b3883dca2f557` squash-merged as `8ede85898052ca4657c80ba4f3403fc8f75d4b67` after green CI. Production `/actuator/info` reports `8ede858`.
