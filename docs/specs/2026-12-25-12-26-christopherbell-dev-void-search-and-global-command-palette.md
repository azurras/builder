# Spec: Void search and global command palette

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-5-spec-reviewer` (`63eea1dcb1ec4f5a1c4ce6311f9f07ae7b868cbeb76d2abf56d1d0dd9ab98211`)
- **Revision:** `ac632f26633632501ae7554c3a636449d5909731`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery5-search-palette-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Visitors cannot search Void posts directly or jump quickly across the site by keyboard.

- `dev.christopherbell.post.discovery` supports `new`, `fading`, `revived`, `topics`, and `people`, but has no search endpoint.
- `/void/explore` has no search box for finding posts, `#topics`, or `@accounts`.
- Site navigation has no global `Cmd/Ctrl + K` palette to jump to pages, switch themes, or open a DM.

## Goals
- Add a public, bounded, ReDoS-safe Void search API returning posts, topics, and active people (`R-1`).
- Add an inline search box and results section on `/void/explore` (`R-2`).
- Add a lazy-loaded global `Cmd/Ctrl + K` command palette triggered from keyboard or navbar (`R-3`).
- Style both features with `--cb-*` tokens while preserving `app.js` static import budget and `/survive` isolation (`R-4`).
- Verify behavior with Java/JS tests, Checkstyle, ArchUnit, 10 feature-map groups, and Chrome runtime checks (`R-5`).

## Non-Goals
- Do not add Elasticsearch, Atlas Search, external search services, or npm packages.
- Do not expose emails, roles, private messages, or suspended accounts in search results.
- Do not statically import `command-palette.js` from `app.js` or `nav.js`.
- Do not modify `survive.css`, `thebell.css`, `/survive`, or CSP directives.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `VoidSearchResult(query, posts, nextCursor, topics, people)` in `dev.christopherbell.post.discovery`. Add `searchPosts` and `searchTopics` to `VoidDiscoveryQueryPort` and `VoidDiscoveryQueryRepository` using `Pattern.quote` (case-insensitive, honoring `posts.expiration.enabled`, cursor-paged `1..24`). Add `VoidDiscoveryService.search(rawQuery, cursor, size)`: trim input, reject blank or `> 80` chars with `InvalidRequestException`, strip optional `#` for topics, and query `accounts.findByUsernameStartingWithIgnoreCaseAndStatusOrderByUsernameAsc` (`AccountStatus.ACTIVE`, max `6`) only when the trimmed prefix matches `^[A-Za-z0-9._-]{1,32}$`. Expose `GET /api/posts/2026-07-28/discovery/search?q=&cursor=&size=` on `VoidDiscoveryController` with `Cache-Control: no-store`. |
| R-2 | Add `API.posts.discovery.search(query, cursor, size)` in `static/js/lib/api.js`. Add `#voidExploreSearchForm`, `#voidExploreSearchInput`, `#voidExploreSearchClear`, and `#voidExploreSearchResults` on `templates/void/explore.html`. Wire live search in `static/js/void-discovery.js` with `AbortController`, DOM text nodes, people/topic chips, post cards, and cursor `Load more`. |
| R-3 | Create `static/js/components/command-palette.js` with `filterStaticCommands`, `buildLiveSearchItems`, and `openCommandPalette`. Never import it statically from `app.js` or `nav.js`. In `app.js`, add a global `Cmd/Ctrl + K` listener (skipped on `body.survive-page`) that dynamically imports `command-palette.js`. In `nav.js`, add a `.command-palette-trigger` button (omitted on `body.survive-page`) that dynamically opens it, and listen for `theme:changed` (cleaned up on disconnect) to sync the navbar toggle button and tone. Support page navigation, Dark/Light/System theme switching, and debounced (`200ms`, `>= 2` chars) live Void search with keyboard navigation (`ArrowDown`, `ArrowUp`, `Enter`, `Escape`) and focus restoration. |
| R-4 | Style `.command-palette-*`, `.command-palette-trigger`, and `.void-explore-search-*` using `--cb-*` tokens in `main.css` and `void-discovery.css` for crisp Dark and Light themes. Keep `app.js` static import graph within `86,434` raw bytes. Leave `survive.css`, `thebell.css`, and CSP directives unchanged. |
| R-5 | Add tests in `VoidDiscoveryServiceTest`, `VoidDiscoveryControllerTest`, `SecurityConfigTest`, and `website/src/test/js/command-palette.test.js`. Update any `VoidDiscoveryQueryPort` test fakes. Pass `node --check`, `.\gradlew.bat check bootJar`, Python unit tests, 10 available feature-map groups, and Playwright runtime checks with Dark and Light screenshots. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Anonymous `GET /api/posts/2026-07-28/discovery/search?q=hello` returns `200` with `Cache-Control: no-store`. Blank or `> 80`-char queries return `400`. `POST` is rejected. Regex metacharacters search safely as literals. Only `ACTIVE` accounts appear in `people`. |
| AC-2 | R-2 | Typing a query on `/void/explore` displays matching posts, topics, and active people rendered safely via DOM text nodes. Clearing hides results. |
| AC-3 | R-3 | `Ctrl/Cmd + K` and `.command-palette-trigger` open `#commandPaletteModal` on non-Survive pages. Selecting Light theme switches `data-theme="light"` and syncs `nav.js`. Searching a Void post shows it live and navigates to `/p/{id}`. `/survive` omits the trigger and ignores `Ctrl/Cmd + K`. |
| AC-4 | R-4 | `app-entry-budget.test.js` passes within `86,434` raw bytes. Dark and Light palette screenshots and `/void/explore` search screenshot show readable contrast. `survive.css`, `thebell.css`, and CSP stay unchanged. |
| AC-5 | R-5 | `node --check`, `.\gradlew.bat check bootJar`, Python unit tests, 10 available feature-map groups, and Playwright verification pass with zero console/CSP errors and `0` leftover listeners. |

## Verification
Run unit, slice, architecture, Checkstyle, and build suites. Run an isolated candidate session with disposable MongoDB `test`, 10 feature-map groups, and Playwright checks for search and command palette.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `VoidDiscoveryServiceTest`, `VoidDiscoveryControllerTest`, `MongoPostDiscoveryContractTest`, and `SecurityConfigTest`. Verify `200`/`400` and `no-store` headers on the candidate. | PASS | `VoidDiscoveryServiceTest`, `VoidDiscoveryControllerTest`, `MongoPostDiscoveryContractTest`, and `SecurityConfigTest` passed on `ac632f26633632501ae7554c3a636449d5909731`. Candidate returned `400` for blank `q`, `200` with `no-store` for `q=hello`, and `403` for `POST`. |
| AC-2 | Verify `/void/explore` search displays matching post, `#topic`, and `@author` and clears cleanly in Chrome. | PASS | Playwright case #14 confirmed `/void/explore` search returned the matching post, `#topic`, and `@author` via DOM text nodes and cleared cleanly. |
| AC-3 | Run `command-palette.test.js`. Verify `Ctrl+K` open, Light theme switch sync, live post search navigation to `/p/{id}`, and `/survive` isolation in Chrome. | PASS | `command-palette.test.js` passed (`3/3`). Playwright case #14 confirmed `Ctrl+K` opened the palette, live search navigated to `/p/{id}`, Light theme synced `.theme-toggle-btn`, and `/survive` omitted the trigger and ignored `Ctrl+K`. |
| AC-4 | Run `app-entry-budget.test.js`. Inspect Dark and Light screenshots. Confirm `git diff` leaves `survive.css`, `thebell.css`, and CSP unchanged. | PASS | `app-entry-budget.test.js` passed (`2/2`, within `86,434` bytes). Visually inspected `explore-search.png`, `palette-dark-search.png`, and `palette-light.png`. `git diff origin/main..HEAD` shows zero changes to `survive.css`, `thebell.css`, or CSP. |
| AC-5 | Run `node --check`, `.\gradlew.bat check bootJar`, Python unit tests, and 10 available feature-map groups. Confirm `0` leftover listeners. | PASS | `node --check`, Gradle checks (tests, Checkstyle, ArchUnit, `bootJar`), Python tests (`6/6`), and `15/15` runtime cases passed. `/music` stayed excluded because `-MusicMediaToolsRoot` is unavailable on this host. `Stop-Candidate.ps1` confirmed `0` leftover listeners. |

## Architecture

### Current Architecture
- `VoidDiscoveryController` serves fixed discovery slices with no text search.
- `app.js` and `nav.js` have no global keyboard palette.

```mermaid
flowchart TD
    ExploreJS["void-discovery.js"] --> DiscCtrl["VoidDiscoveryController"]
    DiscCtrl --> DiscSvc["VoidDiscoveryService"]
```

### New Architecture
- `VoidDiscoveryController` adds `GET /search` backed by bounded literal-pattern queries and active-account lookup.
- `command-palette.js` loads dynamically from `app.js` (`Cmd/Ctrl + K`) and `nav.js` (trigger button) with zero static bundle impact.

```mermaid
flowchart TD
    AppJS["app.js (Cmd/Ctrl+K)"] -.->|"dynamic import"| Palette["command-palette.js"]
    NavJS["nav.js (.command-palette-trigger)"] -.->|"dynamic import"| Palette
    Palette --> SearchAPI["GET /api/posts/2026-07-28/discovery/search"]
    ExploreJS["void-discovery.js (search box)"] --> SearchAPI
    SearchAPI --> DiscSvc["VoidDiscoveryService.search"]
    DiscSvc --> Repo["VoidDiscoveryQueryRepository + AccountRepository"]
```

#### Impact
- Instant keyboard navigation, theme switching, and full Void search across posts, topics, and active people.
- Zero database schema changes, zero `app.js` static bundle growth, and zero ArchUnit regressions.

## Assumptions
- Literal `Pattern.quote` case-insensitive regex suffices for the current single-node Void dataset size.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Unescaped search text in MongoDB regex can cause ReDoS; mitigate with `Pattern.quote` and an 80-character limit.
- Unescaped post or handle text in the palette DOM can introduce XSS; mitigate by building all result nodes with `textContent`.
- Static imports of `command-palette.js` would grow `app.js` bundle size; mitigate with dynamic `import()` verified by `app-entry-budget.test.js`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 5 (item #2 of 6 requested upgrades: Void search and global `Cmd/Ctrl + K` command palette).
- Pre-edit spec review (`Delivery 5 Spec Reviewer`) returned `ready` with zero blockers.
- Combined code and evidence review (`Delivery 5 Combined Reviewer`) returned `ready` with zero blockers. Non-blocking notes: optional future hardening of `isSafeInternalHref` for `/\`, clearing Explore containers on non-abort error, and extracting the `$lookup` helper in `VoidDiscoveryQueryRepository`.
- Spoke PR #1675 merged via squash as `3333afd652a0de7ca0cf1fd4641205989838f279`. Live production confirmed serving `3333afd`.
