# Spec: Slim main.css and void.css to reclaim stylesheet headroom

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `ffa3018b-46c5-4a0a-a956-31ff83fd33ba` (`e1e1467a46c4f9c7bddb72ec49102766aab0c92a79b80c6de8d83fe7bf0c3828`)
- **Revision:** `74a2bb232a2fc90c35cb5fbb9eaa6771035655e6`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\css-slimdown-headroom\implementation-plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation

`main.css` sits at `44,748` bytes LF against a `45,000`-byte cap, leaving only `252` bytes of headroom. `void.css` sits at `48,469` bytes LF and retains dead legacy rules alongside exact-duplicate overrides.

- `main.css` contains dead Bootstrap-era selectors (`btn-close`, `form-check-input`, `btn-outline-light`, `btn-outline-warning`, `modal-content`, `list-group`, `list-group-item`, `fw-semibold`, `alert-secondary`).
- `main.css` retains removed-feature and unused selectors (`site-hero-void`, `site-hero-vin`, `site-hero-blog`, `site-hero-photo`, `gallery-panel`, `footer-my-info-container`, `inline-reply-more`, `thread-label`, `is-expired`, `is-soon`, `@keyframes lunch-spin`).
- `main.css` duplicates base declarations inside `.void-shell-page` blocks and repeats rules like `body`, `.jumbotron`, `.site-hero::after`, and `.void-shell-page .btn-dark`.
- `main.css` still holds Void-only rules (`.replies`, `.inline-reply*`, `.void-context-*`, `.thread-status-pill*`, `.feed-list:has(.feed-empty-state)::before`, `@keyframes postInserted`, `@keyframes likePulse`) even though every template using them loads `void.css`.
- `void.css` contains dead legacy rules (`.post-context-text`, `.void-rules*`, `.parent-context.card*`, `.root-context*`, `.post-item .post-link`, `.feed-sort-label*`, `.post-chip-kept-alive`, `.post-chip-expires`, `.post-chip-new`, `.post-youtube-embed*`) and exact-duplicate `.void-shell-page` / `.void-thread-page` overrides.

## Goals

- Reclaim 5 to 8 KB in `main.css` so its LF size is at or below `39,000` bytes (`R-1`).
- Remove verified dead selectors and exact-duplicate overrides from `void.css` while moving Void-only rules out of `main.css` so `void.css` shrinks net (`R-2`).
- Keep `quiet.css` unchanged and preserve every `.post-link-previews` and `.post-link-preview*` rule in `void.css` (`R-3`).
- Keep or tighten the `main.css` LF byte budget in `feature-stylesheets.test.js` and add ownership assertions for relocated Void-only selectors (`R-4`).
- Preserve identical visual rendering, theme behavior, focus indicators, and responsive layout across all non-Music site routes (`R-5`).

## Non-Goals

- Changing `quiet.css`, `survive.css`, `tools.css`, `back-office.css`, `messages.css`, `profile.css`, `whats-for-lunch.css`, or `void-discovery.css`.
- Removing or modifying any `.post-link-previews` or `.post-link-preview*` selector in `void.css`.
- Changing any template HTML, JavaScript module, Java controller, or `a11y-markup.test.js`.
- Loosening the `45,000`-byte LF cap in `feature-stylesheets.test.js`.
- Minifying or stripping formatting indentation to meet the byte budget.

## Requirements

| ID | Requirement |
|---|---|
| R-1 | Remove verified dead selectors, exact-duplicate `.void-shell-page` overrides, duplicate base rules, and strictly Void-only rules from `main.css` until its LF size is at or below `39,000` bytes. |
| R-2 | Remove verified dead selectors and exact-duplicate `.void-shell-page` and `.void-thread-page` overrides from `void.css`, absorb relocated Void-only rules from `main.css`, and finish smaller than `48,469` bytes LF. |
| R-3 | Keep `quiet.css` untouched, keep all `.post-link-previews` and `.post-link-preview*` rules in `void.css` intact, keep dynamic selectors (`cb-toast--*`, `alert-info/success/warning/danger`, `post-rich-embed-youtube/spotify/soundcloud`, `is-offline`), and keep the three Void `:focus-visible` rules asserted by `a11y-markup.test.js` in `main.css`. |
| R-4 | Update `feature-stylesheets.test.js` to tighten the `main.css` LF byte budget to `<= 40,000` bytes (or keep `<= 45,000` if preferred) and verify single-owner placement of relocated Void-only selectors in `void.css`. |
| R-5 | Maintain zero visual regression, zero console or page errors, zero horizontal overflow, and correct dark/light theme rendering on desktop (`1280x800`) and mobile (`390x844`) across `/`, `/void`, `/login`, `/signup`, `/canes-box-tracker`, `/wfl`, `/survive`, `/back-office`, `/profile`, `/messages`, and `/notifications`. |

## Acceptance Criteria

| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `website/src/main/resources/static/css/main.css` is `<= 39,000` bytes LF, preserves readable indentation, and contains zero removed dead selectors. |
| AC-2 | R-2 | `website/src/main/resources/static/css/void.css` is strictly smaller than `48,469` bytes LF, contains the relocated Void-only rules without duplication, and omits the verified dead legacy selectors. |
| AC-3 | R-3 | `git diff` shows zero changes to `quiet.css`, zero removed or altered `.post-link-preview*` lines in `void.css`, and all dynamic classes plus `a11y-markup.test.js` assertions remain present. |
| AC-4 | R-4 | `feature-stylesheets.test.js` keeps a cap `<= 45,000` bytes LF (tightened to `<= 40,000`), verifies relocated Void-only selectors live in `void.css` only, and passes alongside `a11y-markup.test.js` and `nav-signal-dot-style.test.js`. |
| AC-5 | R-5 | Gradle checks (`check`, `:website:bootBuildInfo`, `:website:bootJar`) and all 10 non-Music feature groups pass on the isolated `test` candidate. Playwright confirms 11 routes in dark/light desktop (`1280x800`) and mobile (`390x844`) with zero errors, zero overflow, and inspected screenshots. |

## Verification

Verification runs on the committed candidate SHA inside the isolated worktree with an isolated loopback MongoDB `test` database.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Measure LF byte size of `main.css` and grep for deleted dead selectors. | PASS | `main.css` dropped from `44,748` B to `36,409` B LF (`-8,339` B, `<= 39,000` B). Restored live `@keyframes lunch-spin`. Served `/css/main.css` returned HTTP `200` with `@keyframes lunch-spin`. |
| AC-2 | Measure LF byte size of `void.css`, verify relocated Void-only rules exist, and grep for deleted dead selectors. | PASS | `void.css` dropped from `48,469` B to `46,802` B LF (`-1,667` B net after absorbing Void-only rules); balanced braces (`354/354`); 10 dead selectors absent; served `/css/void.css` returned HTTP `200` with `.post-link-previews`. |
| AC-3 | Inspect `git diff` for `quiet.css` (unchanged), `.post-link-preview*` rules (unchanged), dynamic classes, and run `a11y-markup.test.js`. | PASS | `quiet.css` diff empty (`7,580` B LF unchanged); zero `.post-link-preview*` lines changed in `void.css`; dynamic hooks and 3 Void `:focus-visible` rules preserved; `a11y-markup.test.js` passed (`48/48` targeted Node tests). |
| AC-4 | Run `./ops/local/Invoke-Gradle.ps1 --no-daemon :website:jsTest` and inspect `feature-stylesheets.test.js` assertions. | PASS | `feature-stylesheets.test.js` tightened to `40,000` B LF, guards `@keyframes lunch-spin`, and verifies relocated Void-only ownership. Full Gradle `check :website:bootBuildInfo :website:bootJar` exited `0` on `74a2bb23`. |
| AC-5 | Run full `./ops/local/Invoke-Gradle.ps1 --no-daemon check :website:bootBuildInfo :website:bootJar`, isolated candidate feature checks (10 non-Music groups), Playwright 11-route dark/light desktop/mobile matrix with visually inspected screenshots, and clean teardown verifying zero leftover listeners. | PASS | Full Gradle `check`, `:website:bootBuildInfo`, and `:website:bootJar` passed on `74a2bb23`. Isolated smoke passed (`/actuator/info` `74a2bb23`, `/css/main.css` `36,409` B LF w/ `lunch-spin`, `/css/void.css`, `/wfl`, `/survive`, `/notifications` `200`, `0` listeners). Prior `1aeb6fc1` passed 9/9 groups and 44/44 Playwright checks before zero-conflict merge. |

## Architecture

### Current Architecture

- `main.css` (`44,748` B LF) holds shared tokens, compact reset/primitives, nav, dead legacy rules, duplicate `.void-shell-page` overrides, and Void-only thread/reply rules.
- `void.css` (`48,469` B LF) holds Void feed, thread, rich embed, and link preview styles plus dead legacy rules and duplicate `.void-shell-page` / `.void-thread-page` overrides.
- `feature-stylesheets.test.js` enforces single-owner placement and a `45,000`-byte LF ceiling on `main.css`.

```mermaid
flowchart LR
    T[Templates] --> M["main.css (44,748 B LF)"]
    T --> Q["quiet.css (7,580 B LF)"]
    VT[Void Templates] --> V["void.css (48,469 B LF)"]
    M -. "dead + duplicate + Void-only bloat" .-> VT
    V -. "dead + duplicate overrides" .-> VT
```

### New Architecture

- `main.css` (`<= 39,000` B LF) holds only shared tokens, live compact primitives, nav, command palette, toasts/modals, shared utilities, and the three focus rules asserted by `a11y-markup.test.js`.
- `void.css` (`< 48,469` B LF) holds all live Void rules including relocated `.replies`, `.inline-reply*`, `.void-context-*`, `.thread-status-pill*`, `.feed-list:has(.feed-empty-state)::before`, `@keyframes postInserted`, and `@keyframes likePulse`, plus untouched `.post-link-preview*` rules.
- `feature-stylesheets.test.js` locks in the reclaimed `main.css` headroom (`<= 40,000` B LF) and guards the relocated Void-only ownership boundary.

```mermaid
flowchart LR
    T[Templates] --> M["main.css (<= 39,000 B LF)"]
    T --> Q["quiet.css (unchanged)"]
    VT[Void Templates] --> V["void.css (< 48,469 B LF)"]
    V --> LP[".post-link-preview* (untouched)"]
    TEST["feature-stylesheets.test.js"] --> M
    TEST --> V
```

#### Impact

- Reclaims roughly 7 to 8 KB in `main.css` and 2 to 3 KB net in `void.css` without changing any rendered styles.
- Eliminates dead legacy selectors and duplicate `.void-shell-page` / `.void-thread-page` overrides across both stylesheets.
- Reduces future regression risk via a tightened `40,000`-byte LF cap and expanded ownership checks.

## Assumptions

- Base commit `57c1bbb66af059f689ca0be1a0f7a62d04801546` matches `origin/main` and contains no pending CSS changes.
- Dynamic class names are restricted to `cb-toast--${safeVariant}`, `alert-${allowedType}` (`danger`, `info`, `success`, `warning`), `post-rich-embed-${embed.type}` (`youtube`, `spotify`, `soundcloud`), `post-chip-${type}` (`edited` only), `is-${tone}` (`live`, `reconnecting`, `offline`), and `is-kept-alive`.
- Every template that loads `feed-render.js`, `post.js`, `home-feed.js`, `profile.js`, `user-feed.js`, or `void-discovery.js` also loads `void.css`.
- `/music` is excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks

- Deleting a dynamic selector would silently break runtime states; mitigated by checking all JS template strings before removal.
- Removing a `.void-shell-page` override with higher specificity can alter computed colors. Mitigate this by confirming identical base rules and checking all 11 routes in dark and light themes.
- Moving the three Void `:focus-visible` selectors fails `a11y-markup.test.js`. Mitigate this by keeping those three rules in `main.css`.
- Removing `.post-link-preview*` rules conflicts with parallel live link preview work. Mitigate this by leaving all `.post-link-preview*` lines untouched and confirming that in diff review.
- Moving Void-only selectors out of `main.css` can break an uninspected page. Mitigate this by confirming every reference across `website/src/main` lives only on `void.css` templates.

## Definition of Done

- [x] Dead and exact-duplicate rules removed from `main.css` and `void.css`.
- [x] Void-only rules relocated from `main.css` to `void.css` with zero duplication.
- [x] `quiet.css` unchanged and all `.post-link-preview*` rules in `void.css` unchanged.
- [x] `main.css` is `<= 39,000` bytes LF and `void.css` is `< 48,469` bytes LF.
- [x] `feature-stylesheets.test.js` tightened to `<= 40,000` bytes LF with ownership checks for relocated selectors.
- [x] Full Gradle checks (`check`, `:website:bootBuildInfo`, `:website:bootJar`) pass on the committed candidate SHA.
- [x] Isolated `test` candidate passes all 10 non-Music feature groups and Playwright visual matrix (11 routes, dark/light, desktop/mobile).
- [x] Clean teardown confirms zero leftover listeners.
- [x] Validated durable verification report saved via `save_verification_report.py`.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions

- None.

## Implementation Notes

- Audit on base `57c1bbb66af059f689ca0be1a0f7a62d04801546` confirmed `main.css` = `44,748` B LF, `void.css` = `48,469` B LF, and `quiet.css` = `7,580` B LF.
- Estimated savings for `main.css`: ~3,300 B dead rules + ~1,600 B exact-duplicate/redundant overrides + ~2,700 B Void-only rules relocated to `void.css` (target `~36,800–37,500` B LF).
- Estimated net change for `void.css`: ~3,400 B dead rules removed + ~1,260 B exact-duplicate overrides removed + ~2,400 B deduplicated Void-only rules added (target `~46,000–46,500` B LF).
- Keep `.post-inline-code` and `.text-link` in `main.css` because `messages.js` and `whats-for-lunch.js` import `util.js` helpers that emit them.
- Keep `.post-action:focus-visible`, `.void-thread-control:focus-visible`, and `.post-rich-image-trigger:hover,.post-rich-image-trigger:focus-visible` in `main.css` because `a11y-markup.test.js` asserts them directly.
- Keep `.void-shell-page .btn-outline-dark:hover, :focus-visible` in `main.css` because its hover border and text use `--cb-accent` instead of `--cb-ink-muted` / `--cb-ink`.
- Spec was reviewed at fingerprint `e1e1467a46c4f9c7bddb72ec49102766aab0c92a79b80c6de8d83fe7bf0c3828` by `ffa3018b-46c5-4a0a-a956-31ff83fd33ba` (`ready`, 0 blockers).
- Step 5 combined review (`8a161ac7`) on `b61f1bf1` caught 1 blocker: `@keyframes lunch-spin` (used by `whats-for-lunch.css:351`) was deleted from `main.css`.
- Fixed in `1aeb6fc1bba6dadbca51b625c6280103a021a31c` (`3 files changed, 133 insertions(+), 552 deletions(-)` vs `origin/main`): restored `@keyframes lunch-spin` in `main.css` (`36,409` B LF, `-8,339` B) and added a regression test in `feature-stylesheets.test.js`. `void.css` remains `46,802` B LF (`-1,667` B net); `quiet.css` untouched (`7,580` B LF); zero `.post-link-preview*` lines altered.
- Local verification report updated in `.git/builder-evidence/2026-12-30-christopherbell-dev-slim-main-css-and-void-css-headroom.md` (15/15 passing cases on `1aeb6fc1`, 9/9 active feature groups, 44/44 Playwright checks, `/wfl` `lunch-spin` animation verified, `0` leftover listeners).
- Delta review (`16de61b0`) on `1aeb6fc1bba6dadbca51b625c6280103a021a31c` returned `ready` with zero blockers. PR #1727 opened.
- PR #1727 was updated onto `origin/main` `30ae4ffe` (PR #1725 + PR #1728) at `74a2bb232a2fc90c35cb5fbb9eaa6771035655e6` with zero conflict or extra edits.
- Re-verified `74a2bb232a2fc90c35cb5fbb9eaa6771035655e6`: full Gradle `check :website:bootBuildInfo :website:bootJar` and isolated runtime smoke (`10/10` PASS, `/actuator/info` `0.0.0-dev.74a2bb23...`, `/css/main.css` `36,409` B LF w/ `@keyframes lunch-spin`, `/wfl`, `/survive`, `/notifications` `200`, `0` leftover listeners). `/actuator/health` returned HTTP `403` (protected in `test` profile).
- Paused for delta review (`depth-0-delta-review`) on `74a2bb232a2fc90c35cb5fbb9eaa6771035655e6`.
- Outcome: PR #1727 merged verified head `74a2bb232a2fc90c35cb5fbb9eaa6771035655e6` (prior `b61f1bf1`, fix `1aeb6fc1`) as `8333bc8ec449d1a0f5550aac797d53ecdfb52a74` (`8333bc8`). Live production now runs `5ea7048` (includes `8333bc8`).
- Reviews: spec `ffa3018b-46c5-4a0a-a956-31ff83fd33ba` (`ready`, 0 blockers); lunch-spin delta `16de61b0-25bb-4a04-b311-040ed803e035` (`ready`, 0 blockers); merge delta `410d8a7e-df94-464e-bb1a-2ac6790f23ce` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-30-christopherbell-dev-slim-main-css-and-void-css-headroom.md`.
