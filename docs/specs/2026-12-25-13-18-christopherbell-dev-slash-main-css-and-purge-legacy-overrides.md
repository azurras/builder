# Spec: Slash main.css and purge legacy overrides

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-7-spec-reviewer` (`7cd411bb9480e7d6da6083406077b5786452e31f5f9836bf52549886c9f6517e`)
- **Revision:** `c5fe3bb1cbd536557ccb4863a046363197b2852f`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery7-slash-main-css-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Every page downloads a `94 KB` `main.css` containing route-specific Void, profile, thread, and lunch styles plus pre-redesign overrides.

- `main.css` is `4,400` lines (`94,110` bytes LF) and loads on lightweight pages such as `/`, `/login`, and `/blog`.
- Legacy `.lunch-*` and `.wfl-*` rules belong in `whats-for-lunch.css`, while `wfl-list.html` lacks that link.
- Void feed, composer, post, thread, autocomplete, bookmark, and shortcut styles and profile styles have no dedicated stylesheets.
- Eighteen legacy `rgba(23, 32, 42, ...)` border rules remain from the light-era design.

## Goals
- Move legacy `.lunch-*` and `.wfl-*` rules into `whats-for-lunch.css` and link it from `wfl-list.html` (`R-1`).
- Extract Void feed, post, composer, thread, autocomplete, bookmark, and shortcut rules into `void.css` (`R-2`).
- Extract `.profile-*` and `.user-profile-*` rules into `profile.css`, keeping shared primitives in `main.css` (`R-3`).
- Tokenize legacy `rgba(23, 32, 42, ...)` borders across `main.css` and extracted files, reducing `main.css` to `<= 45,000` bytes LF (`R-4`).
- Enforce ownership and LF byte budget in `feature-stylesheets.test.js`, update `static/css/README.md`, and verify Dark and Light routes in Chrome (`R-5`).

## Non-Goals
- Do not modify `survive.css`, `thebell.css`, `/survive`, CSP directives, or JavaScript behavior.
- Do not break `a11y-markup.test.js`, `nav-signal-dot-style.test.js`, or `public-content.test.js` assertions on `main.css`.
- Do not break `command-center.css` load order before `main.css` in `back-office.html`.
- Do not add CSS preprocessors, build tools, or npm packages.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Move `.lunch-*`, `.wfl-secondary-nav`, and `.wfl-freshness` rules from `main.css` into `static/css/whats-for-lunch.css`, placed before existing `.lunch-void-page` rules so Void overrides win. Keep `.wfl-list-card .lunch-vote-*` (required by `a11y-markup.test.js`), `.fa-2`, `.fa-3`, and shared `.site-hero` responsive rules in `main.css`. Add `<link rel="stylesheet" href="/css/whats-for-lunch.css" th:href="@{/css/whats-for-lunch.css}"/>` to `templates/wfl-list.html`. |
| R-2 | Create `static/css/void.css` containing Void-only rules: `.void-rules`, `.feed-*` (except shared `.feed-empty-state`), `.feed-toast`, `.post-*`, `.composer-*` (except shared `.composer-count`), `.composer-autocomplete*`, `.post-bookmark-btn.is-bookmarked`, `.post-item.is-kbd-selected`, `.post-image-lightbox*`, `.reply-*`, `.keep-alive-*`, `.parent-context`, `.root-context`, `.inline-context`, `.mention-link`, `.thread-*` (except shared `.thread-label` and `.thread-status-pill`), `.void-thread-*`, `.user-empty-state`, `.skeleton-*`, and `.shortcuts-modal-*`. Link `void.css` after `main.css` in `templates/void/index.html`, `templates/void/explore.html`, `templates/void/topic.html`, `templates/post.html`, `templates/post-vanished.html`, `templates/user.html`, `templates/profile.html`, and `templates/report.html`. |
| R-3 | Create `static/css/profile.css` containing `.profile-page`, `.profile-shell`, `.user-profile-shell`, `.profile-overview`, `.profile-card`, `.profile-chip*`, `.profile-detail-*`, `.profile-federation-*`, `.profile-stat`, `.profile-identity`, `.profile-posts-*`, `.profile-feed-list`, `.profile-empty-state`, and `.profile-trust-*` rules. Split mixed `.profile-*` / `.thread-*` grouped rules (`main.css:2890-3200`) cleanly across `main.css`, `profile.css`, and `void.css` without dropping any selector. Link `profile.css` after `main.css` in `templates/profile.html` and `templates/user.html`. |
| R-4 | Keep in `main.css`: Bootstrap `@import`, `--cb-*` Dark and Light tokens, navbar rules, shared `.site-page`/`.void-shell-page` shell rules, home/auth/blog/photo rules, `.command-palette-*` rules, shared cross-page primitives (`.profile-label`, `.thread-label`, `.thread-status-pill`, `.feed-empty-state`, `.stream-status-pill`, `.composer-count`), `.wfl-list-card .lunch-vote-*`, and the shared `:focus-visible` block required by `a11y-markup.test.js`. Replace all `rgba(23, 32, 42, ...)` declarations in `main.css` and extracted stylesheets with `--cb-border` or `--cb-border-strong`. Remove duplicate pre-redesign blocks so `main.css` is `<= 45,000` bytes LF. |
| R-5 | Update `static/css/README.md` and `website/src/test/js/feature-stylesheets.test.js` to verify single ownership, template links, README documentation, and `main.css` LF-normalized size budget (`<= 45,000` bytes). Pass `:website:jsTest`, Checkstyle, `ViewControllerTest`, `SecurityConfigTest`, `bootJar`, 10 feature-map groups, and Playwright Dark and Light route checks. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `.lunch-panel` and `.wfl-secondary-nav` reside only in `whats-for-lunch.css`, not in `main.css`. `wfl-list.html` links `/css/whats-for-lunch.css`. `.lunch-void-page` rules remain unshadowed. |
| AC-2 | R-2 | `void.css` owns Void feed, composer, post, thread, autocomplete, bookmark, and shortcut rules. All 8 Void/post/report/profile/user templates link `/css/void.css` after `main.css`. |
| AC-3 | R-3 | `profile.css` owns `.profile-shell` and `.user-profile-shell` rules without dropping mixed selectors. `profile.html` and `user.html` link `/css/profile.css` after `main.css`. |
| AC-4 | R-4 | `main.css` is `<= 45,000` bytes LF. Zero `rgba(23, 32, 42` occurrences remain in `main.css`, `void.css`, `profile.css`, or moved `whats-for-lunch.css` rules. Shared primitives render cleanly on `/messages`, `/notifications`, `/canes-box-tracker`, `/zip-coordinates`, `/shared-folder`, `/site-monitor`, and `/back-office`. `a11y-markup.test.js`, `nav-signal-dot-style.test.js`, and `public-content.test.js` pass. `survive.css`, `thebell.css`, and CSP stay unchanged. |
| AC-5 | R-5 | `feature-stylesheets.test.js`, `:website:jsTest`, Checkstyle, `ViewControllerTest`, `SecurityConfigTest`, `bootJar`, 10 feature-map groups, and Playwright Dark and Light screenshot sweeps pass with zero 404 CSS or console errors and `0` leftover listeners. |

## Verification
Run JS, CSS ownership, Checkstyle, slice, and build suites. Run an isolated candidate session with disposable MongoDB `test`, 10 feature-map groups, and Playwright Dark and Light route screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `feature-stylesheets.test.js` and inspect `wfl-list.html` and `/wfl/list` in Chrome. | PASS | `feature-stylesheets.test.js` confirmed `.lunch-panel` and `.wfl-secondary-nav` reside only in `whats-for-lunch.css` and `wfl-list.html` links it. Playwright checked `/wfl/top-liked` (`wfl-list-dark.png`) with zero errors. |
| AC-2 | Run `feature-stylesheets.test.js` and inspect `/void`, `/void/explore`, and `/p/{id}` in Chrome. | PASS | `feature-stylesheets.test.js` confirmed `void.css` ownership and links on all 8 Void/post/report/profile/user templates. Playwright verified `/void` (Dark and Light) and `/void/explore` with `200` CSS loads. |
| AC-3 | Run `feature-stylesheets.test.js` and inspect `/profile` and `/u/{username}` in Chrome. | PASS | `feature-stylesheets.test.js` confirmed `profile.css` ownership and links on `profile.html` and `user.html`. Playwright verified `/profile` (Dark and Light) and `/u/{username}`. |
| AC-4 | Verify `main.css` LF byte count `<= 45,000` and zero `rgba(23, 32, 42` matches. Run `a11y-markup.test.js`, `nav-signal-dot-style.test.js`, and `public-content.test.js`. Verify shared primitives on `/messages` and `/notifications`. Confirm `survive.css`, `thebell.css`, and CSP diff is empty. | PASS | `main.css` is `37,750` bytes LF (`-60%`). Zero `rgba(23, 32, 42` matches remain across `main.css`, `void.css`, `profile.css`, and `whats-for-lunch.css`. All `28/28` contract tests passed. `messages-dark.png` and `/notifications` rendered cleanly. `survive.css`, `thebell.css`, and CSP are untouched. |
| AC-5 | Run `:website:jsTest`, Checkstyle, `ViewControllerTest`, `SecurityConfigTest`, `bootJar`, and 10 feature-map groups. Inspect Dark and Light route screenshots with zero 404 CSS errors and `0` leftover listeners. | PASS | `:website:jsTest`, Checkstyle, `ViewControllerTest`, `SecurityConfigTest`, `bootJar`, and `15/15` runtime cases passed with zero CSS/console/page errors and `0` leftover listeners. Inspected all 6 screenshots. `/music` stayed excluded (missing `-MusicMediaToolsRoot`). |

## Architecture

### Current Architecture
- `main.css` (`94.1 KB` LF) bundles global shell tokens together with Void, thread, profile, and legacy lunch styles.

```mermaid
flowchart TD
    AllPages["All templates"] --> MainCSS["main.css (94.1 KB LF)"]
```

### New Architecture
- `main.css` (`<= 45 KB` LF) holds only global tokens, navbar, shared shell, shared label/pill/empty-state primitives, home/auth, and command palette styles.
- Dedicated `void.css`, `profile.css`, and `whats-for-lunch.css` load only on their owning templates.

```mermaid
flowchart TD
    AllPages["All templates"] --> MainCSS["main.css (<= 45 KB LF)"]
    VoidPages["Void, post, user, profile, report templates"] --> VoidCSS["void.css"]
    ProfilePages["Profile, user templates"] --> ProfileCSS["profile.css"]
    WflPages["WFL list, console, restaurant templates"] --> WflCSS["whats-for-lunch.css"]
```

#### Impact
- Cuts shared stylesheet payload by more than half across every route on the site.
- Eliminates remaining light-era `rgba(23, 32, 42, ...)` borders in favor of `--cb-*` tokens.

## Assumptions
- `void-shell-page` and shared label/pill/empty-state classes stay in `main.css` because non-Void pages rely on them.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Moving CSS rules between files can alter cascade order. Mitigate by placing legacy lunch rules before `.lunch-void-page`, linking new stylesheets after `main.css`, and checking Dark and Light screenshots.
- Removing focus or WFL vote rules checked by `a11y-markup.test.js` breaks tests; mitigate by keeping those blocks inside `main.css`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 7 (item #4 of 6 requested upgrades: slash `main.css` and purge legacy overrides).
- Updated after pre-edit review to keep cross-page primitives and `.wfl-list-card .lunch-vote-*` in `main.css`, split mixed selectors cleanly, and normalize LF in the byte budget check.
- Pre-edit spec review (`Delivery 7 Spec Reviewer`) returned `ready` with zero blockers.
- Combined code and evidence review (`Delivery 7 Combined Reviewer`) returned `ready` with zero blockers (`954/954` selectors kept, `0` unintended cascade diffs). Non-blocking notes: README "How It Works" prose and extending the legacy border guard to extracted CSS files.
- Spoke PR #1677 merged via squash as `5bd47c85d4dee2f057b35785826fd518e487212a`. Live production confirmed serving `5bd47c8`.
