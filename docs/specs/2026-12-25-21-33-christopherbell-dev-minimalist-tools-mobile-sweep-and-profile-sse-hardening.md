# Spec: Minimalist tools, mobile sweep, and profile/SSE hardening

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-15-spec-reviewer` (`bbe34c015e58102be3bcd92bb55103b401f45f5754e425c7228df198d4ac3fde`)
- **Revision:** `58563d8b6976107407fd767a47503f8dd65b8204`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery15-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
`/wfl` and `/canes-box-tracker` still use boxed headers and larger headings than the rest of the minimalist site. `/profile` lacks pagination on `Saved` posts and uses a fail-open `canDelete` guard. `AccountProfileService` checks raw website length before ASCII encoding. `NotificationStreamService` rejects rapid navigation with HTTP `503` before probing closed SSE slots.

- `/canes-box-tracker` and `/zip-coordinates` wrap titles in bordered hero cards with oversized index numbers.
- `main.css` keeps unused `.fa-2`/`.fa-3` rules and a `box-shadow` in `@keyframes postInserted`; `SecurityConfig` still allowlists `maxcdn.bootstrapcdn.com`.
- Phone-width (`390×844`) layouts across core routes need verified zero horizontal overflow.

## Goals
- Apply the flat minimalist aesthetic to `/wfl`, `/canes-box-tracker`, and `/zip-coordinates` (`R-1`).
- Harden `profile.js`, `AccountProfileService`, `NotificationStreamService`, `SecurityConfig` CSP, `main.css`, and `void.css` (`R-2`).
- Verify zero horizontal overflow and clean spacing at `390×844` across all 7 main routes (`R-3`).
- Cover changes with Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and desktop/mobile Playwright proof (`R-4`).

## Non-Goals
- Do not change backend tool APIs or MongoDB schemas.
- Do not edit `survive.*` or `thebell.css`.
- Do not add external CDNs, npm packages, or inline scripts.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | In `static/css/whats-for-lunch.css`, tighten `.lunch-void-shell` padding, `.lunch-void-hero` margin, `.lunch-void-hero h1` (`1.5rem`, `800`), and `.lunch-void-console` padding. In `static/css/tools.css`, remove boxed borders and backgrounds from `.canes-box-hero` and `.zip-coordinate-hero`. Set hero `h1` to `1.5rem`, `800`. Scale `.canes-box-index-number` to `clamp(1.75rem, 4vw, 2.5rem)`. Keep `.canes-box-index-grid` single-column at `max-width: 720px`. |
| R-2 | In `templates/profile.html`, `static/js/profile.js`, and `static/css/profile.css`, tighten `canDelete` to `Boolean(currentAccount?.id) && post.accountId === currentAccount.id`. Add cursor-based `#profileLoadMoreBtn` (`type="button"`) pagination on `Saved` and wire `onBookmarkChange` removal. In `AccountProfileService.java`, validate `uri.toASCIIString().length() <= MAX_WEBSITE_LENGTH`. In `NotificationStreamService.java`, probe and evict dead emitters outside `lock` when capacity is reached before returning empty. In `SecurityConfig.java`, remove `https://maxcdn.bootstrapcdn.com` from CSP. In `main.css`, drop `.fa-2`/`.fa-3` and replace `box-shadow` in `@keyframes postInserted` with opacity and `translateY`. Soften dark RGBA overlay shadows in `void.css`. |
| R-3 | Audit `/`, `/void`, `/p/{id}`, `/profile`, `/messages`, `/wfl`, and `/canes-box-tracker` at `390×844` in dark and light modes. Keep `document.documentElement.scrollWidth <= window.innerWidth + 1` on every route. Fix any clipping, wrapping, or overflow in feature CSS without regressing desktop layouts. |
| R-4 | Add unit tests in `AccountProfileServiceTest.java` (encoded URL length) and `NotificationStreamServiceTest.java` (dead-emitter pruning on `subscribe`). Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks covering desktop `/wfl`/`/canes-box-tracker`, `/profile` `Saved` pagination, 8-route single-user navigation with `0` `503`s, CSP header without `maxcdn.bootstrapcdn.com`, and `390×844` zero-overflow screenshots. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `/wfl` and `/canes-box-tracker` render flat minimalist headers matching Void and `/` in dark and light modes. `/canes-box-tracker` keeps mobile single-column stacking at `max-width: 720px`. |
| AC-2 | R-2 | `profile.js` fails closed on `canDelete` and paginates `Saved` via `#profileLoadMoreBtn`. `AccountProfileService` rejects URLs whose ASCII encoding exceeds `200` chars. `NotificationStreamService` evicts dead slots on `subscribe` so 8-route navigation hits `0` `503`s. CSP omits `maxcdn.bootstrapcdn.com`. `main.css` drops `.fa-2`/`.fa-3` and `postInserted` shadow. |
| AC-3 | R-3 | All 7 core routes (`/`, `/void`, `/p/{id}`, `/profile`, `/messages`, `/wfl`, `/canes-box-tracker`) have `scrollWidth <= innerWidth + 1` at `390×844` and render cleanly in mobile screenshots. |
| AC-4 | R-4 | Updated Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright checks pass with `0` console/page/CSS errors and `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases). Run desktop and `390×844` mobile Playwright checks across all 7 routes.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect desktop dark and light screenshots for `/wfl` and `/canes-box-tracker`, and run `a11y-markup.test.js`. | PASS | Desktop dark and light screenshots show flat headers. `:website:jsTest` passed `550/550` tests including `a11y-markup.test.js`. |
| AC-2 | Run `AccountProfileServiceTest`, `NotificationStreamServiceTest`, `:website:jsTest`, CSP header check, `/profile` `Saved` check, and 8-route single-user Playwright check with `0` `503`s. | PASS | `AccountProfileServiceTest`, `NotificationStreamServiceTest` (`3/3`), and `:website:jsTest` passed. Playwright verified no `maxcdn.bootstrapcdn.com` CSP entry, `Saved` tab state, and `0` `503`s across 8+ routes. |
| AC-3 | Run `390×844` Playwright overflow assertions and inspect mobile screenshots across all 7 routes. | PASS | All 7 routes passed `scrollWidth <= innerWidth + 1` at `390×844`. Screenshots show inline top-right post menus without clipping. |
| AC-4 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright with `0` leftover listeners. | PASS | Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exited `0`. Feature map passed `13/13`, Playwright passed with `0` errors, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- `/wfl` and `/canes-box-tracker` use larger titles and boxed hero cards.
- `profile.js` fetches only the first 20 `Saved` posts and allows `canDelete` if `currentAccount?.id` is missing.
- `NotificationStreamService.subscribe()` returns empty immediately when `accountSlots.size() >= maxPerAccount`.
- `AccountProfileService.normalizeWebsite` checks length before `uri.toASCIIString()`.
- `SecurityConfig` CSP allowlists `maxcdn.bootstrapcdn.com` after Font Awesome removal.

```mermaid
flowchart TD
    Tools["/wfl & /canes-box-tracker"] --> Boxed["Boxed headers, larger type"]
    Profile["profile.js"] --> SavedCap["20-item Saved cap, fail-open canDelete"]
    SSE["NotificationStreamService"] --> Stale["503 on stale slots"]
```

### New Architecture
- `/wfl`, `/canes-box-tracker`, and `/zip-coordinates` share flat borderless `1.5rem` headers and clean `390px` stacking.
- `profile.js` fails closed on `canDelete` and paginates `Saved` via `#profileLoadMoreBtn`.
- `NotificationStreamService` probes and evicts dead emitters outside `lock` before returning empty.
- `AccountProfileService` bounds encoded ASCII URL length, and `SecurityConfig` drops the unused CDN host.

```mermaid
flowchart TD
    Tools["/wfl & /canes-box-tracker"] --> Flat["Flat 1.5rem headers, 390px safe"]
    Profile["profile.js"] --> Paged["Fail-closed canDelete, Saved Load more"]
    SSE["NotificationStreamService"] --> Prune["Probe & evict dead slots"]
```

#### Impact
- Completes the site-wide minimalist polish, eliminates rapid-navigation SSE `503`s, removes the last external font/style CDN allowlist, and hardens profile URL validation and pagination.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Probing SSE emitters while holding `lock` risks deadlocks or thread stalls; mitigate by snapshotting slots and probing strictly outside `synchronized (lock)`.
- Removing `maxcdn.bootstrapcdn.com` from CSP breaks any hidden CDN style or font; mitigate by running Playwright across all core routes with `0` console errors.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 15 (Part 2 of 2): minimalist `/wfl` and `/canes-box-tracker`, mobile `390×844` sweep, profile/SSE/URL hardening, and CSP/CSS polish.
- Verification fix in `NotificationStreamService.java`: loopback send buffers can mask closed tabs during probing. After probing, full same-account capacity evicts the oldest same-account slot (`FIFO`). Global capacity still rejects other accounts.
- Verification fix in `void.css`: kept `.post-header` as a horizontal row at `max-width: 768px` so the menu button stays top-right on mobile.
- Verified candidate `58563d8b6976107407fd767a47503f8dd65b8204` with report `.git/builder-evidence/2026-12-25-21-52-christopherbell-dev-minimalist-tools-mobile-sweep-and-profile-sse-hardening.md`.
- Independent combined review returned `ready` with `0` blockers (`Delivery 15 Combined Reviewer`).
- PR #1685 (`https://github.com/azurras/christopherbell.dev/pull/1685`) passed required CI and merged as `28e88d940002101d8569771ed4f23ce0bc991101`. Production serves `28e88d9`.
