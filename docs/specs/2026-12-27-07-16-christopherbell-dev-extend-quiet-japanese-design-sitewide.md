# Spec: Extend Quiet Japanese Design Sitewide

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`d61b79f52105ecb6b6dbd9e7ccc32f8d8db365d9fa20221eadd21522c6d529c4`)
- **Revision:** `1b57510eba777497e5b7f54ca3e1304711e69b58`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/extend-quiet-japanese-design-sitewide-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Commit `499e1e3cfab8892192f6f069dfe7deeaf13ec5a3` (#1694) applied the Quiet Japanese minimalist design only to `/`, `/void`, and `/canes-box-tracker`. Navigating to other non-Survive pages returns to the older cool-dark and neon-teal theme.

- `main.css` still defines cool charcoal (`#0f1115`), cool white (`#fafafa`), neon teal (`#4fd1c5`, `#0f766e`), and teal focus rings (`rgba(79, 209, 197, 0.25)`).
- Legacy teal and blue accents remain in `main.css`, `void.css`, `profile.css`, and `messages.css`. Bootstrap `.btn-primary` active states lack terracotta overrides.
- Twenty-three non-Survive, non-Canes templates omit `quiet.css` and `quiet-page`, losing the bell navbar, paper texture, and editorial shell.
- `quiet.css` applies `font-size: 0` to `.notification-btn`, which collapses `em`-based and text font inheritance on that button.
- `home-feed.js` toggles `.active` on `.feed-filter` buttons without setting or updating `aria-pressed`.
- Void Thread, Profile, User, Messages, Notifications, and What's For Lunch lack Quiet serif headings and harmonized hairline spacing.

## Goals
- Promote the Quiet Japanese warm charcoal, warm washi, terracotta, and warm semantic tokens into `main.css` for dark and light modes (`R-1`).
- Eliminate legacy teal focus glows and default Bootstrap blue primary button styling on all non-Survive pages (`R-2`).
- Extend `quiet.css` and `quiet-page` to the 23 enumerated templates while isolating `/survive` and preserving `command-center.css` order (`R-3`).
- Move `font-size: 0` in `quiet.css` off `.notification-btn` while keeping its 44px transparent button box (`R-4`).
- Synchronize `aria-pressed` on Void `.feed-filter` buttons in `home-feed.js` on initial load and every filter switch (`R-5`).
- Harmonize Void Thread, Profiles, Messages, Notifications, and What's For Lunch with Quiet serif headings and hairline dividers (`R-6`).

## Non-Goals
- Do not modify `survive.html`, `survive.css`, or any `/survive` appearance or behavior.
- Do not modify `index.html`, `void/index.html`, `canes-box-tracker.html`, `tools.css`, `canes-box-tracker.js`, `lib/canes-box-chart.js`, `lib/canes-box-views.js`, or `canes-box-tracker.test.js`.
- Do not modify `void-discovery.css`, `music.css`, `shared-folder.css`, `back-office.css`, `command-center.css`, or `static/css/README.md`.
- Do not verify `/music` locally because `-MusicMediaToolsRoot` is unavailable on this host.
- Do not add Void or Survive image upload features.
- Do not push, merge, open a PR, or edit `docs/specs/` or Builder `main`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `main.css` defines the exact Quiet dark, light, semantic, link RGB, and chevron tokens listed in Implementation Notes. It keeps `:not(:has(body.survive-page))` on light overrides. |
| R-2 | `main.css` replaces legacy teal and blue accents and focus rings with terracotta `color-mix` tokens. Non-Survive `.btn-primary` uses `#a93e27` default and `#8a341f` hover, focus-visible, and active fills with `#f9fafb` text. |
| R-3 | All 23 templates listed in Implementation Notes link `quiet.css` with `th:href="@{/css/quiet.css}"` after `main.css` and add `quiet-page` to `<body>`. `back-office.html` keeps `command-center.css` before `main.css`, and `survive.html` stays excluded. |
| R-4 | `quiet.css` keeps the 44px transparent box on `.notification-btn` but moves `font-size: 0` solely to `:is(.command-palette-trigger, .theme-toggle-btn)`. |
| R-5 | `home-feed.js` sets `aria-pressed="true"` on the active `.feed-filter` button and `"false"` on others. It updates `.active` and `aria-pressed` on load and every click. |
| R-6 | `void.css`, `profile.css`, `messages.css`, and `whats-for-lunch.css` drop legacy teal and blue colors. They apply `--quiet-serif` headings and hairline dividers while preserving existing interactive behavior. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `main.css` matches the token table in Implementation Notes. It contains zero `rgba(23, 32, 42...)` and stays at or below 45,000 LF bytes. |
| AC-2 | R-2 | `main.css` drops all legacy teal and blue values listed in Implementation Notes. Non-Survive `.btn-primary` shows `#a93e27` default and `#8a341f` active fills with `#f9fafb` text. |
| AC-3 | R-3 | All 23 enumerated templates link `quiet.css` after `main.css` and carry `quiet-page`. `back-office.html` keeps `command-center.css` before `main.css`. `survive.html` omits both `quiet.css` and `quiet-page`. |
| AC-4 | R-4 | `quiet.css` excludes `.notification-btn` from `font-size: 0` and retains its 44px box. Authenticated Playwright reads computed `.notification-btn` `fontSize` above `0px`. |
| AC-5 | R-5 | Node test confirms `syncFeedFilterState` updates `.active` and `aria-pressed` on load and switch. Authenticated Playwright confirms `/void` toggles `aria-pressed` on filter clicks. |
| AC-6 | R-6 | Owned feature stylesheets contain zero legacy teal or blue colors. Playwright confirms serif headings, dark/light parity, zero horizontal overflow across representative routes, and clean screenshots. |

## Verification
Run targeted checks covering both passing controls and negative counterexamples against the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `main.css` tokens and LF byte count. Run `node --test website/src/test/js/feature-stylesheets.test.js`. | PASS | `main.css` is `38,446` LF bytes (limit `45,000`), matches dark/light/semantic/RGB/chevron tokens, and passes `feature-stylesheets.test.js` and `nav-signal-dot-style.test.js`. |
| AC-2 | Run `feature-stylesheets.test.js` legacy-color checks. Read computed `.btn-primary` default, `.active`, and `:focus` styles in Playwright. | PASS | Zero legacy teal/blue values in `main.css`. Playwright reads `.btn-primary` `#a93e27` default, `#8a341f` `.active`, `#f9fafb` text, and `color(srgb 0.898039 0.54902 0.435294 / 0.28)` focus shadow. |
| AC-3 | Run `feature-stylesheets.test.js` template link and `survive.html` exclusion assertions. Run `ViewControllerTest`. | PASS | All 23 templates link `quiet.css` after `main.css` with `quiet-page`; `back-office.html` keeps `command-center.css` first; `ViewControllerTest` passes; `/survive` stays isolated (`rgb(7, 11, 16)` in light mode). |
| AC-4 | Assert `quiet.css` selector scoping in `feature-stylesheets.test.js`. Sign in via Playwright and read computed `.notification-btn` `fontSize` and dimensions. | PASS | `quiet.css` scopes `font-size: 0` solely to `:is(.command-palette-trigger, .theme-toggle-btn)`. Authenticated Playwright reads `.notification-btn` `fontSize: 16px` and `44x44` px box. |
| AC-5 | Stub `document` in a Node test to import and verify `syncFeedFilterState`. Sign in via Playwright, click `.feed-filter` buttons on `/void`, and verify `aria-pressed`. | PASS | `home-feed-filter-aria.test.js` passes (2/2). Authenticated Playwright confirms `aria-pressed="true"` on active filter and `"false"` on others across initial load, `Following`, and `Saved`. |
| AC-6 | Run Gradle `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`. Run isolated MongoDB `test` candidate, Playwright dark/light checks at `1440×900` and `390×844`, and inspect screenshots via `read_file`. | PASS | Gradle full check and `bootJar` pass on `1b57510eba777497e5b7f54ca3e1304711e69b58` (after PR #1695 Canes merge). All 10 non-Music feature groups (13/13 cases, seed 42) pass. Playwright 98/98 checks pass including `/canes-box-tracker` and light-mode `.post-rich-gif-badge`, with 0 console or same-origin errors; 30 screenshots captured. |

## Architecture

### Current Architecture
- `main.css` defines the old cool-dark and neon-teal palette and Bootstrap variable overrides.
- `quiet.css` overrides `--cb-*` tokens and navbar layout only on `index.html`, `void/index.html`, and `canes-box-tracker.html`.
- `quiet.css` groups `.notification-btn` into a `font-size: 0` rule.
- `home-feed.js` loads only on `/void` and updates `.active` on `.feed-filter` buttons without `aria-pressed`.
- `survive.html` loads `main.css`, then `survive.css` overrides it to keep the dark game theme.

```mermaid
flowchart TD
    Main["main.css (cool-dark + neon-teal)"] --> Other["23 Other Templates"]
    Main --> Quiet["quiet.css (3 pages only)"]
    Main --> SurvivePage["/survive"]
    Quiet --> Three["/, /void, /canes-box-tracker"]
    Survive["survive.css (overrides main.css)"] --> SurvivePage
```

### New Architecture
- `main.css` defines the Quiet warm charcoal dark palette, warm washi light palette, warm semantic tokens, terracotta focus rings, and terracotta `.btn-primary` states.
- `quiet.css` extends its bell navbar, paper texture, and Quiet editorial shell across all 26 non-Survive pages, with `font-size: 0` moved off `.notification-btn`.
- `home-feed.js` exposes `syncFeedFilterState` on `/void` to synchronize `.active` and `aria-pressed`.
- `void.css`, `profile.css`, `messages.css`, and `whats-for-lunch.css` harmonize headings with `--quiet-serif`, clean hairline dividers, and zero legacy teal or blue colors.
- `/survive` remains isolated on `survive.css`.

```mermaid
flowchart TD
    Main["main.css (Quiet tokens + warm semantics)"] --> Quiet["quiet.css (notification-btn fixed)"]
    Main --> SurvivePage["/survive"]
    Quiet --> AllPages["26 Non-Survive Templates"]
    Quiet --> VoidPage["/void"]
    Quiet --> Features["void.css / profile.css / messages.css / whats-for-lunch.css"]
    HomeFeed["home-feed.js (aria-pressed sync)"] --> VoidPage
    Survive["survive.css (overrides main.css)"] --> SurvivePage
```

#### Impact
- Every non-Survive page shares one warm palette, bell navbar, paper texture, serif heading hierarchy, and terracotta primary action styling.
- `.notification-btn` retains its 44px transparent box and natural font sizing for icon and badge inheritance.
- Screen readers receive accurate `aria-pressed` state on Void filter buttons.
- `main.css` remains under 45,000 LF bytes. No database schema, API route, or `/survive` contract changes.

## Assumptions
- Sibling `mgr-canes-quiet-fix` owns `canes-box-tracker.html`, `tools.css`, `canes-box-tracker.js`, `lib/canes-box-chart.js`, `lib/canes-box-views.js`, and `canes-box-tracker.test.js`.
- `/music` is excluded from local runtime checks because `-MusicMediaToolsRoot` is unavailable on this host.
- Unowned templates (`error/404.html`, `photo/usage.html`, `void/login.html`, `void/sign_up.html`) rely on `main.css` tokens without `quiet.css` or `quiet-page`.
- Unowned feature stylesheets (`void-discovery.css`, `music.css`, `shared-folder.css`, `command-center.css`) consume `--cb-*` custom properties and fall back only when unset.
- Existing `ViewControllerTest` substring check for `restaurant-profile-page` passes when `quiet-page` is appended after existing body classes.

## Risks
- Exceeding `main.css` 45,000-byte LF budget: mitigated by keeping changes minimal and checking byte size in `feature-stylesheets.test.js`.
- Breaking `back-office.html` cascade: mitigated by keeping `command-center.css` before `main.css` and verifying with `feature-stylesheets.test.js`.
- Affecting `/survive` dark game theme: mitigated by `:not(:has(body.survive-page))`, `body:not(.survive-page)`, omitting `quiet.css` on `survive.html`, and checking `/survive` in Playwright.
- Horizontal overflow on `390×844` mobile across unowned-CSS pages: mitigated by checking representative routes for every stylesheet family in Playwright.
- Light-mode contrast on `--cb-ink-muted`: mitigated because `.quiet-page` maps `--cb-ink-muted` to `--cb-ink-secondary` (`#686b60`, 5.07:1 on `#f8f7f1`).

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `main.css` LF byte size is at or below 45,000 bytes.
- [x] All owned tests, Gradle `:website:check`, isolated runtime checks, and Playwright dark/light desktop and mobile screenshots pass.
- [x] Candidate processes are stopped cleanly with zero leftover listeners.
- [x] Verification report is saved in `.git/builder-evidence/`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev` on branch `work/quiet-sitewide` from `499e1e3cfab8892192f6f069dfe7deeaf13ec5a3`.
- Delivery stops after Step 5 combined review (`ready`, `0` blockers) and local commit on `work/quiet-sitewide`. Do not open a PR or edit `docs/specs/` or Builder `main`.
- Token table for `R-1` / `AC-1` (`main.css`):
  - Dark `:root`: `--cb-bg: #1c211f`, `--cb-surface: #222825`, `--cb-surface-subtle: #2b312e`, `--cb-ink: #edeadf`, `--cb-ink-secondary: #b5b8ad`, `--cb-ink-muted: #8f9387`, `--cb-border: #444a43`, `--cb-border-strong: #797e73`, `--cb-accent: #e58c6f`, `--cb-accent-hover: #ffc3a9`, `--cb-accent-fill: #a93e27`, `--cb-accent-fill-hover: #8a341f`, `--cb-danger: #e2786a`, `--cb-success: #82b88a`, `--cb-warning: #d9a85b`, `--bs-link-color-rgb: 229, 140, 111`, `--bs-link-hover-color-rgb: 255, 195, 169`, chevron stroke `%23b5b8ad`.
  - Light `:root[data-theme="light"]:not(:has(body.survive-page))`: `--cb-bg: #f8f7f1`, `--cb-surface: #fbfaf5`, `--cb-surface-subtle: #eeeee5`, `--cb-ink: #272b25`, `--cb-ink-secondary: #686b60`, `--cb-ink-muted: #76796d`, `--cb-border: #d9d9ce`, `--cb-border-strong: #97988c`, `--cb-accent: #ae442c`, `--cb-accent-hover: #83301e`, `--cb-accent-fill: #a93e27`, `--cb-accent-fill-hover: #8a341f`, `--cb-danger: #b33b24`, `--cb-success: #2f6b47`, `--cb-warning: #8f5b14`, `--bs-link-color-rgb: 174, 68, 44`, `--bs-link-hover-color-rgb: 131, 48, 30`, chevron stroke `%23686b60`.
  - Soft and border tokens use `color-mix(in srgb, var(--cb-<role>) <12%/35%> dark | <10%/32%> light, transparent)`.
- Legacy colors dropped from `main.css` (`R-2` / `AC-2`): `rgba(79, 209, 197`, `rgba(117, 202, 185`, `rgba(32, 91, 118`, `rgba(15, 118, 110`, `#4fd1c5`, `#0f766e`, `#7ddccd`, `#4f7d4d`, `#dc3545`.
- Enumerated 23 templates (`R-3` / `AC-3`): `post.html`, `post-vanished.html`, `profile.html`, `user.html`, `messages.html`, `notifications.html`, `whatsforlunch.html`, `wfl-list.html`, `restaurant.html`, `login.html`, `signup.html`, `forgot-password.html`, `reset-password.html`, `report.html`, `void/explore.html`, `void/topic.html`, `blog.html`, `back-office.html`, `shared-folder.html`, `music.html`, `site-monitor.html`, `vin-decoder.html`, `zip-coordinates.html`.
- Non-owned awareness notes: `back-office.css` still has four `rgba(23, 32, 42, ...)` literals; `theme-init.js` and `theme.js` retain `#0f1115`/`#fafafa` `theme-color`. Do not edit those unowned files.
- Reviewer `e9b73dee-f526-4b0c-a7e4-fff486366dd7`: Step 2 and Step 5 `ready`, `0` blockers.
- PR #1696 (`https://github.com/azurras/christopherbell.dev/pull/1696`) merged verified head `1b57510eba777497e5b7f54ca3e1304711e69b58` (auto-updated from `114e0441` onto `ac4d90c4`) as `e8cd158f6a379c8a5bc4b22d355c9d7e32477449`. Production readback confirmed revision `e8cd158`.
