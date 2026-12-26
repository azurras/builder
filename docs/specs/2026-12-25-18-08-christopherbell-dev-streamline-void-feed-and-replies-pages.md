# Spec: Streamline Void feed and replies pages

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-13-spec-reviewer` (`fa945d1491372b5957fede707c9143bc71e8b1bd26b4806a77fcff08fae1b370`)
- **Revision:** `ea802ab1978bbce4898bcc7eb9dc1bd19774f962`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery13-void-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The Void feed (`/void`), post cards, and thread page (`/p/{id}`) still show duplicate buttons, noisy badges, thick stripes, and heavy borders. The user asked for a streamlined minimalist interface across the site, keeping only functional essentials.

- `/void` shows a keyboard-shortcut `?` button, a `Cmd/Ctrl + Enter` hint, and a persistent `Live` pill.
- Post cards repeat `Replies` and `Copy link` buttons alongside `Share`, `Reply`, `Like`, and `Save`, and carry thick left stripes and shadows.
- `/p/{id}` shows a duplicate thread map, `Newest reply`, a reply-count pill, hardcoded `Y` composer avatar, and `Reply depth N` labels.

## Goals
- Streamline `/void` header, composer, toolbar, and status pill while keeping shortcuts and live updates active (`R-1`).
- Streamline shared post cards in `feed-render.js` and `void.css` to minimalist ghost controls with flat borders (`R-2`).
- Streamline `/p/{id}` replies page to a clean single-column thread with conditional collapse controls and theme-safe tokens (`R-3`).
- Cover streamlined behavior with JS tests, `:website:check`, `:website:bootJar`, feature map (`13/13`), and dark/light Playwright proof (`R-4`).

## Non-Goals
- Do not remove posting, replying, liking/keep-alive, bookmarking, sharing, editing, deleting, reporting, hiding threads, or branch collapsing.
- Do not remove keyboard shortcut behavior (`j`, `k`, `l`, `b`, `r`, `n`, `?`, `Esc`).
- Do not add external CDNs, npm packages, or inline scripts.
- Do not edit `main.css`, `survive.*`, `thebell.css`, or backend Java endpoints.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | In `templates/void/index.html`, remove `<span class="composer-hint">` and `<button id="feedShortcutsHintBtn">`, and set `#postText` to `rows="3"`. Keep `th:if="${postExpirationEnabled}"` and `th:text` copy intact, with `<h1>Void</h1>` when expiration is off. Override `.void-shell-page .site-hero-void:not(:has(.void-rules))` in `void.css` for a flat borderless `760px` header. Set `.feed-composer-input` `min-height: 84px` and `.feed-composer-actions` `justify-content: flex-end`. In `home-feed.js`, remove the `#feedShortcutsHintBtn` listener while keeping `attachFeedShortcuts` active. Show `#feedStreamStatus` only while `state === 'reconnecting'`. |
| R-2 | In `static/js/lib/feed-render.js`, remove `.post-replies-toggle`, `.post-copy-btn`, and their event handlers (keep `.post-share-btn`). Reading existing replies happens on `/p/{id}`. In `postStatusChips`, remove `Reply` and `New` chips, keeping `Edited`, `Kept alive`, and `Expires soon`. Keep `.keep-alive-label` `visually-hidden` when `!hasExpiration` (synced on click) so permanent posts show icon and count only. Make `.post-bookmark-btn` icon-only with synced `aria-label`, `aria-pressed`, and `title`. Support optional `ctx.onReplyTrigger` after the `!ctx.isLoggedIn()` redirect check. Unhide `.replies` when an inline reply posts. In `void.css`, remove the `6px` left stripe (including mobile `4px` at `max-width: 576px`), card drop shadows, hover lift transform, and `.feed-list::before`. Style actions and `.post-menu-btn` as flat ghost buttons. Replace `rgba(22, 26, 32, 0)` with `transparent` on both `.post-text-wrap.is-collapsed::after` rules. |
| R-3 | In `templates/post.html`, remove `#threadNavigation`, `#jumpNewestReply`, `.void-thread-composer-avatar`, and `#threadReplyPill`. Move `#replyComposer` below `#rootPost`. Keep `th:text` on `#replyComposerMeta`. Keep `<div id="threadControls" class="void-thread-controls d-none" role="group" aria-label="Thread controls">` with `#expandAllReplies` (`Expand collapsed`), shown only when `collapsedBranches.size > 0`. In `post.js`, remove `newestReplyInThread` and `renderThreadNavigation` usage, attach `onReplyTrigger` only on the focused post's `ctx` (never on `#threadList` replies) to focus `#replyText`, and wire `Cmd/Ctrl + Enter` on `#replyText`. Show a compact `type="button"` `Collapse`/`Expand` button only on replies with child replies (no `.void-thread-depth-label`). Update `#threadControls` visibility in `renderThread` and `rerenderThreadReplies`. For guests, hide `#replyText` and `#replyBtn`, and insert a safe DOM `Sign in to reply` anchor in `#replyComposerMeta` via `loginRedirectUrl()`. In `void.css`, set `.void-thread-container` to `width: min(100%, 760px); overflow: visible;`, `.void-thread-composer` to `display: block`, `.void-thread-topbar` background to `var(--cb-surface)`, and both `::placeholder` rules to `var(--cb-ink-muted)`. Remove unused CSS for removed controls. |
| R-4 | Add JS tests in `website/src/test/js/feed-render-lifespan.test.js` covering streamlined `postStatusChips` and `createFeedItem` markup using lightweight DOM stubs. Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, 10 non-Music feature-map groups (`13/13`), and Playwright checks on `/void` and `/p/{id}` in dark and light themes with screenshot inspection, zero console/page/CSS errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `/void` omits `#feedShortcutsHintBtn` and `.composer-hint`, hides `#feedStreamStatus` when connected, and renders a flat header and `rows="3"` composer. Pressing `?` still opens `#feedShortcutsModal`, and `Esc` closes it. |
| AC-2 | R-2 | Shared post cards omit `.post-replies-toggle`, `.post-copy-btn`, `New` chip, and `Reply` chip. Reply, Like/Keep-alive, Bookmark, and Share remain functional. Cards show flat borders without thick left stripes or shadows. |
| AC-3 | R-3 | `/p/{id}` omits `#threadNavigation`, `#jumpNewestReply`, `#threadReplyPill`, `.void-thread-composer-avatar`, and `.void-thread-depth-label`. `#threadControls` stays hidden until a reply branch collapses. Guests see `Sign in to reply`. Topbar and placeholders use theme tokens cleanly in dark and light modes. |
| AC-4 | R-4 | `feed-render-lifespan.test.js`, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright checks pass with zero errors and `0` leftover listeners. Dark and light screenshots confirm clean minimalist layout and contrast. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks on `/void` and `/p/{id}` in dark and light themes.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `void/index.html`, `home-feed.js`, and Playwright checks on `/void` (including `?` modal and hidden `#feedStreamStatus`). Inspect dark and light screenshots. | PASS | `/void` omits `#feedShortcutsHintBtn` and `.composer-hint`, hides `#feedStreamStatus` while connected, renders a flat header and compact composer, and opens shortcuts via `?`. |
| AC-2 | Run `feed-render-lifespan.test.js` and Playwright checks on post card controls, Like, Bookmark, and inline reply. Inspect card styling in screenshots. | PASS | `feed-render-lifespan.test.js` and Playwright passed. Cards omit `.post-replies-toggle`, `.post-copy-btn`, `New`, and `Reply` chips, with crisp inline SVG icons. |
| AC-3 | Run Playwright checks on `/p/{id}` for removed chrome, conditional `#threadControls`, nested branch collapse/expand, guest composer, and light-mode topbar color. Inspect screenshots. | PASS | `/p/{id}` omits duplicate thread chrome, keeps `#threadControls` hidden until collapse, indents nested replies, shows `Sign in to reply` for guests, and themes light mode cleanly. |
| AC-4 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright with `0` leftover listeners. | PASS | `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright passed with `0` errors and `0` leftover listeners. |

## Architecture

### Current Architecture
- `/void` shows a boxed hero header, keyboard hint button, composer hint, and permanent `Live` status pill.
- Shared post cards carry `6px` left stripes, shadows, `New`/`Reply` chips, duplicate `Replies` toggle, and duplicate `Copy link`.
- `/p/{id}` shows `#threadNavigation`, `#jumpNewestReply`, `#threadReplyPill`, a hardcoded `Y` avatar, and hardcoded dark topbar RGBA.

```mermaid
flowchart TD
    Void["/void (hint, ?, Live pill)"] --> Card["Post card (6px stripe, duplicate buttons)"]
    Post["/p/{id} (map, jump, depth labels, Y avatar)"] --> Card
```

### New Architecture
- `/void` renders a flat header, compact composer, minimal filter toolbar, and `reconnecting`-only status pill.
- Shared post cards render flat `1px` borders, ghost action buttons (`Reply`, `Like`, icon-only `Save`), and essential chips only.
- `/p/{id}` renders a clean `760px` thread with `#replyComposer` below the root post, theme-token topbar, and conditional collapse controls.

```mermaid
flowchart TD
    Void["/void (flat header, compact composer)"] --> Card["Flat card (Reply, Like, Save, Share menu)"]
    Post["/p/{id} (760px, composer, conditional controls)"] --> Card
```

#### Impact
- Reduces visual clutter across Void feed and replies pages while keeping all social features and keyboard shortcuts intact.

## Assumptions
- Keeping `thread-navigation.js` intact avoids breaking `thread-navigation.test.js` while `post.js` imports only `replyIdsWithChildren` and `visibleThreadAfterCollapsedBranches`.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Removing `.post-replies-toggle` can hide newly submitted inline replies; mitigate by removing `d-none` from `.replies` when an inline reply posts.
- Hardcoded dark topbar RGBA breaks light mode; mitigate by switching `.void-thread-topbar` to `var(--cb-surface)` and asserting its computed color in Playwright.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 13: streamline Void feed, shared post cards, and `/p/{id}` replies page to a minimalist layout.
- Replaced post-card Font Awesome icons with `16px` inline SVG icons, removed avatar halo rings, and indented nested replies.
- PR `#1683` merged as `0527bdd78c23bb1a3f30306e47a888a3b0ce7abc` from verified head `ea802ab1978bbce4898bcc7eb9dc1bd19774f962`. Production serves `0527bdd`.
