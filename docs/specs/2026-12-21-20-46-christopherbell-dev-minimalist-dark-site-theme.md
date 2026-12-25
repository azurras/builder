# Spec: Minimalist dark site theme

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `dark-theme-spec-reviewer` (`92b6e7015e0d2c0461573ba34d98a4c349be408e4dbe6f3735852543acba3d97`)
- **Revision:** `c700efd4cfaf0da7984c37cb2828a4d1f4aaa546`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/minimalist-dark-site-theme-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
After PR #1668 shipped the light minimalist redesign, the site is too bright for regular viewing.

- `main.css` sets `#fafafa` canvas and `#ffffff` surfaces across the shell, tools, and Void pages.
- Six feature stylesheets (`void-discovery.css`, `whats-for-lunch.css`, `command-center.css`, `shared-folder.css`, `music.css`, `site-media-player.css`) hardcode white and near-white panels.
- `nav.js` applies `navbar-light`, which renders a dark mobile menu icon that would disappear on a dark header.
- `social-preview.html` sets `theme-color` to `#fafafa` instead of a dark browser chrome color.

## Goals
- Apply one flat dark minimalist palette across `main.css` and `social-preview.html` (`R-1`).
- Switch the shared navbar to `navbar-dark` while keeping its single-row minimalist structure (`R-2`).
- Keep the quiet two-column typographic homepage directory on the dark palette (`R-3`).
- Convert all shared `main.css` page families, controls, tables, alerts, and charts to readable dark surfaces (`R-4`).
- Convert all six feature stylesheets to matching dark minimalist surfaces without breaking ownership rules (`R-5`).
- Keep the `/survive` FFXI game UI, HUD, canvas, and dark slate shell untouched (`R-6`).
- Verify dark aesthetics, contrast, zero mobile overflow, and all automated checks against an isolated local candidate (`R-7`).

## Non-Goals
- Do not change backend Java code, REST APIs, MongoDB schemas, security rules, or routes.
- Do not change `/survive` gameplay, panels, HUD, canvas, or `survive.css` rules.
- Do not restyle `/thebell` or `/thebell/tony` (`thebell.css`) or legacy `blog.css` and `simple.css`.
- Do not change `templates/index.html` copy or structure.
- Do not add npm packages, frontend frameworks, build toolchains, or external CDNs.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Define `color-scheme: dark` and dark minimalist `:root` tokens in `main.css`. Use `--cb-bg: #0f1115`, `--cb-surface: #161a20`, and `--cb-surface-subtle: #1e232b`. Use `--cb-ink: #f3f4f6`, `--cb-ink-secondary: #a1a8b3`, and `--cb-ink-muted: #7e8694`. Use `--cb-border: #262c36` and `--cb-border-strong: #374151`. Use `--cb-accent: #4fd1c5`, `--cb-accent-hover: #81e6d9`, `--cb-accent-fill: #0f766e`, and `--cb-accent-fill-hover: #115e59`. Define translucent semantic tokens and Bootstrap 5.3.8 `--bs-*` dark overrides. Keep the line 1 WebJar import exact. Set `theme-color` in `social-preview.html` to `#0f1115`. Keep flat 1px borders with zero gridlines, radial washes, photo overlays, or heavy shadows. |
| R-2 | Update `nav.js` to use `navbar-dark void-console-nav` with single-row `christopherbell.dev` branding, plain links (`Tools`, `Void`, `Explore`, `Messages`), light mobile toggler icon, and dark dropdown, notification, and profile panels. Keep `Signal Online`, `Void channel / public`, `.void-nav-status-row`, `.void-signal-dot`, `@keyframes voidSignalBlink`, and `.void-brand-mark` removed. Use `--cb-accent-fill` with `#f9fafb` text for `.void-signup-action`. |
| R-3 | Keep the homepage (`/`) two-column typographic directory (one column below `640px`) on dark surfaces with flat `--cb-border` dividers and subtle `--cb-surface` hover. Keep seven `.home-tool-card` entries including `/void`, with zero icon boxes, arrows, or `.home-feed-link`. |
| R-4 | Style `body:not(.survive-page)` Bootstrap controls for dark surfaces: `.form-control`, `.form-select`, `.input-group-text`, `.btn-close`, `.text-muted`, `.form-text`, and `.alert-*`. Style `.btn-primary`, `.btn-outline-dark`, `.btn-outline-secondary`, `.btn-outline-primary`, `.btn-outline-danger`, and `.btn-outline-warning` for readable dark contrast. Replace hardcoded light backgrounds and dark-on-dark hex values across `main.css`. Cover Void, Threads, Messages, Notifications, Profiles, Auth, and Canes Box Index SVG charts. Also cover ZIP Coordinates, VIN Decoder, Site Monitor, WFL lists, Back Office, Blog, Photos, Report, bare-body, and 404 pages. |
| R-5 | Convert `void-discovery.css`, `whats-for-lunch.css`, `command-center.css`, `shared-folder.css`, `music.css`, and `site-media-player.css` to flat dark minimalist surfaces (`#0f1115`, `#161a20`, `#1e232b`, `#262c36` borders, `#f3f4f6` ink, `#4fd1c5` accents, `#0f766e` solid fills with `#f9fafb` text). Preserve single-file ownership and all `a11y-markup.test.js`, `shared-folder.test.js`, `music.test.js`, and `feature-stylesheets.test.js` invariants. |
| R-6 | Leave `survive.css` and `/survive` templates and scripts untouched so `/survive` keeps `#070b10` dark slate chrome, its light mobile toggler icon, and its FFXI interface unchanged. |
| R-7 | Update `nav-signal-dot-style.test.js` for `navbar-dark` and dark `--cb-*` tokens while keeping all removal guards. Update `static/css/README.md` and `static/js/components/README.md` to describe the dark minimalist theme while keeping split stylesheet names. Pass unit tests, feature-map checks, and real-browser desktop (`1280x800`) and mobile (`375x812`) checks on an isolated MongoDB `test` candidate. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `main.css` keeps the Bootstrap WebJar import on line 1, sets `color-scheme: dark`, defines the dark `--cb-*` and Bootstrap `--bs-*` tokens, and contains zero unintended light card backgrounds or grid/wash overlays. `social-preview.html` sets `theme-color` to `#0f1115`. |
| AC-2 | R-2 | Rendered pages show `navbar-dark void-console-nav` with `christopherbell.dev` branding, dark nav surface, light mobile toggler icon, working Tools dropdown, and working mobile menu. DOM and CSS contain zero `Signal Online`, `Void channel / public`, `.void-nav-status-row`, `.void-signal-dot`, `@keyframes voidSignalBlink`, or `.void-brand-mark`. |
| AC-3 | R-3 | `/` renders dark `#0f1115` canvas, `#f3f4f6` ink, seven `.home-tool-card` directory entries (two columns on desktop, one column at `375px`), and zero `.home-tool-icon`, `.home-tool-arrow`, or `.home-feed-link` elements. |
| AC-4 | R-4 | All checked non-Survive routes in `main.css` render dark body canvas (luminance `< 0.12`) and light ink (luminance `> 0.85`). Visible inputs, cards, tables, alerts, `.btn-outline-dark` buttons, and Canes SVG chart elements avoid bright white backgrounds and unreadable dark-on-dark text. |
| AC-5 | R-5 | `/void/explore`, `/void/topic/testing`, `/wfl`, `/back-office`, and `/shared` render matching flat dark minimalist surfaces in Chrome. `feature-stylesheets.test.js`, `a11y-markup.test.js`, `shared-folder.test.js`, and `music.test.js` pass. |
| AC-6 | R-6 | `/survive` renders `body.survive-page` with `#070b10` background, dark navbar, light mobile toggler icon, and untouched FFXI UI at `1280x800` and `375x812`. `git diff` shows zero edits to `survive.css`. |
| AC-7 | R-7 | `node --check`, `:website:jsTest`, `:website:test`, `:website:bootJar`, and `ops/local/features` unit tests exit `0`. Feature-map runs and Chrome checks pass with zero console errors and zero mobile horizontal overflow. Negative checks confirm invalid ZIP and invalid login alerts still render cleanly on dark. |

## Verification
Run automated suites, the isolated feature-map driver, and real-browser dark contrast checks against a local candidate using disposable MongoDB `test`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `main.css` line 1, `:root` tokens, `color-scheme: dark`, `social-preview.html` `theme-color`, and run a Python color audit over `main.css` and all six split stylesheets. | PASS | `main.css` keeps the Bootstrap 5.3.8 WebJar import on line 1. It sets `color-scheme: dark` and defines dark `--cb-*` and `--bs-*` tokens (including `--bs-link-color-rgb: 79, 209, 197`). Light card backgrounds and borders are cleared. `social-preview.html` sets `theme-color` to `#0f1115`. |
| AC-2 | Run updated `nav-signal-dot-style.test.js` inside `:website:jsTest`. Check `navbar-dark`, removal guards, dark nav luminance, Tools dropdown, and mobile menu in Chrome. | PASS | `nav-signal-dot-style.test.js` passed inside `:website:jsTest` (512/512). Chrome confirmed `navbar-dark void-console-nav`, `christopherbell.dev` branding, dark nav bar, openable Tools dropdown and mobile menu, and zero `Signal Online`, `Void channel`, `.void-nav-status-row`, `.void-signal-dot`, or `.void-brand-mark`. |
| AC-3 | Inspect `/` screenshots at `1280x800` and `375x812`. Confirm seven `.home-tool-card` entries, dark surfaces, zero icons/arrows/bottom link, and zero mobile overflow. | PASS | Chrome confirmed `/` renders `rgb(15, 17, 21)` canvas, `rgb(243, 244, 246)` ink, seven `.home-tool-card` directory entries (two columns desktop, one column mobile), zero icons, arrows, or `.home-feed-link`, and zero overflow at `375x812`. Visual PNG inspection confirmed crisp dark layout. |
| AC-4 | Run Chrome dark luminance, white-surface leak, and control-contrast checks across public, auth, bare-body, 404, and authenticated routes. Inspect captured PNG screenshots visually. | PASS | Chrome passed all desktop, auth, bare-body, 404, and mobile checks with dark canvas and light ink. Zero white-background leaks or contrast failures appeared across headings, links, inputs, buttons, filter pills, and avatars. Visual inspection fixed low-contrast avatars, filter pills, the login link, and the VIN border on `c700efd4`. |
| AC-5 | Run `:website:jsTest` (`feature-stylesheets.test.js`, `a11y-markup.test.js`, `shared-folder.test.js`, `music.test.js`). Verify `/void/explore`, `/void/topic/testing`, `/wfl`, `/back-office`, and `/shared` in Chrome and inspect screenshots. | PASS | `:website:jsTest` passed 512/512. Chrome verified matching dark minimalist surfaces on `/void/explore`, `/void/topic/testing`, `/wfl`, `/back-office`, Command Center, and `/shared`. Limit: `/music` live route requires `-MusicMediaToolsRoot` (unavailable locally); `music.css` and `site-media-player.css` passed `music.test.js` and hex audit. |
| AC-6 | Confirm `git diff` leaves `survive.css` untouched. Verify `/survive` at `1280x800` and `375x812` in Chrome (`rgb(7, 11, 16)` bg, light toggler icon) and inspect screenshots. | PASS | `git diff origin/main..HEAD` shows zero edits to `survive.css` or `/survive` templates and scripts. Chrome verified `/survive` at `1280x800` and `375x812` with `rgb(7, 11, 16)` background, dark navbar, light mobile toggler icon, and untouched FFXI UI. |
| AC-7 | Run `node --check`, `:website:jsTest`, `:website:test`, `:website:bootJar`, `ops/local/features` unit tests, available feature-map groups, Chrome checks, and malformed ZIP / invalid login checks. Inspect candidate logs and verify zero listeners remain after stop. | PASS | `node --check`, Python `ops/local/features` (6/6), `:website:jsTest` (512/512), `:website:test`, and `:website:bootJar` exited `0`. Feature map passed 10/10 available groups (13/13 cases). `dark-theme-ui` and Break-It ZIP/login checks passed with zero unexpected errors. Zero listeners remained on ports `57273` and `57272` after cleanup. |

## Architecture

### Current Architecture
- `nav.js` renders one flat `navbar-light` bar branded `christopherbell.dev`.
- `social-preview.html` sets `theme-color` to `#fafafa`.
- `main.css` defines light `--cb-*` tokens (`#fafafa`, `#ffffff`, `#111827`, `#0f766e`) and mixes them with hardcoded light hex values.
- Six dedicated feature stylesheets hardcode white and near-white panels.
- `survive.css` overrides `body.survive-page`, its navbar, and its mobile toggler icon to dark slate.

```mermaid
flowchart TD
    Templates["Thymeleaf Templates"] --> Nav["nav.js (navbar-light)"]
    Templates --> MainCSS["main.css (Light --cb-* + Hardcoded Light)"]
    MainCSS --> FeatureCSS["Six Feature CSS (Light Panels)"]
    MainCSS --> SurviveCSS["survive.css (Dark FFXI Isolation)"]
```

### New Architecture
- `nav.js` renders the same flat single-row `christopherbell.dev` bar with `navbar-dark`.
- `social-preview.html` sets `theme-color` to `#0f1115`.
- `main.css` defines `color-scheme: dark`, dark `--cb-*` tokens, Bootstrap 5.3.8 `--bs-*` dark overrides, dark `body:not(.survive-page)` control rules, and dark surface conversions across every page family.
- Six feature stylesheets use matching `#0f1115`, `#161a20`, `#1e232b`, `#262c36`, `#f3f4f6`, `#4fd1c5`, and `#0f766e` values.
- `survive.css` remains unchanged and keeps `/survive` isolated.

```mermaid
flowchart TD
    Templates["Thymeleaf Templates"] --> Nav["nav.js (navbar-dark)"]
    Templates --> MainCSS["main.css (Dark --cb-* & --bs-* Tokens)"]
    MainCSS --> FeatureCSS["Six Feature CSS (Dark Minimalist)"]
    MainCSS --> SurviveCSS["survive.css (Unchanged Dark FFXI)"]
```

#### Impact
- Visitors get a calm, flat dark minimalist site with crisp readability and low glare.
- Solid buttons use `#0f766e` with `#f9fafb` text instead of light `#4fd1c5` with white text.
- Backend APIs, data, `/thebell` archives, and `/survive` gameplay remain unchanged.

## Assumptions
- The spoke checkout `C:\Users\Christopher\Developer\christopherbell.dev` starts clean on `origin/main` at `34f22606770058ea4c662e18e75f713296cc5db9`.
- Disposable MongoDB `test` runs locally through `ops/local/Start-Candidate.ps1`.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` is verified via `music.test.js` and static audit.

## Risks
- Hardcoded light hex colors inside `main.css` can leave bright white boxes or dark-on-dark text. Mitigate this with a Python hex audit plus automated and visual browser checks.
- Using `#4fd1c5` as a solid button fill with white text gives poor contrast; mitigate by using `--cb-accent-fill: #0f766e` for solid fills.
- Regex checks in `a11y-markup.test.js`, `feature-stylesheets.test.js`, and `shared-folder.test.js` can break on selector edits; mitigate by running `:website:jsTest`.
- Changing `nav.js` to `navbar-dark` can affect `/survive` nav appearance; mitigate by inspecting `/survive` desktop and mobile screenshots.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable test report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-21` for project `christopherbell-dev`.
- Follow-up user request: the site is too bright, switch to the dark minimalist option.
- Pre-edit spec review (`dark-theme-spec-reviewer`): `ready` with zero blockers. Added note to broaden `.btn-dark` to `body:not(.survive-page)` for `error/404.html` and `vin-decoder.html`, use `--cb-ink-secondary` on `--cb-surface-subtle`, add `--music-accent-fill`, and explicitly override `.form-select` chevron and `.btn-close` filter.
- Visual review caught low-contrast white text on `#4fd1c5` filter pill and avatar circles, Bootstrap blue link color on `/login`, and light `#dee2e6` border on `/vin-decoder`. Fixed in commit `c700efd4cfaf0da7984c37cb2828a4d1f4aaa546` and re-verified.
- Combined independent review (`Dark Theme Combined Reviewer`): `ready` with zero blockers on `c700efd4cfaf0da7984c37cb2828a4d1f4aaa546`. Minor non-blocking notes recorded for future cleanup (`main.css:2945` overridden white shadow ring, notification checkbox accent tint).
- Published [PR #1670](https://github.com/azurras/christopherbell.dev/pull/1670) at verified head `c700efd4cfaf0da7984c37cb2828a4d1f4aaa546`. Required CI passed and PR squash-merged as `c2d331cbcc3b60ca497cc08290dea9157877e6e3`. Production readback confirmed live revision `c2d331cbcc3b60ca497cc08290dea9157877e6e3`.
