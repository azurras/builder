# Spec: Deep Void search, discovery rail, shortcuts, and Quiet harmonization

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-2a564340` (`5c794be8720a509a9b24c5ec9ebfce67f754e3ff949a75703c396da601bc8c30`)
- **Revision:** `55701642dc6365d1667821d27c85743d110901f3`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\void-deep-upgrade\deep-void-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void users currently leave `/void` to search posts or browse active topics and people, and secondary Void surfaces still use legacy styles.

- `/void` has no inline post or `@handle` search input in its left rail, so visitors must navigate to `/void/explore`.
- `/void` does not surface active topics or people suggestions in its left rail.
- Keyboard shortcuts in `feed-shortcuts.js` use `b` instead of `s`, lack `Enter` thread navigation and `/` search focus, and omit an indicator accent.
- `post.js` never passes `onStateChange` to `connectEventStream`, so `#threadStatus` stays hidden during reconnects or offline states.
- `void-discovery.css` still contains legacy teal (`#4fd1c5`, `#0f766e`) and hardcoded dark fallback colors that conflict with the Quiet Japanese theme.

## Goals
- Add debounced inline search for posts, topics, and `@handles` inside `/void` with URL `?q=` sync (`R-1`).
- Add a quiet, collapsible Topics and People rail inside `/void` that hides automatically when empty (`R-2`).
- Upgrade Void keyboard shortcuts (`j`, `k`, `l`, `s`, `r`, `Enter`, `/`, `n`, `Escape`, `?`) with a terracotta accent indicator (`R-3`).
- Provide accessible SSE live, reconnecting, and offline status pills on `/void` and `/p/{id}` (`R-4`).
- Harmonize `/p/{id}`, `/void/explore`, and `/void/topic/{topic}` visually with the Quiet Japanese palette in dark and light themes (`R-5`).
- Keep changes strictly inside owned files and verify with targeted tests and incremental Gradle (`R-6`).

## Non-Goals
- No Void image uploads or avatar uploads.
- No changes to `DomainCollectionManifest.java`, database migrations (`V001`..`V015`), or `static/js/lib/api.js`.
- No changes to `main.css`, `quiet.css`, `void-discovery.js`, `ZipCoordinateLookup`, What's For Lunch, Survive, Canes Box Index, or Back Office.
- No backend Java API changes; reuse existing `API.posts.discovery.search`, `topics`, and `people`.
- No PR merge or worktree removal by this project manager.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `/void` left rail provides `#voidSearchInput` (`aria-label="Search posts and people"`) and `#voidSearchClear` wired to `API.posts.discovery.search`. Search debounces input, cancels stale requests, syncs `?q=`, renders `@handles`, topics, and posts, paginates, shows an empty state, and restores the active tab on Clear or `Escape`. |
| R-2 | `/void` left rail renders Topics (`/void/topic/{canonical}`) and People (`/u/{handle}`) via safe DOM text nodes. It collapses on mobile viewports and hides silently when empty or unavailable. |
| R-3 | `feed-shortcuts.js` handles `j`, `k`, `l`, `s`, `b`, `r`, `Enter`, `/`, `n`, `Escape`, and `?`. It shows a terracotta accent, renders a Quiet modal, and ignores editable inputs, modifiers, and open command palette. |
| R-4 | `#feedStreamStatus` and `#threadStatus` show accessible (`role="status"`, `aria-live="polite"`) live, reconnecting, and offline states. `connectEventStream` plus browser `online`/`offline` events drive both pills locally without hiding status during summary renders. |
| R-5 | `/void`, `/p/{id}`, `/void/explore`, and `/void/topic/{topic}` use Quiet Japanese typography, hairline borders, and `--cb-*` tokens. Both themes render cleanly at `1440×900` and `390×844` with zero overflow. `void-discovery.css` removes legacy teal and blue colors. |
| R-6 | Changes stay strictly inside the owned files listed in Implementation Notes. `DomainCollectionManifest.java`, migrations, `lib/api.js`, and non-Void features remain unchanged. Node, JUnit, and Gradle checks pass on the committed SHA. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `#voidSearchInput` exposes `aria-label="Search posts and people"`, updates `?q=`, and calls `API.posts.discovery.search`. Inline results render `@handles`, topics, and posts with Load More and a calm empty state. Reloading `?q=` works, and Clear or `Escape` restores the active tab. |
| AC-2 | R-2 | `/void` rail fetches `API.posts.discovery.topics` and `API.posts.discovery.people` and renders safe text links. Empty or failed sections hide silently. The rail stays collapsed on `390×844` mobile viewports. |
| AC-3 | R-3 | `j`/`k` selects posts with a terracotta left accent. `l` likes, `s`/`b` saves, `r` replies, `/` focuses search, `n` focuses composer, and `?` toggles the Quiet modal. `Enter` opens `/p/{id}` outside links and buttons. `Escape` closes the modal or clears search. Inputs and modifiers ignore shortcuts. |
| AC-4 | R-4 | `#feedStreamStatus` and `#threadStatus` expose `role="status"` and `aria-live="polite"`. Both pills update accurately for `connected`, `reconnecting`, `offline`, `evicted`, `unavailable`, and `closed` states without layout shift. `post.js` never overwrites stream status during summary renders. |
| AC-5 | R-5 | `void-discovery.css` contains zero legacy teal or hardcoded dark fallbacks. Screenshots of `/void`, `/p/{id}`, `/void/explore`, and `/void/topic/{topic}` look clean in dark and light themes at `1440×900` and `390×844`. Console errors, server errors, and horizontal overflow stay at zero. |
| AC-6 | R-6 | `git diff --stat` lists only owned files from Implementation Notes. `DomainCollectionManifest.java`, migrations, `lib/api.js`, and non-Void areas stay untouched. `node --check` and incremental Gradle `:website:check :website:bootBuildInfo :website:bootJar` pass on the committed SHA. |

## Verification
Run unit tests during iteration. Then run incremental Gradle and isolated Playwright checks on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Node unit tests for search helpers plus Playwright live search, `?q=` reload, empty state, and `Escape` restore on isolated MongoDB `test`. | PASS | `normalizeSearchQuery` and `buildVoidSearchUrl` pass in `home-feed-filter-aria.test.js`. Playwright on `55701642dc6365d1667821d27c85743d110901f3` verified `aria-label="Search posts and people"`, `?q=alpha` sync, `@candidate-admin` link, cold `?q=alpha` reload, empty state `No matches yet.`, and `Escape` restore. |
| AC-2 | Node unit tests plus Playwright check of desktop rail and collapsed mobile `390×844` rail with populated and empty states. | PASS | Playwright verified empty `#voidDiscoveryRail` stays hidden before posts exist, desktop rail opens showing `#quietvoid`, mobile `390×844` rail stays collapsed by default, and anonymous view displays `#quietvoid` and `@candidate-admin` safely via `textContent`. |
| AC-3 | Expanded `feed-shortcuts.test.js` covering all keys and guards plus Playwright `j`, `l`, `s`, `/`, `?`, and `Escape` checks. | PASS | `feed-shortcuts.test.js` passes all 5 tests covering `j`/`k`/`l`/`s`/`b`/`r`/`Enter`/`/`/`n`/`?`/`Escape` and input/modifier guards. Playwright verified `/`, `j`, `l`, `s`, `?` Quiet modal, `Escape`, `n` input guard, and `Enter` opening `/p/{id}`. |
| AC-4 | Node unit tests for stream status formatting plus Playwright verification of `role="status"`, `aria-live="polite"`, and live/reconnecting pill states. | PASS | `formatStreamStatus` and `formatThreadStreamStatus` pass all 7 states. Playwright confirmed `role="status"` and `aria-live="polite"`, `Live` pill, and `offline`/`online` event transitions on both `#feedStreamStatus` and `#threadStatus`. |
| AC-5 | Regex check on `void-discovery.css` for banned colors plus dark and light screenshots at `1440×900` and `390×844` inspected via `read_file`. | PASS | `void-discovery.css` passes banned legacy color regex. Explore search submit uses terracotta `rgb(169, 62, 39)`. All 14 dark/light `1440×900` and `390×844` screenshots inspected via `read_file` show zero overflow and zero console/page/server/API errors. |
| AC-6 | `git diff --stat` check, `node --check`, incremental `./ops/local/Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar`, and `Stop-Candidate.ps1` teardown check. | PASS | `git diff --name-only origin/main..HEAD` lists 10 owned files only. `node --check`, 78/78 JS tests, incremental Gradle `:website:check :website:bootBuildInfo :website:bootJar`, and `Stop-Candidate.ps1` teardown (`0` listeners on ports `61635`/`61634`) passed on `55701642dc6365d1667821d27c85743d110901f3`. |

## Architecture

### Current Architecture
- `/void` (`void/index.html` + `home-feed.js`) renders the feed segment tabs and infinite post stream without search or discovery rail panels.
- `feed-shortcuts.js` handles `j`, `k`, `l`, `b`, `r`, `n`, `?`, and `Escape` with an outline indicator.
- `/p/{id}` (`post.html` + `post.js`) opens SSE via `connectEventStream` without wiring `onStateChange` to `#threadStatus`.
- `/void/explore` and `/void/topic/{topic}` use `void-discovery.js` and `void-discovery.css`, which still carries legacy teal and hardcoded dark fallbacks.

```mermaid
flowchart TD
    VoidPage["/void index.html + home-feed.js"] --> FeedApi["API.posts.feedPage / stream"]
    VoidPage --> OldShortcuts["feed-shortcuts.js (j/k/l/b/r/n/?/Esc)"]
    PostPage["/p/{id} post.html + post.js"] --> StreamNoState["connectEventStream (no onStateChange)"]
    ExplorePage["/void/explore + /void/topic"] --> LegacyCss["void-discovery.css (legacy teal fallbacks)"]
    ExplorePage --> DiscoveryApi["API.posts.discovery.*"]
```

### New Architecture
- `/void` left rail adds `#voidSearchInput` / `#voidSearchClear` and a collapsible `<details>` discovery block for Topics and People.
- `home-feed.js` owns debounced, abort-cancellable search state synchronized with `?q=`, renders matching `@handles`, topics, and posts via DOM text nodes, and formats `#feedStreamStatus` locally.
- `feed-shortcuts.js` adds `s` (keeping `b` alias), `Enter` thread navigation, `/` search focus, optional `onEscape` callback for clearing search, and a Quiet terracotta selection accent.
- `post.js` passes `onStateChange` to `connectEventStream` and formats `#threadStatus` locally with `role="status"` and `aria-live="polite"`.
- `void.css` and `void-discovery.css` use only Quiet `--cb-*` tokens, `--quiet-serif` headings, and hairline rules across dark and light modes.

```mermaid
flowchart TD
    VoidPage["/void index.html + home-feed.js"] --> SearchCtrl["Debounced Search (?q= + AbortController)"]
    SearchCtrl --> DiscoveryApi["API.posts.discovery.search / topics / people"]
    VoidPage --> RailDiscovery["Collapsible Quiet Topics & People Rail"]
    RailDiscovery --> DiscoveryApi
    VoidPage --> NewShortcuts["feed-shortcuts.js (j/k/l/s/r/Enter///n/?/Esc)"]
    VoidPage --> StreamUi["Quiet Stream Status Pill (role=status)"]
    PostPage["/p/{id} post.html + post.js"] --> StreamUi
    ExplorePage["/void/explore + /void/topic"] --> QuietCss["void-discovery.css (Quiet --cb-* tokens)"]
```

#### Impact
- Users search posts, topics, and people directly inside `/void` and share links via `?q=`.
- Keyboard users gain complete feed navigation, save (`s`), search focus (`/`), thread open (`Enter`), and a Quiet help modal (`?`).
- SSE reconnect and offline states are visible and accessible on both `/void` and `/p/{id}`.
- Zero backend, schema, migration, or `lib/api.js` changes keep risk minimal and strictly isolated.

## Assumptions
- The worktree starts from `origin/main` commit `4e3d6e94d8d692b4be9578de5a80a13fa1f9bc7f` on branch `work/void-deep-upgrade`.
- `API.posts.discovery.search`, `API.posts.discovery.topics`, and `API.posts.discovery.people` already exist and return expected shapes.
- The shared Playwright venv at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` is pre-warmed.
- Local candidate runtime uses isolated MongoDB `test` on a slot-owned loopback port (`18004`) via `ops/local/Start-Candidate.ps1`.

## Risks
- Stale search responses can overwrite newer queries or restored feed tabs. Mitigate with `AbortController`, a generation counter, and search cancellation on tab switch or clear.
- Untrusted usernames, topics, or post text in DOM insertion risk XSS. Mitigate by using `textContent` for handles and topics and `createFeedItem` for posts.
- `Enter` shortcut can hijack buttons or links. Mitigate by ignoring `Enter` inside interactive elements or when no post is selected.
- `void-discovery.css` theme changes can cause low contrast or mobile overflow. Mitigate by inspecting dark and light screenshots at `1440×900` and `390×844` via `read_file`.
- Existing tests reject missing button `type` attributes or banned phrases. Mitigate by setting `type="button"` on every button and running `:website:jsTest`.
- Note on file ownership: `void-explore.js` and `void-topic.js` do not exist; `void-discovery.js` serves both pages and stays unmodified.

## Definition of Done
- [x] Inline live search (`#voidSearchInput`, `?q=`, Load More, Escape/Clear restore, calm empty state) works on `/void`.
- [x] Quiet Topics and People rail renders on `/void`, hides when empty, and collapses cleanly on mobile.
- [x] Keyboard shortcuts (`j`, `k`, `l`, `s`/`b`, `r`, `Enter`, `/`, `n`, `Escape`, `?`) and Quiet modal work with proper input guards.
- [x] Accessible SSE status pills (`#feedStreamStatus`, `#threadStatus`) report live, reconnecting, and offline states.
- [x] `void-discovery.css` removes all legacy teal/blue fallbacks and harmonizes `/p/{id}`, `/void/explore`, and `/void/topic/{topic}` in dark and light modes.
- [x] All acceptance criteria pass verification on the committed candidate SHA with screenshots inspected via `read_file`.
- [x] Clean `Stop-Candidate.ps1` teardown confirms zero leftover listeners.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Preflight passes against the staged spec and PR is opened on `work/void-deep-upgrade` without merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev`.
- Non-negotiable invariants confirmed: no `DomainCollectionManifest.java` or migration edits, no Void image or avatar uploads, preserve `ZipCoordinateLookup`, What's For Lunch, Survive, Canes Box Index, and Back Office.
- Owned files: `website/src/main/java/dev/christopherbell/post/discovery/**`, `website/src/main/resources/templates/void/index.html`, `post.html`, `void/explore.html`, `void/topic.html`, `website/src/main/resources/static/css/void.css`, `void-discovery.css`, `website/src/main/resources/static/js/home-feed.js`, `post.js`, `lib/feed-shortcuts.js`, `lib/feed-render.js`, `website/src/test/js/feed-render-lifespan.test.js`, `feed-shortcuts.test.js`, `home-feed-filter-aria.test.js`, `composer-drafts.test.js`, and `website/src/test/java/dev/christopherbell/post/discovery/**`.
- Excluded files: `DomainCollectionManifest.java`, migrations, `lib/api.js`, `main.css`, `quiet.css`, and `void-discovery.js`.
- `post.js` keeps its own local `formatStreamStatus` helper and never imports `home-feed.js`.
- `#voidSearchInput` handles `Escape` directly when focused; `feed-shortcuts.js` invokes `onEscape` when focus is outside inputs.
- Step 5 combined review (`independent-reviewer-2a564340`): `ready`, `0` blockers on SHA `55701642dc6365d1667821d27c85743d110901f3`.
- PR opened (not merged): `https://github.com/azurras/christopherbell.dev/pull/1700` (head `55701642dc6365d1667821d27c85743d110901f3`).
- Reviewer `2a564340-5683-4aed-a84f-dc9f1ac06b84`: `ready`, `0` blockers.
- PR #1700 (`https://github.com/azurras/christopherbell.dev/pull/1700`) merged verified head `55701642dc6365d1667821d27c85743d110901f3` as `bc1f0304e3e9490aaab3bdd0aaf245f304e03063`. Production readback confirmed revision `bc1f030`.
