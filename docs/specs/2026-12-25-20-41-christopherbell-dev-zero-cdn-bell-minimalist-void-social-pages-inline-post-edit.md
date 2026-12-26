# Spec: Zero-CDN bell, minimalist Void social pages, inline post edit, and void.css cleanup

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-14-spec-reviewer` (`3609021b8a0e87f9349299150575402358843da9fb77bcb80715df924d988941`)
- **Revision:** `3eb2374d55c6ccac9fc5536564054dde8a10affb`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery14-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The site still imports Font Awesome 4 from an external CDN for one navbar bell icon. The remaining Void social pages (`/messages`, `/notifications`, `/void/explore`, `/void/topic`) keep boxed headers, thick stripes, and dark RGBA fills. Post editing and deletion still use blocking browser dialogs, and `void.css` carries dead thread CSS.

- Only `nav.js` still uses a Font Awesome class (`fa-bell-o`), while `main.css` loads the external CDN on every page.
- `/messages` shows a persistent `Live` pill, and `messages.css` and `void-discovery.css` retain heavy borders and boxed headers.
- `feed-render.js` calls `window.prompt` for editing and `confirm` for deleting posts.
- `void.css` keeps dead legacy `.thread-*` rules and a double bottom border on `/p/{id}`.

## Goals
- Replace the navbar bell with an inline SVG and remove the Font Awesome CDN import (`R-1`).
- Apply the flat minimalist style to `/messages`, `/notifications`, `/void/explore`, and `/void/topic` (`R-2`).
- Replace post edit and delete browser dialogs with inline card controls (`R-3`).
- Remove dead legacy thread CSS from `void.css`, fix the double bottom border, and verify with tests and runtime proof (`R-4`).

## Non-Goals
- Do not change backend APIs, MongoDB schemas, or security policies.
- Do not edit `survive.*` or `thebell.css`.
- Do not cover `/wfl`, `/canes-box-tracker`, mobile `390px` sweep, or `profile.js` pagination in this spec (planned for Delivery 15).
- Do not add external CDNs, npm packages, or inline scripts.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | In `static/js/components/nav.js`, replace `<i class="fa fa-bell-o" aria-hidden="true"></i>` with a `16px` inline `<svg class="nav-bell-icon" ... aria-hidden="true">`. In `static/css/main.css`, remove the Font Awesome CDN `@import` and style `.nav-bell-icon`. Keep `main.css <= 45,000` LF bytes and the `app.js` static import graph `<= 86,434` raw bytes. |
| R-2 | In `static/js/messages.js`, show `#messagesStreamStatus` only when `state === 'reconnecting'`. In `static/css/messages.css`, make `.void-messages-header` flat and borderless with `h1` at `1.5rem`. Constrain `.void-notifications-page .void-messages-container` to `max-width: 760px`. Replace hardcoded dark RGBA fills and heavy shadows on `.messages-panel` with `--cb-*` tokens. Replace `4px`/`5px` left stripes with `1px` borders and subtle accent tints. In `static/css/void-discovery.css`, remove the boxed `.void-discovery-hero` slab, align topic shells to `760px`, and use flat `--cb-*` borders across dark and light modes. |
| R-3 | In `static/js/lib/feed-render.js`, replace `window.prompt` editing with an inline `.post-edit-form`. Include a prefilled `textarea` (`maxlength="280"`), live `N / 280` counter, `type="button"` `Cancel`/`Save` buttons, `Escape` cancel, `Cmd/Ctrl + Enter` save, and inline error text. Update the DOM in place using `appendTextWithMentionLinks` and `postStatusChips` without reload. Replace `confirm` deletion with an inline `.post-delete-confirm` bar (`Cancel`, danger `Delete`, inline error). Ignore clicks inside `.post-edit-form` and `.post-delete-confirm` in card navigation. Style both panels in `void.css` using `--cb-*` tokens. |
| R-4 | In `static/css/void.css`, remove dead legacy rules (`.thread-layout`, `.thread-main`, `.thread-side`, `.thread-root-panel`, `.thread-composer-panel`, `.thread-replies-panel`, `.thread-summary-card`, `.thread-panel-header`, `.thread-count-pill`, `.thread-context-card`, `.thread-jump-link`, and their `.void-shell-page` overrides), replace remaining legacy dark RGBA shadows with subtle theme-safe values, and remove `border-bottom` on `.void-thread-list .post-item:last-child`. Add JS tests for zero-CDN bell and inline edit/delete markup. Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks with screenshots, zero errors, and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `main.css` contains no Font Awesome CDN `@import`, `nav.js` renders `.nav-bell-icon` without `fa-bell-o`, and zero network requests hit `maxcdn.bootstrapcdn.com`. `main.css` stays `<= 45,000` LF bytes and `app.js` stays `<= 86,434` bytes. |
| AC-2 | R-2 | `/messages` hides `#messagesStreamStatus` when connected, uses flat headers and token-based panels without thick left stripes. `/notifications` uses a `760px` container. `/void/explore` and `/void/topic/{topic}` use flat headers and clean borders in dark and light modes. |
| AC-3 | R-3 | Editing a post opens `.post-edit-form` inline without browser dialogs, updates text and `Edited` chip in place without reload, and persists on reload. Deleting opens `.post-delete-confirm` inline, supports `Cancel`, and deletes on confirmation. |
| AC-4 | R-4 | Dead legacy `.thread-*` rules are removed from `void.css` and `.void-thread-list .post-item:last-child` removes the double bottom border. JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright pass with zero errors and `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases). Run Playwright checks on `/void`, `/messages`, `/notifications`, and `/void/explore` in dark and light themes.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run JS tests checking `main.css` and `nav.js`, check `app-entry-budget.test.js`, and verify zero Font Awesome requests plus visible `.nav-bell-icon` in Playwright. | PASS | `main.css` drops the Font Awesome CDN import (`37,732` LF bytes). `nav.js` renders `.nav-bell-icon`. `app-entry-budget.test.js` passed and Playwright logged `0` CDN hits. |
| AC-2 | Inspect screenshots and Playwright checks for `/messages` (dark and light, hidden `#messagesStreamStatus`), `/notifications` (dark), and `/void/explore` (dark and light). | PASS | `/messages` hides `#messagesStreamStatus` while connected and uses flat token panels. `/notifications` uses `760px`. `/void/explore` and `/void/topic/testing` render cleanly in dark and light modes. |
| AC-3 | Run JS assertions on `feed-render.js` and Playwright checks for inline edit (in-place update, `Edited` chip, reload persistence). Verify inline delete (`Cancel` keeps post, `Delete` removes it). | PASS | JS tests passed. Playwright verified inline edit updates in place with `Edited` chip and persists on reload, and inline delete supports `Cancel` and confirm with `0` browser dialogs. |
| AC-4 | Verify dead selectors are gone from `void.css`. Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright with `0` leftover listeners. | PASS | Dead `.thread-*` selectors removed and last-child border fixed. `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright passed with `0` errors and `0` leftover listeners. |

## Architecture

### Current Architecture
- `main.css` imports Font Awesome 4 CDN for one `fa-bell-o` icon in `nav.js`.
- `/messages`, `/notifications`, `/void/explore`, and `/void/topic` use boxed headers, thick stripes, and legacy dark RGBA fills.
- `feed-render.js` uses `window.prompt` and `confirm` for post editing and deletion.
- `void.css` retains dead legacy `.thread-*` layout rules.

```mermaid
flowchart TD
    Nav["nav.js (fa-bell-o)"] --> CDN["maxcdn.bootstrapcdn.com"]
    Social["/messages /notifications /void/explore"] --> Boxed["Boxed headers, stripes, RGBA fills"]
    Card["feed-render.js"] --> Dialogs["window.prompt / confirm"]
```

### New Architecture
- `nav.js` renders a self-hosted `16px` inline SVG bell; `main.css` drops the external CDN import.
- `/messages`, `/notifications`, `/void/explore`, and `/void/topic` share flat headers, token-based borders, and `reconnecting`-only status pills.
- `feed-render.js` renders accessible inline edit and delete confirmation panels inside the post card.
- `void.css` removes dead legacy `.thread-*` rules and double bottom borders.

```mermaid
flowchart TD
    Nav["nav.js (inline SVG bell)"] --> ZeroCDN["Zero external CDN imports"]
    Social["/messages /notifications /void/explore"] --> Flat["Flat headers, --cb-* tokens"]
    Card["feed-render.js"] --> Inline["Inline edit & delete panels"]
```

#### Impact
- Removes the last external CDN dependency, unifies the minimalist aesthetic across all Void social pages, replaces blocking dialogs, and shrinks `void.css`.

## Assumptions
- Keeping `.void-thread-jump-links` in `void.css` is unnecessary because `post.js` no longer calls `renderThreadNavigation`.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- In-place DOM editing must preserve XSS safety; mitigate by rendering edited text with `appendTextWithMentionLinks` instead of raw `innerHTML`.
- Removing `box-shadow` and dark RGBA fills can reduce visual separation; mitigate by inspecting dark and light screenshots for `/messages`, `/notifications`, and `/void/explore`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 14 (Part 1 of 2): zero-CDN bell, minimalist Void social pages, inline post edit/delete, and `void.css` cleanup.
- Hardened inline edit (`feed-render.js`) and `util.js` URL linking against CodeQL `js/xss-through-dom`, using canonical server `PATCH` text and strict HTTP(S) validation.
- PR `#1684` merged as `277601f0686a6fd8e1e12569831473cedd15a695` from verified head `3eb2374d55c6ccac9fc5536564054dde8a10affb`. Production serves `277601f`.
