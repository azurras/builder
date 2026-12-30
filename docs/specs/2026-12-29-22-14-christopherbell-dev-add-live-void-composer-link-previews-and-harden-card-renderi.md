# Spec: Add live Void composer link previews and harden card rendering

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `72253ecd-cac0-45b7-b856-e59e2259044e` (`534bb397465e788463a1921dd93983a074698f381601e1a52c6467dfa0563280`)
- **Revision:** `23ecb9bf207eae7d7f3f1fd8ff423695f0f11312`
- **Last Updated:** `2026-12-30`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\void-live-link-previews\add-live-void-composer-link-previews-and-harden-card-renderi-plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation
Void users compose posts with external links but cannot see link preview cards before posting. Feed preview thumbnails also lack lazy loading, referrer hardening, and broken-image fallback behavior.

- `composer-preview.js` passes `linkPreviews: []`, so live preview cards never render in the composer.
- No authenticated endpoint exists to resolve link previews for draft post text through `PostLinkPreviewService`.
- `linkPreviewCardMarkup` in `feed-render.js` renders preview `<img>` tags without `loading="lazy"`, `decoding="async"`, or `referrerpolicy="no-referrer"`.
- Broken external preview thumbnails leave an empty image box because no CSP-safe error handler hides `.post-link-preview-image`.

## Goals
- Expose an authenticated, rate-limited `POST /api/posts/2026-07-29/link-preview` endpoint backed by `PostLinkPreviewService` (`R-1`).
- Render debounced live link preview cards in the Void composer with abort, sequence guard, cache, and silent fallback (`R-2`).
- Harden preview thumbnail `<img>` attributes and CSP-safe broken-image fallback in `feed-render.js` (`R-3`).
- Keep `main.css`, `void.css`, and `SecurityConfig.java` unchanged (`R-4`).

## Non-Goals
- Do not add user image uploads for Void or Survive.
- Do not edit `main.css`, `void.css`, or `SecurityConfig.java`.
- Do not bypass or weaken `PostLinkPreviewService`, SSRF destination policy, or Mongo cache expiry rules.
- Do not add inline `onerror` handlers or new frontend dependencies.
- Do not run `/music` local runtime checks because `-MusicMediaToolsRoot` is unavailable on this host.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `POST /api/posts/2026-07-29/link-preview` in `dev.christopherbell.post.preview`. Require `USER` authority, valid non-blank text (max 280 chars), a per-account rate limit, and `Cache-Control: no-store`. Delegate to `PostLinkPreviewService.resolveForText(text)`. |
| R-2 | Update `api.js`, `composer-preview.js`, and `composer.js` for live link previews in signed-in drafts. Debounce calls (~450 ms) for distinct non-rich-embed `http(s)` URLs within 280 chars. Use `AbortController`, a sequence guard, a bounded cache, silent fallback, and `linkPreviewCardMarkup`. |
| R-3 | Update `linkPreviewCardMarkup` in `feed-render.js` to add `loading="lazy"`, `decoding="async"`, and `referrerpolicy="no-referrer"` with no inline `onerror`. Wire a CSP-safe `error` listener to hide `.post-link-preview-image` and add `.post-link-preview-no-image` on feed and composer cards. |
| R-4 | Keep `main.css`, `void.css`, and `SecurityConfig.java` unchanged and satisfy modular-monolith architecture rules and Checkstyle. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Unauthenticated `POST /api/posts/2026-07-29/link-preview` returns HTTP `401`. |
| AC-2 | R-1 | Authenticated requests with blank, missing, or over-280-character `text` return HTTP `400`. |
| AC-3 | R-1 | Authenticated valid requests return HTTP `200`, `Cache-Control: no-store`, and `Response<List<PostLinkPreview>>` from `PostLinkPreviewService.resolveForText(text)`. |
| AC-4 | R-1 | Exceeding the per-account rate limit returns HTTP `429` with `Cache-Control: no-store`, `Retry-After`, and `success: false` JSON envelope without calling `PostLinkPreviewService`. |
| AC-5 | R-2 | Typing or pasting `http(s)` URLs debounces calls to `API.posts.linkPreview` (~450 ms) and skips over-limit or rich-embed URLs. Superseded calls abort via `AbortController`, and stale responses are ignored. |
| AC-6 | R-2 | Cached URLs render without duplicate requests. `reset()` and `destroy()` cancel timers and abort active calls. Errors or HTTP `429` fall back silently without caching transient failures. |
| AC-7 | R-3 | Preview card `<img>` tags include `loading="lazy" decoding="async" referrerpolicy="no-referrer"` and zero inline `onerror` attributes. |
| AC-8 | R-3 | A preview thumbnail `error` event hides `.post-link-preview-image` (`d-none` and `hidden`) and adds `.post-link-preview-no-image` to `.post-link-preview` in both feed items and composer preview cards. |
| AC-9 | R-4 | `git diff` leaves `main.css`, `void.css`, and `SecurityConfig.java` untouched, and `ModularMonolithArchitectureTest`, Checkstyle, full Gradle `check`, `:website:bootBuildInfo`, `:website:bootJar`, and isolated `/void` Playwright verification pass with zero CSP or console errors. |

## Verification
Run targeted Java, architecture, and JavaScript tests plus full Gradle checks and isolated local `/void` runtime verification with Playwright screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | MockMvc slice test (`PostLinkPreviewControllerTest`) sends anonymous POST and asserts HTTP `401`. | PASS | `PostLinkPreviewControllerTest` returned HTTP `401` with zero service calls. Live `SecurityConfig` rejected anonymous POST with HTTP `403`. |
| AC-2 | MockMvc slice test sends missing, blank, and 281-character `text` payloads as `USER` and asserts HTTP `400`. | PASS | `PostLinkPreviewControllerTest` returned HTTP `400` for missing, blank, and 281-char `text`. Live Playwright checks returned `400` for blank and 281-char payloads. |
| AC-3 | MockMvc slice test mocks `PostLinkPreviewService` and `CurrentAccountPort`, asserts HTTP `200`, `Cache-Control: no-store`, and JSON payload. | PASS | `PostLinkPreviewControllerTest` returned HTTP `200`, `Cache-Control: no-store`, and expected `PostLinkPreview` JSON. Live SSRF request returned `200`, `no-store`, and `[]`. |
| AC-4 | Unit test (`PostLinkPreviewRateLimiterTest`) covers window limit, reset, key isolation, and eviction; MockMvc test asserts HTTP `429`, `Retry-After`, `no-store`, and zero service calls. | PASS | `PostLinkPreviewRateLimiterTest` (3/3) and `PostLinkPreviewControllerTest` passed HTTP `429`, `Retry-After: 1`, `no-store`, and zero `PostLinkPreviewService` calls. |
| AC-5 | Node tests (`composer-live-preview.test.js`) verify debounce timing, over-limit skip, rich-embed skip, `AbortController` signal cancellation, and stale sequence suppression. | PASS | `composer-live-preview.test.js` (5/5) and `composer-preview.test.js` (8/8) passed in `:website:jsTest`. Playwright confirmed debounced POST with `X-XSRF-TOKEN`. |
| AC-6 | Node tests verify URL cache hits, `reset()`/`destroy()` cleanup, and silent error/429 fallback without caching transient errors. | PASS | `composer-live-preview.test.js` verified cache hits, `200` miss caching, non-cached `429`, and timer/abort cleanup. Playwright confirmed cache hit and hidden alert on `429`. |
| AC-7 | Node tests (`feed-render-lifespan.test.js`) assert `loading="lazy"`, `decoding="async"`, `referrerpolicy="no-referrer"`, and no `onerror` attribute in `linkPreviewCardMarkup`. | PASS | `feed-render-lifespan.test.js` passed all attribute assertions. Live Playwright DOM check matched `loading=lazy`, `decoding=async`, `referrerpolicy=no-referrer`, and `onerror=null`. |
| AC-8 | Node tests dispatch `error` on a preview `<img>` inside `createFeedItem` and composer preview container and assert `.post-link-preview-image` is hidden and `.post-link-preview-no-image` is added. | PASS | Node tests verified `hidden=true`, `d-none`, and `post-link-preview-no-image`. Playwright confirmed broken thumbnail hiding on `/void` and screenshot inspected. |
| AC-9 | Run `git diff --stat`, `Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar`, isolated `Start-Candidate.ps1` with non-Music feature checks, and Playwright `/void` dark/light desktop plus `390x844` mobile checks with inspected screenshots. | PASS | Guard diff empty for `main.css`, `void.css`, and `SecurityConfig.java`. Full Gradle check, Pester, 9 feature groups (12/12 cases), and Playwright passed with 0 CSP/console errors and 0 leftover listeners. |

## Architecture

### Current Architecture
- `PostLinkPreviewService` in `dev.christopherbell.post.preview` extracts up to 3 distinct `http(s)` URLs, enforces SSRF checks, and uses Mongo cache.
- Only `PostCreationService` calls `PostLinkPreviewService.resolveForText` during post creation.
- `composer-preview.js` hardcodes `linkPreviews: []` when calling `richEmbedMarkupForPost`.
- `linkPreviewCardMarkup` in `feed-render.js` builds preview `<img>` tags without lazy, async, referrer, or error-fallback wiring.

```mermaid
flowchart TD
    Composer["composer.js"] --> Preview["composer-preview.js (linkPreviews: [])"]
    Preview --> Rich["feed-render.js richEmbedMarkupForPost"]
    PostCreate["PostCreationService"] --> Service["PostLinkPreviewService"]
    Service --> Policy["SSRF Policy + Bounded HTTP Client + Mongo Cache"]
    Feed["createFeedItem"] --> Card["linkPreviewCardMarkup (raw img)"]
```

### New Architecture
- `PostLinkPreviewController` accepts authenticated `POST /api/posts/2026-07-29/link-preview` with `@Valid PostLinkPreviewRequest`.
- `PostLinkPreviewRateLimiter` enforces a bounded per-account fixed-window budget (`20` requests per `60` seconds, max `10000` keys) using an injected `Clock` and `CurrentAccountPort`.
- Allowed requests delegate to `PostLinkPreviewService.resolveForText(text)` and return `Response<List<PostLinkPreview>>` with `Cache-Control: no-store`.
- `composer.js` debounces calls to `API.posts.linkPreview`, aborts stale calls, guards by sequence number, caches resolved URLs in memory, and renders cards with `composerPreviewMarkup`.
- `feed-render.js` emits hardened `<img>` attributes and exports `wireLinkPreviewImageFallbacks(container)` for CSP-safe error handling in feed items and composer previews.

```mermaid
flowchart TD
    Composer["composer.js (debounce + AbortController + seq + cache)"] --> Api["api.js API.posts.linkPreview"]
    Api --> Controller["PostLinkPreviewController (@PreAuthorize USER)"]
    Controller --> Limiter["PostLinkPreviewRateLimiter (Clock + CurrentAccountPort)"]
    Limiter -->|Allowed| Service["PostLinkPreviewService"]
    Limiter -->|Limited| TooMany["429 no-store + Retry-After"]
    Service --> Policy["SSRF Policy + Bounded HTTP Client + Mongo Cache"]
    Composer --> Preview["composer-preview.js"]
    Preview --> Card["feed-render.js linkPreviewCardMarkup + wireLinkPreviewImageFallbacks"]
    Feed["createFeedItem"] --> Card
```

#### Impact
- Signed-in Void authors see resolved link preview cards while composing posts, matching published feed cards.
- Existing `composerPreviewMarkup(model, sanitize)` two-argument callers remain compatible.
- `PostLinkPreviewService` SSRF protections, DNS pinning, and Mongo cache remain the sole outbound fetch path.
- Browser preview thumbnails never send `Referer` headers and degrade cleanly on broken image loads under strict CSP.

## Assumptions
- `SecurityConfig.java` already requires authentication for `POST /api/posts/2026-07-29/link-preview` via `.anyRequest().authenticated()` and protects cookie sessions with CSRF tokens.
- `dev.christopherbell.account.api.CurrentAccountPort` is a published API allowed under `LegacyModuleDependencyRules`.
- Existing CSS classes `.post-link-previews`, `.post-link-preview`, `.post-link-preview-image`, `.post-link-preview-no-image`, and `.d-none` provide layout and hiding without CSS edits.
- Local runtime verification uses the isolated MongoDB `test` candidate and excludes `/music` because `-MusicMediaToolsRoot` is unavailable.

## Risks
- Outbound fetch abuse by an authenticated account: mitigated by `PostLinkPreviewRateLimiter` per account, existing Mongo cache, URL count limit, and SSRF policy.
- Stale out-of-order preview responses overwriting newer composer text: mitigated by `AbortController` plus monotonic `requestSeq` checks on response and error handlers.
- Non-URL edits can trigger excessive preview requests. Mitigation: debounce by `450` ms, deduplicate URLs, and cache `200` responses (including empty misses).
- Broken external image thumbnails clutter layouts or trigger CSP errors. Mitigation: emit `loading="lazy"`, `decoding="async"`, and `referrerpolicy="no-referrer"`, and bind a JS `error` listener without inline `onerror`.
- Memory growth in the process-local rate limiter or browser cache: mitigated by bounded LRU `LinkedHashMap` (`10000` accounts) and bounded JS `Map` (`50` URLs).

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `main.css`, `void.css`, and `SecurityConfig.java` remain unmodified.
- [x] Validated verification report is saved via `write-verification-report`.

## Open Questions
- None.

## Implementation Notes
- Prior fingerprint `1cbfaf0c78e8b01f029a446885b8094e22c7025c9320857e0b367995780e3773` (Step 2 reviewer `8087ab7f-58ad-4666-a4eb-eb31369049de`) amended solely to resolve `Open Questions` to `- None.` after approving `post/preview/README.md`. Re-approved by `72253ecd-cac0-45b7-b856-e59e2259044e` (`534bb397465e788463a1921dd93983a074698f381601e1a52c6467dfa0563280`).
- Combined review verdict: `ready` with zero blockers (`72253ecd-cac0-45b7-b856-e59e2259044e`) on candidate `05efda9c90e664039f6ef79f0bc584e4b829bc65`.
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev`.
- Base commit: `57c1bbb66af059f689ca0be1a0f7a62d04801546`.
- Worktree: `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\void-live-link-previews` on branch `work/void-live-link-previews`.
- Outcome: PR #1726 merged verified head `23ecb9bf207eae7d7f3f1fd8ff423695f0f11312` (prior `05efda9c`, CodeQL fix `246353fd`) as `5ea70481d116de9d58c2d278c22be991652f5df2` (`5ea7048`). Production readback confirmed live revision `5ea7048`.
- Reviews: spec `8087ab7f-58ad-4666-a4eb-eb31369049de` (`ready`, 0 blockers); combined `72253ecd-cac0-45b7-b856-e59e2259044e` (`ready`, 0 blockers); CodeQL delta `a5b35a02-8cdc-4a19-9130-9ab3e27a8aa6` (`ready`, 0 blockers); merge delta `923b3d1a-9ac9-44c3-ae6c-0b5ba10c6970` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-christopherbell-dev-void-live-link-previews.md`.
