# Spec: Secondary page minimalism, Void formatting, and CSS diet

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-17-spec-reviewer` (`47751b7d2c6d744bcb7570796480af9e063a0ad950b88552b47fa9838f32bda8`)
- **Revision:** `90320463ef907ae0d810db33c717f208daa9ac93`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery17-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Auth pages, `blog.html`, `photo/photography.html`, `photo/usage.html`, `report.html`, `error/404.html`, `shared-folder.html`, and the `back-office.html` top hero still carry older `.home-kicker` eyebrows, `shadow-sm` cards, or unstyled Bootstrap classes. Void posts display raw backticks and asterisks without inline formatting, and `#newPostsBanner` shows static text instead of a live post count. `void.css` also repeats `.void-shell-page` overrides across dozens of selectors.

- Secondary pages do not match the flat minimalist headers used on `/`, `/void`, `/wfl`, and `/canes-box-tracker`.
- Users cannot write inline code, bold, or italic text safely in Void posts.
- Duplicate `.void-shell-page` rules bloat `void.css` and complicate maintenance.

## Goals
- Apply the flat minimalist sweep across remaining secondary templates (`R-1`).
- Add safe DOM inline formatting and a live-counting sticky new-posts pill on Void (`R-2`).
- Deduplicate redundant `.void-shell-page` overrides in `void.css` and prune unused legacy rules in `main.css` (`R-3`).
- Verify changes with JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright proof (`R-4`).

## Non-Goals
- Do not add Void image or avatar uploads.
- Do not alter `survive.*`, `thebell.css`, or backend schemas.
- Do not use `innerHTML` for post inline formatting.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `.home-kicker` eyebrows and `shadow-sm` cards from `login.html`, `signup.html` (`btn-primary` on `#signupBtn`), `forgot-password.html`, and `reset-password.html`. Remove `.home-kicker` from `blog.html`, `photo/photography.html`, `report.html`, and the top hero of `back-office.html` (keep `#drawerKicker`). Wrap `photo/usage.html` in `body.site-page` and `main.site-main`. Modernize `error/404.html` (`body.site-page`, flat centered shell, `btn-primary`, remove `.home-kicker`, `display-4`, and `btn-dark`). Remove `.thread-label` eyebrows in `shared-folder.html` and tighten `.shared-folder-hero` in `shared-folder.css`. Preserve all form IDs, `name`, `autocomplete`, and existing test contracts. |
| R-2 | Upgrade `appendTextWithMentionLinks` in `static/js/lib/util.js` to render `` `code` `` (`<code class="post-inline-code">`), `**bold**` (`<strong>`), and `*italic*` (`<em>`) via DOM nodes only. Parse code spans first, then URLs and `@mentions`, then bold and italic so URLs and XSS strings stay safe. Style `.post-inline-code` and sticky pill `.feed-new-banner` in `static/css/void.css`. Export `formatNewPostsLabel(count)` and `nextPendingBannerCount(current, outcome)` in `static/js/home-feed.js`, and wire live `pendingNewPosts` counts into `#showNewPostsBtn` on `/void`. |
| R-3 | Deduplicate redundant `.void-shell-page` override blocks in `static/css/void.css` without changing computed dark or light theme appearance. Prune dead legacy hero or auth overrides in `static/css/main.css` while keeping `main.css` within `45,000` LF bytes and preserving all `a11y-markup.test.js` and `feature-stylesheets.test.js` assertions. |
| R-4 | Extend `util-linking.test.js` (code, bold, italic, URL with `*`, unclosed markers, XSS literal text) and `realtime-stream.test.js` (`formatNewPostsLabel`, `nextPendingBannerCount`). Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks across `/login`, `/signup`, `/blog`, `/photos`, `/shared`, `/nonexistent-404`, and `/void` (live formatted post, dark and light screenshots, `0` errors, `0` leftover listeners). |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Secondary templates match the flat minimalist style with no `shadow-sm` auth cards, no `.home-kicker` on targeted pages, and all `a11y-markup.test.js` and `shared-folder.test.js` contracts passing. |
| AC-2 | R-2 | Void renders `` `code` ``, `**bold**`, and `*italic*` via DOM nodes with zero `innerHTML`, leaves unclosed markers and XSS literal, and shows live `1 new post` / `N new posts` counts in the sticky `#newPostsBanner` pill. |
| AC-3 | R-3 | Redundant `.void-shell-page` rules in `void.css` and dead legacy rules in `main.css` are reduced cleanly with `main.css <= 45,000` LF bytes and zero visual regressions in dark or light mode. |
| AC-4 | R-4 | Extended JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright checks pass with `0` console, page, or CSS errors and `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks covering secondary pages, Void inline formatting, and dark and light screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect secondary templates, run `a11y-markup.test.js`, `shared-folder.test.js`, and capture Playwright screenshots of `/login`, `/shared`, and `/nonexistent-404`. | PASS | Templates dropped targeted `.home-kicker`, `shadow-sm`, and `.thread-label` markup. `a11y-markup.test.js` and `shared-folder.test.js` passed (`561/561` JS). Playwright screenshots look clean. |
| AC-2 | Run `util-linking.test.js` and `realtime-stream.test.js`, then create and inspect a formatted post on `/void` in Playwright. | PASS | `util-linking.test.js` and `realtime-stream.test.js` passed. Playwright verified safe `<code>`, `<strong>`, and `<em>` nodes on `/void` with literal XSS text. |
| AC-3 | Check `void.css` and `main.css` line/byte diffs, run `feature-stylesheets.test.js`, and inspect dark and light screenshots. | PASS | `main.css` dropped to `38,860` LF bytes and `void.css` to `39,123` LF bytes. `feature-stylesheets.test.js` passed and pill hover uses `#f9fafb` on `#115e59`. |
| AC-4 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright teardown check. | PASS | Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exited `0`. Feature map passed `13/13`, Playwright passed with `0` errors, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- Secondary templates carry `.home-kicker`, `shadow-sm`, and unstyled `error/404.html` markup.
- `appendTextWithMentionLinks` renders plain text with `@mentions` and URLs only.
- `#newPostsBanner` displays static text when new SSE posts arrive off-screen.
- `void.css` repeats `.void-shell-page` overrides alongside base rules.

```mermaid
flowchart TD
    Sec["Secondary templates"] --> Old["home-kicker, shadow-sm, display-4"]
    Util["appendTextWithMentionLinks"] --> Plain["Plain text + links only"]
    VoidCSS["void.css"] --> Dup["Duplicate .void-shell-page overrides"]
```

### New Architecture
- Secondary pages share flat borderless headers, clean card surfaces, and consistent `btn-primary` actions.
- `appendTextWithMentionLinks` builds `<code>`, `<strong>`, and `<em>` nodes safely without `innerHTML`, and `#newPostsBanner` tracks live post counts in a sticky pill.
- `void.css` and `main.css` hold deduplicated `--cb-*` token rules.

```mermaid
flowchart TD
    Sec["Secondary templates"] --> Flat["Flat minimalist chrome"]
    Util["appendTextWithMentionLinks"] --> DOM["Safe DOM code / bold / italic"]
    VoidCSS["void.css"] --> Slim["Deduplicated token rules"]
```

#### Impact
- Unifies the minimalist design across every remaining page, adds safe inline formatting and live new-post counts to Void, and trims stylesheet bloat.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Regex formatting in `appendTextWithMentionLinks` can mangle URLs containing `*` or `_`; mitigate by extracting code spans and URLs before bold/italic parsing.
- Removing `.void-shell-page` overrides can alter cascade specificity; mitigate by comparing computed rules and dark/light screenshots.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev`.
- Delivery 17 (Part 2 of 3): secondary pages minimalist sweep, safe Void DOM inline formatting and sticky new-posts pill, and CSS diet on `void.css` and `main.css`.
- Verified candidate `90320463ef907ae0d810db33c717f208daa9ac93` (`main.css` `38,860` LF bytes, `void.css` `39,123` LF bytes).
- Review fix in `90320463`: changed `.feed-new-pill:hover` and `:focus-visible` to `--cb-accent-fill-hover` with `#f9fafb` text for AA contrast in both themes.
- Independent combined re-review returned `ready` with `0` blockers (`Delivery 17 Combined Reviewer`).
- PR #1687 (`https://github.com/azurras/christopherbell.dev/pull/1687`) passed required CI and merged as `2f0443806f2483bdfae6b16ad6e5add0ae2e90ee`. Production serves `2f04438`.
