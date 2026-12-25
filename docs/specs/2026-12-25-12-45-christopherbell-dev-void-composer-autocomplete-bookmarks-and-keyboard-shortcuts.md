# Spec: Void composer autocomplete, bookmarks, and feed keyboard shortcuts

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-6-spec-reviewer` (`8bf37764558d6842f6efe936f4ae59cc79e1fbe2997e836e6c7af9999a9a44ec`)
- **Revision:** `54294a2ee508586f805dba4ed7a0fdf7fb1cae26`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery6-composer-bookmarks-shortcuts-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void users cannot autocomplete `@mentions` or `#topics`, save posts across sessions, or triage the feed by keyboard.

- `static/js/lib/composer.js` has no live `@mention` or `#topic` suggestion popover.
- `dev.christopherbell.post` has no bookmark API, and adding a new MongoDB kind would alter `DomainCollectionManifest.DIGEST` and block production startup.
- `static/js/home-feed.js` has no `j`/`k`/`l`/`b`/`r`/`n`/`?` keyboard navigation or shortcut help dialog.

## Goals
- Expose published `account.api` ports and store bounded per-account bookmarks without changing `DomainCollectionManifest.DIGEST` (`R-1`).
- Add authenticated Void bookmark endpoints and `bookmarked` state on `PostFeedItem` (`R-2`).
- Add `@mention` and `#topic` autocomplete to the Void composer (`R-3`).
- Add bookmark toggle buttons and a `Saved` feed tab (`R-4`).
- Add Void feed keyboard shortcuts and a shortcut help modal (`R-5`).
- Style new UI with `--cb-*` tokens and pass all tests, ArchUnit, catalog, Checkstyle, and runtime checks (`R-6`).

## Non-Goals
- Do not add a new kind to `DomainCollectionManifest` or change `DomainCollectionManifest.DIGEST`.
- Do not modify `survive.css`, `thebell.css`, `/survive`, or CSP directives.
- Do not add npm packages, frameworks, or static imports of new modules into `app.js`.
- Do not expose another user's `bookmarkedPostIds` in account or public API payloads.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `@JsonIgnore private List<String> bookmarkedPostIds;` to `Account` and ignore it in `AccountMapper.toAccountEntity`. Add published interfaces `CurrentAccountPort`, `AccountBookmarkPort`, and `AccountUsernameLookupPort` under `dev.christopherbell.account.api`. Implement `CurrentAccountPort` on `PermissionService`. Implement `AccountBookmarkPort` and `AccountUsernameLookupPort` in `dev.christopherbell.account.bookmark.MongoAccountBookmarkStore` using `DomainMongoOperationsFactory.forType(Account.class)` with newest-first deduplicated IDs capped at `200`, updated via `mongo.updateFirst` and `Update.set`. |
| R-2 | Add `PostBookmarkService` and `PostBookmarkController` under `dev.christopherbell.post.bookmark` using only `dev.christopherbell.account.api` cross-area ports. Expose `PUT /api/posts/2026-07-29/{postId}/bookmark` (`200`), `DELETE /api/posts/2026-07-29/{postId}/bookmark` (`200`), and `GET /api/posts/2026-07-29/bookmarks?cursor=&size=` (`200`, `Cache-Control: no-store`, size `1..50`). Guard all three with `@PreAuthorize("@permissionService.hasAuthority('USER')")` and keep them out of `PUBLIC_URLS`. Add `Boolean bookmarked` to `PostFeedItem` and populate it in `PostFeedItemAssembler` (defaulting to `false` when signed out or using test compat constructors). |
| R-3 | Create `static/js/lib/composer-autocomplete.js` exporting pure `extractActiveTrigger(text, cursorPos)` and `applyAutocompleteSuggestion(text, trigger, value)`, plus `attachComposerAutocomplete(textarea, { fetchSuggestions })`. Query `API.posts.discovery.search` with `180ms` debounce, `AbortController`, `textContent` rendering, and `ArrowDown`/`ArrowUp`/`Enter`/`Tab`/`Escape` handling. Attach it in `static/js/lib/composer.js` and clean it up in `destroy()`. |
| R-4 | Add `bookmark(id)`, `unbookmark(id)`, and `bookmarks(cursor, size)` to `API.posts` in `static/js/lib/api.js`, and `onBookmark` to `makeRendererContext` in `static/js/lib/feed-context.js`. Add `.post-bookmark-btn` (`aria-pressed`, optimistic update with rollback, guest redirect) in `static/js/lib/feed-render.js`. Add a `Saved` filter button (`data-filter="saved"`) on `templates/void/index.html` and wire it in `static/js/home-feed.js` to load `API.posts.bookmarks`, remove unbookmarked items immediately from the `Saved` view, and show `No saved posts yet.` when empty. |
| R-5 | Create `static/js/lib/feed-shortcuts.js` exporting `shouldIgnoreShortcutEvent(event)` and `attachFeedShortcuts({ listSelector, composerSelector })`. Ignore events in form inputs, `isContentEditable`, modifier combos (`ctrl`/`meta`/`alt`), or while `#commandPaletteModal` is open. Support `j`/`k` selection with `.is-kbd-selected`, `l` like, `b` bookmark, `r` reply, `n` focus `#postText`, `?` toggle `#feedShortcutsModal`, and `Escape` close/clear. Wire it in `static/js/home-feed.js`. |
| R-6 | Style `.composer-autocomplete-*`, `.post-bookmark-btn`, `.post-item.is-kbd-selected`, and `.shortcuts-modal-*` using `--cb-*` tokens in `main.css` for Dark and Light themes. Keep `app.js` static import graph within `86,434` bytes, `DomainCollectionManifest.DIGEST` unchanged, and `survive.css`, `thebell.css`, and CSP untouched. Pass Java/JS tests, Checkstyle, ArchUnit, `MongoCollectionCatalogTest`, `bootJar`, 10 feature-map groups, and Playwright runtime verification. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `Account.bookmarkedPostIds` is `@JsonIgnore` and ignored by `AccountMapper`. `MongoCollectionCatalogTest` and `V015RequireDomainCollectionSchemaTest` pass with unchanged `DomainCollectionManifest.DIGEST`. `ModularMonolithArchitectureTest` passes with zero new violations. |
| AC-2 | R-2 | Anonymous `GET /api/posts/2026-07-29/bookmarks` and `PUT/DELETE /{postId}/bookmark` return `403`. Signed-in `PUT` saves, `DELETE` removes idempotently, `GET /bookmarks` returns `200` with `Cache-Control: no-store` in newest-first order skipping vanished posts, and `PostFeedItem.bookmarked` reflects viewer state. |
| AC-3 | R-3 | `composer-autocomplete.test.js` passes. Typing `@prefix` or `#prefix` in `#postText` opens live suggestions via DOM `textContent` and inserts the selected token on `Enter`/click in Chrome. |
| AC-4 | R-4 | Clicking `.post-bookmark-btn` toggles `aria-pressed` and persists across reload. Switching to the `Saved` tab displays bookmarked posts, and unbookmarking removes the card immediately. |
| AC-5 | R-5 | `feed-shortcuts.test.js` passes. Pressing `j`, `k`, `b`, `l`, `?`, and `Escape` navigates, toggles bookmark/like, and opens/closes `#feedShortcutsModal`, while typing inside `#postText` ignores shortcuts. |
| AC-6 | R-6 | Dark and Light screenshots show crisp contrast for autocomplete, bookmark state, keyboard selection ring, and shortcuts modal. `app-entry-budget.test.js`, Checkstyle, tests, `bootJar`, 10 feature-map groups, and runtime checks pass with zero console/CSP errors and `0` leftover listeners. |

## Verification
Run unit, slice, architecture, catalog, Checkstyle, and build suites. Run an isolated candidate session with disposable MongoDB `test`, 10 feature-map groups, and Playwright checks for autocomplete, bookmarks, and shortcuts.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `MongoCollectionCatalogTest`, `V015RequireDomainCollectionSchemaTest`, and `ModularMonolithArchitectureTest`. Confirm zero manifest digest change. | PASS | `MongoCollectionCatalogTest`, `V015RequireDomainCollectionSchemaTest`, `DomainCollectionManifestTest`, and `ModularMonolithArchitectureTest` passed with unchanged `DomainCollectionManifest.DIGEST`. `Account.bookmarkedPostIds` is `@JsonIgnore` and ignored by `AccountMapper`. |
| AC-2 | Run `PostBookmarkServiceTest`, `PostBookmarkControllerTest`, `SecurityConfigTest`, and candidate `403`/`200`/`no-store` API checks. | PASS | `PostBookmarkServiceTest` (`3/3`), `PostBookmarkControllerTest` (`1/1`), and `SecurityConfigTest` passed. Candidate returned `403` on anonymous `GET /bookmarks` and `PUT/DELETE /{postId}/bookmark`, and saved/listed/removed bookmarks with `Cache-Control: no-store`. |
| AC-3 | Run `composer-autocomplete.test.js` and Playwright autocomplete selection check in Chrome. | PASS | `composer-autocomplete.test.js` (`3/3`) passed. Playwright case #14 confirmed `@mention` and `#topic` popovers inserted tokens on `Enter` via DOM `textContent`. |
| AC-4 | Verify bookmark toggle, reload persistence, `Saved` tab listing, and immediate removal on unbookmark in Chrome. | PASS | Playwright case #14 confirmed bookmark persisted across reload, displayed in the `Saved` tab, and disappeared immediately on unbookmark (`No saved posts yet.`). |
| AC-5 | Run `feed-shortcuts.test.js` and Playwright `j`/`k`/`b`/`l`/`?`/`Escape` plus input-ignore checks in Chrome. | PASS | `feed-shortcuts.test.js` (`2/2`) passed. Playwright case #14 verified `j`/`k`/`b`/`l`/`?`/`Escape`, optimistic `post.liked` and `selectedPostId` survival across SSE re-renders, and input ignore inside `#postText`. |
| AC-6 | Run `node --check`, `.\gradlew.bat check bootJar`, Python tests, `app-entry-budget.test.js`, and 10 feature-map groups. Inspect Dark and Light screenshots. | PASS | `node --check`, `:website:jsTest` (`533/533`), Checkstyle, `SocialDomainRepositoryPortContractTest`, `bootJar`, Python tests (`6/6`), and `15/15` runtime cases passed on `54294a2ee508586f805dba4ed7a0fdf7fb1cae26`. Inspected all 3 screenshots. `/music` stayed excluded (missing `-MusicMediaToolsRoot`). `0` leftover listeners. |

## Architecture

### Current Architecture
- `Account` has no bookmark storage and `account.api` has no current-account or bookmark ports.
- `PostFeedItemAssembler` computes reply and like state only.
- Void composer and feed have no autocomplete or keyboard shortcuts.

```mermaid
flowchart TD
    Composer["composer.js"] --> VoidAPI["PostController / PostService"]
    Feed["home-feed.js"] --> Assembler["PostFeedItemAssembler"]
    Assembler --> Likes["PostLikeStore"]
```

### New Architecture
- `account.api` publishes `CurrentAccountPort`, `AccountBookmarkPort`, and `AccountUsernameLookupPort`.
- `post.bookmark` reads and writes bounded `bookmarkedPostIds` on the existing `Account` kind via `AccountBookmarkPort`.
- Void JS adds `composer-autocomplete.js` and `feed-shortcuts.js` without touching `app.js`'s static import graph.

```mermaid
flowchart TD
    Composer["composer.js + composer-autocomplete.js"] --> SearchAPI["GET /discovery/search"]
    Feed["home-feed.js + feed-shortcuts.js"] --> BookmarkCtrl["PostBookmarkController"]
    BookmarkCtrl --> BookmarkSvc["PostBookmarkService"]
    BookmarkSvc --> BookmarkPort["account.api.AccountBookmarkPort"]
    Assembler["PostFeedItemAssembler"] --> BookmarkPort
    BookmarkPort --> AccountStore["MongoAccountBookmarkStore (Account kind)"]
```

#### Impact
- Cross-device Void bookmarks, fast `@mention`/`#topic` entry, and keyboard-first feed triage.
- Zero `DomainCollectionManifest.DIGEST` change, zero production cutover risk, and zero new ArchUnit violations.

## Assumptions
- Capping `bookmarkedPostIds` at `200` IDs per account keeps `Account` document size bounded (`< 8 KB`).
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Concurrent bookmark updates on one account can race with read-modify-write; mitigate by using targeted `Update.set("bookmarkedPostIds", ...)` and validating deduplicated bounded output.
- Unescaped suggestion text can cause XSS; mitigate by building autocomplete and shortcut modal DOM nodes strictly with `textContent`.
- Adding a cross-area dependency on `PermissionService` would fail ArchUnit; mitigate by publishing `account.api.CurrentAccountPort`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 6 (item #3 of 6 requested upgrades: Void composer autocomplete, bookmarks, and feed keyboard shortcuts).
- Pre-edit spec review (`Delivery 6 Spec Reviewer`) returned `ready` with zero blockers.
- Handle null `bookmarkedPostIds`, preserve newest-bookmark-first order, and skip `isOwnPost` stream prepend on `Saved`.
- Require `>= 1` char after `@` or `#` before calling discovery search. Return `Cache-Control: no-store` on bookmark endpoints.
- Runtime verification caught two SSE re-render bugs when pressing `l`: `feed-shortcuts.js` now restores `selectedPostId`, and `feed-render.js` updates `post.liked` optimistically with rollback on error.
- Combined code and evidence review (`Delivery 6 Combined Reviewer`) returned `ready` with zero blockers. Non-blocking notes: exclude `AnonymousAuthenticationToken` before calling `currentAccountIdOptional()`, ignore `Ctrl/Cmd+Enter` in autocomplete, and clear the blur timer in `destroy()`.
- CI caught `SocialDomainRepositoryPortContractTest` needing `"findAllById(Collection)"`. Added it in `54294a2ee508586f805dba4ed7a0fdf7fb1cae26` and re-verified `15/15` runtime cases locally.
- Spoke PR #1676 merged via squash as `5077ba62d92fd36cd496c2474b521752ad3f4fb0`. Live production confirmed serving `5077ba6`.
