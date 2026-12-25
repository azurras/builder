# Spec: Void and site copy cleanup

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-10-spec-reviewer` (`37dc921ba7d183ebcbb39e828a1f33fd723bf9af8fd8ef6d38e294d91fd2dcb9`)
- **Revision:** `5f92da54ec12e7318c6434905ea046b07bf78bf1`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery10-copy-cleanup-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void, messaging, notifications, profile, and tool pages contain verbose, gimmicky copy (`signal`, `broadcast`, `transmitter`, `frequency`, `resonating`, `rail`), stacked kickers, and stale 24-hour Void text.

- `/void` opens with a tall hero block, redundant composer headings, and an empty `Preview appears as you type.` box.
- `/messages` shows a misleading `Encrypted by session` badge; `/notifications` shows a redundant `Live while open` badge; permanent `/p/{id}` posts show `Live`.
- `/` still describes Void as a temporary 24-hour feed, and WFL, Restaurant, and ZIP pages retain stray `signal` labels.

## Goals
- Replace verbose `signal` jargon, stacked kickers, and filler subtitles with plain, minimal labels across Void and related pages (`R-1`).
- Tighten `/void` top layout, hide the empty composer preview box, and remove misleading or redundant badges (`R-2`).
- Fix stale 24-hour Void copy on `/` and stray `signal` labels on WFL, Restaurant, and ZIP pages (`R-3`).
- Preserve `postExpirationEnabled` conditional hooks, JS/Java tests, and add a copy-hygiene regression test (`R-4`).

## Non-Goals
- Do not change Java API contracts, MongoDB schemas, `DomainCollectionManifest.DIGEST`, or CSP directives.
- Do not delete `postExpirationEnabled` branches in templates or `VoidExpirationEnabledViewControllerTest`.
- Do not edit `survive.css`, `survive.html`, `canes-box-tracker.html`, or `thebell.css`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `signal`, `broadcast`, `transmitter`, `frequency`, `resonates`/`resonating`, and `rail` jargon, stacked kickers, and filler subtitles from `void/index.html`, `void/explore.html`, `void/topic.html`, `post.html`, `post-vanished.html`, `messages.html`, `notifications.html`, `profile.html`, `user.html`, `home-feed.js`, `void-discovery.js`, `post.js`, `messages.js`, and `notifications.js`. Keep only `VoidExpirationEnabledViewControllerTest`-asserted expiration behavior and copy intact (so kickers such as `Still resonating` inside `th:if` sections are removed). |
| R-2 | Tighten `.site-hero-void:not(:has(.void-rules))` padding in `void.css`, move `#charCount` into `.feed-composer-actions`, and return `''` from `composerPreviewMarkup` when empty with `.composer-preview-shell:empty { display: none; }`. Start `#threadStatus` with `d-none` and reveal it in `post.js` only when `post.expiresOn` is set. Remove `Encrypted by session` and `Live while open` badges. |
| R-3 | Update `index.html` to remove stale 24-hour Void wording. Remove stray `signal` kickers and filler labels from `whatsforlunch.html`, `restaurant.html`, and `zip-coordinates.html`. |
| R-4 | Update `ViewControllerTest.java` and `composer-preview.test.js`. Add `website/src/test/js/void-copy-hygiene.test.js` rejecting exact banned user-facing phrases (such as `Send a signal`, `Explore the signal`, `Public signal map`, `Private signal`, `Signal rail`, `Signal log`, `Signal lost`, `Just transmitted`, `Other transmitters`, `Shared frequencies`, `Still resonating`, `Three signals`, `Restaurant signal`, `Location signal`, `Encrypted by session`, `Live while open`, `Preview appears as you type`) in the 13 templates named in `R-1`/`R-3` plus `home-feed.js`, `void-discovery.js`, `post.js`, `messages.js`, `notifications.js`, and `composer-preview.js`. Do not flag CSS classes or `AbortController` `.signal`. Keep `app.js` and `main.css` budgets, `a11y-markup.test.js`, `feature-stylesheets.test.js`, Checkstyle, `bootJar`, and 10 non-Music feature-map groups (`13/13`) green. Verify rendered pages and screenshots in Chrome with zero console, page, or CSS errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Void, Explore, Topic, Post, Post-404, Messages, Notifications, Profile, and User templates and JS use plain minimal copy with zero banned jargon phrases. `VoidExpirationEnabledViewControllerTest` passes unchanged. |
| AC-2 | R-2 | `/void` shows a compact header and composer with `#charCount` in `.feed-composer-actions`. `#composerPreview` is hidden when empty and appears while typing. Permanent `/p/{id}` hides `#threadStatus`. `/messages` and `/notifications` omit removed badges. |
| AC-3 | R-3 | `/` describes Void without 24-hour expiration text. `/wfl`, `/wfl/restaurants/{id}`, and `/zip-coordinates` contain no stray `signal` kickers or filler subtitles. |
| AC-4 | R-4 | `void-copy-hygiene.test.js`, `composer-preview.test.js`, `ViewControllerTest`, `:website:jsTest`, Checkstyle, `bootJar`, `13/13` feature-map cases, and Playwright checks pass with zero console, page, or CSS errors. Screenshots confirm clean spacing. |

## Verification
Run Gradle, JS, Java, Checkstyle, and build checks. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright copy/screenshot checks.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `void-copy-hygiene.test.js`, `ViewControllerTest`, `VoidExpirationEnabledViewControllerTest`, and Playwright text assertions. | PASS | `void-copy-hygiene.test.js` (including `thread-navigation.js`), `ViewControllerTest`, and `VoidExpirationEnabledViewControllerTest` passed. Playwright verified zero banned phrases across 11 rendered pages. |
| AC-2 | Run `composer-preview.test.js` and Playwright checks for empty/typed `#composerPreview`, `#charCount`, and removed badges. Inspect screenshots. | PASS | `composer-preview.test.js` passed (`''` when empty). Playwright verified `/void` composer and `/p/{id}` (`#threadStatus` hidden, guest `"Log in to reply."`, right-aligned `#replyBtn`). Screenshots including `post-clean-desktop.png` are clean. |
| AC-3 | Inspect `index.html`, `whatsforlunch.html`, `restaurant.html`, `zip-coordinates.html` and verify via Playwright and `void-copy-hygiene.test.js`. | PASS | All four templates passed `void-copy-hygiene.test.js`. Playwright checked `/`, `/wfl`, and `/zip-coordinates` with `violations=0`. |
| AC-4 | Run `:website:jsTest`, Checkstyle, `dev.christopherbell.view.*` tests, `bootJar`, and `13/13` feature-map cases with `0` leftover listeners. | PASS | Recorded `15/15` cases on `5f92da54`: Gradle `:website:jsTest`, Checkstyle, view tests, `bootJar`, feature map (`13/13`), and Playwright (`pages=11 violations=0 errors=0 css_failures=0`). Stop confirmed `0` leftover listeners. |

## Architecture

### Current Architecture
- Void, social, and tool templates render tall hero blocks, `signal`-themed kickers, redundant badges, and an always-visible empty preview box.

```mermaid
flowchart TD
    Templates["Void + Social + Tool templates"] --> Copy["Verbose signal jargon & kickers"]
    Composer["composer-preview.js"] --> Empty["Always-visible empty box"]
```

### New Architecture
- Templates and JS render concise, plain labels with compact headers and conditional expiration hooks intact.
- `composer-preview.js` emits `''` for empty drafts; `void.css` collapses empty preview containers.

```mermaid
flowchart TD
    Templates["Void + Social + Tool templates"] --> Clean["Minimal plain copy"]
    Composer["composer-preview.js"] --> Hidden["Empty container collapsed"]
    Guard["void-copy-hygiene.test.js"] --> Clean
```

#### Impact
- Removes visual clutter, misleading status pills, and stale copy with zero backend contract changes.

## Assumptions
- `VoidExpirationEnabledViewControllerTest` keeps testing `posts.expiration.enabled=true`, so expiration-gated strings remain untouched.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Removing elements that JS writes to breaks runtime updates; mitigate by keeping dynamic IDs (`#profileHeroMeta`, `#userHeroMeta`, `#threadStatus`, `#charCount`) and checking `profile.js` and `user-feed.js`.
- Tightening hero padding shifts spacing on `/void`; mitigate by inspecting desktop screenshots in Chrome.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 10: full Void, Messages, Notifications, Profile, User, Home, WFL, Restaurant, and ZIP copy cleanup.
- Combined code and evidence re-review (`Delivery 10 Combined Reviewer`) returned `ready` with zero blockers on `5f92da54ec12e7318c6434905ea046b07bf78bf1`.
- Spoke PR #1680 passed required CI, squash-merged at `5f92da54ec12e7318c6434905ea046b07bf78bf1` as `391811b15e4e774aaa3b5baf537f16b5bdf099dc`, and live production serves `391811b`.
