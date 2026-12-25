# Spec: Light dark and system theme toggle

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `theme-toggle-spec-reviewer` (`910924492ce1bcc779706186354d3b79d39be5b2739f982708c296bb202b3ee3`)
- **Revision:** `424c69282ecbfc0a18625dadbf89bb280d3cf8a6`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/theme-toggle-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
PR #1670 shipped the dark minimalist palette and Delivery 1 tokenized split stylesheets onto `--cb-*`. Visitors still cannot switch between dark, light, and system themes.

- Visitors who prefer light mode in bright rooms have no site toggle.
- `nav.js` hardcodes `navbar-dark`, which would hide the mobile menu icon on a light header.
- Strict CSP (`script-src 'self'`) prohibits inline theme-boot scripts, so theme loading needs an external synchronous script.
- A few minor dark-token contrast notes remain from Delivery 1 (`shared-folder.css`, `site-media-player.css`, `music.css`, and raw hex literals in `back-office.css`, `messages.css`, and `tools.css`).

## Goals
- Add a CSP-safe zero-FOUC theme init script supporting `dark`, `light`, and `system` modes (`R-1`).
- Define `:root[data-theme="light"]` tokens and resolve remaining raw hex literals and Delivery 1 warnings (`R-2`).
- Add one quiet `Dark` / `Light` / `System` toggle button in `nav.js` that syncs `navbar-dark` and `navbar-light` (`R-3`).
- Keep `/survive` (`survive.css`) and `/thebell` (`thebell.css`) visually isolated and untouched (`R-4`).
- Keep `app.js` static bundle size well within the `86,434`-byte budget (`R-5`).
- Add unit tests and verify dark, light, system emulation, reload persistence, and `/survive` isolation in Chrome (`R-6`).

## Non-Goals
- Do not change Java backend code, REST APIs, database schemas, or routes.
- Do not modify `survive.css`, `thebell.css`, or their templates.
- Do not add inline `<script>` tags or weaken the Content Security Policy.
- Do not add npm packages or frontend frameworks.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Create `static/js/theme-init.js` (plain synchronous script, zero inline JS). Read `localStorage.getItem('cbellTheme')` (`dark`, `light`, `system`; default `dark`). Resolve `system` via `matchMedia('(prefers-color-scheme: light)')`. Set `html[data-theme-mode]`, `html[data-theme]`, and update `<meta name="theme-color">` (`#0f1115` dark, `#fafafa` light; guard if missing). Load it in `templates/fragments/social-preview.html` (after `<meta name="theme-color">`), `error/404.html`, and `void/topic.html` only. |
| R-2 | Add `:root[data-theme="light"]:not(:has(body.survive-page))` in `main.css` with `color-scheme: light` and full light `--cb-*` tokens (`#fafafa`, `#ffffff`, `#f3f4f6`, `#111827`, `#4b5563`, `#6b7280`, `#e5e7eb`, `#d1d5db`, `#0f766e`, `#115e59`, `#f0fdfa`, `#99f6e4`). Include light semantic tokens (`--cb-danger: #b91c1c`, `--cb-warning: #92400e`, `--cb-success: #166534`, plus matching soft and border tokens). Set `--bs-link-color-rgb: 15, 118, 110`, `--bs-link-hover-color-rgb: 17, 94, 89`, dark `.form-select` chevron `#4b5563`, and `.btn-close { filter: none; }`. Replace `#fca5a5` hover colors in `main.css` and `whats-for-lunch.css` with `var(--cb-danger)`. Style `.theme-toggle-btn` cleanly. Address Delivery 1 notes: use `--cb-ink-secondary` for hovered muted rows in `shared-folder.css` and `site-media-player.css`, use `--cb-bg` for `.music-sidebar, .music-activity` in `music.css`, and replace remaining raw hexes in `back-office.css`, `messages.css`, and `tools.css` with `--cb-*` tokens. |
| R-3 | Create `static/js/lib/theme.js` with pure exports: `THEME_STORAGE_KEY`, `VALID_THEMES`, `normalizeThemeMode`, `resolveTheme`, `nextThemeMode`, `applyTheme`, and `subscribeSystemThemeChanges`. Render one accessible `.theme-toggle-btn` in `nav.js` on non-Survive pages cycling `dark -> light -> system -> dark`. Sync `<nav>` between `navbar-dark` and `navbar-light` dynamically. Listen to `matchMedia` changes when mode is `system`, and clean up in `disconnectedCallback()`. |
| R-4 | Omit `.theme-toggle-btn` on `body.survive-page`. Leave `survive.css` and `thebell.css` untouched. Verify `/survive` stays `#070b10` dark with its light mobile toggler icon even when `cbellTheme` is `light`. |
| R-5 | Keep `app.js` static import graph within `86,434` raw bytes (`app-entry-budget.test.js`). |
| R-6 | Add `website/src/test/js/theme.test.js` covering default dark, cycling, invalid storage fallback, `system` resolution, `theme-color` updates, and nav class sync. Update `nav-signal-dot-style.test.js`, `static/css/README.md`, and `static/js/components/README.md`. Verify dark, light, system emulation, reload persistence, contrast, and zero mobile overflow in Chrome. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `theme-init.js` loads in `<head>` on site and bare-body pages with zero inline JS or CSP errors. Default load resolves to `dark`; `localStorage` persists across reloads. |
| AC-2 | R-2 | `:root[data-theme="light"]:not(:has(body.survive-page))` renders `#fafafa` canvas, `#111827` ink, dark `.form-select` chevron, and readable contrast across `main.css` and split feature stylesheets with zero leftover dark boxes on light pages. Light semantic tokens and hover states are legible. Delivery 1 hover/sidebar warnings are fixed. |
| AC-3 | R-3 | Clicking `.theme-toggle-btn` cycles `dark -> light -> system -> dark` and updates `data-theme`, `theme-color`, and `navbar-dark`/`navbar-light`. `system` mode reacts live to OS color-scheme changes. |
| AC-4 | R-4 | `/survive` omits `.theme-toggle-btn` and renders `rgb(7, 11, 16)` dark with light mobile toggler icon even when `cbellTheme=light`. `survive.css` and `thebell.css` have zero edits. |
| AC-5 | R-5 | `app-entry-budget.test.js` passes within `86,434` raw bytes. |
| AC-6 | R-6 | `node --check`, `theme.test.js`, `:website:jsTest`, `:website:test`, `:website:bootJar`, Python unit tests, 10 feature-map groups, and dual dark/light Chrome verification pass with zero console errors or mobile overflow. |

## Verification
Run automated suites, the feature-map driver, and Chrome dark/light/system verification against a local isolated candidate using disposable MongoDB `test`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `theme-init.js` and template `<script>` tags. Verify default dark, zero CSP errors, and reload persistence in Chrome. | PASS | `theme-init.js` loads once in `fragments/social-preview.html` (after `theme-color`), `error/404.html`, and `void/topic.html`. Chrome confirmed default dark (`#0f1115`), reload persistence of `light`, and zero CSP or console errors. |
| AC-2 | Verify light canvas, ink, contrast, zero dark-box leftovers, and Delivery 1 hover/sidebar fixes across Chrome light screenshots and CSS audit. | PASS | `:root[data-theme="light"]:not(:has(body.survive-page))` rendered `#fafafa` canvas and `#111827` ink across all 18 checked desktop and auth routes. Screenshots confirmed clean light surfaces with zero dark-box leftovers. Delivery 1 notes fixed in `shared-folder.css`, `site-media-player.css`, `music.css`, `back-office.css`, `messages.css`, and `tools.css`. |
| AC-3 | Test clicking `.theme-toggle-btn` through `dark -> light -> system -> dark` and `page.emulate_media(color_scheme=...)` live updates in Chrome. | PASS | Chrome verified button cycling `Dark -> Light -> System -> Dark`, `theme-color` updates, dynamic `navbar-dark`/`navbar-light` sync, and live OS `color_scheme` reaction in `system` mode. |
| AC-4 | Navigate to `/survive` with `cbellTheme=light` in Chrome. Confirm `rgb(7, 11, 16)` background, light toggler icon, and no toggle button. Confirm `git diff` leaves `survive.css` and `thebell.css` untouched. | PASS | `git diff origin/main..HEAD` shows zero edits to `survive.css` and `thebell.css`. Desktop and mobile Chrome screenshots confirmed `/survive` stays `rgb(7, 11, 16)` dark with light toggler icon and no `.theme-toggle-btn` when `cbellTheme=light`. |
| AC-5 | Run `app-entry-budget.test.js` inside `:website:jsTest`. | PASS | `app-entry-budget.test.js` passed inside `:website:jsTest` (517/517). |
| AC-6 | Run `node --check`, `:website:jsTest`, `:website:test`, `:website:bootJar`, `ops/local/features` unit tests, 10 feature-map groups, dual-theme Chrome checks, and screenshot visual inspection. | PASS | `node --check`, Python `ops/local/features` (6/6), `:website:jsTest` (517/517), `:website:test`, and `:website:bootJar` exited `0`. All 10 available feature-map groups (13/13 cases) and `theme-toggle-ui` passed with zero listeners left (`63367`, `63366`). Limit: `/music` live route requires `-MusicMediaToolsRoot`. |

## Architecture

### Current Architecture
- `main.css` defines only dark `:root` tokens.
- `nav.js` hardcodes `navbar-dark void-console-nav` with no theme toggle.
- `social-preview.html` hardcodes `theme-color` `#0f1115`.

```mermaid
flowchart TD
    MainCSS["main.css (Dark only)"] --> Nav["nav.js (Hardcoded navbar-dark)"]
    Meta["social-preview.html (#0f1115)"] --> Pages["Templates"]
```

### New Architecture
- `theme-init.js` runs synchronously in `<head>` to set `data-theme-mode`, `data-theme`, and `theme-color` before paint.
- `main.css` keeps dark default tokens and adds `:root[data-theme="light"]` overrides consumed by every split stylesheet.
- `lib/theme.js` owns theme math and storage; `nav.js` renders `.theme-toggle-btn` and keeps `navbar-dark`/`navbar-light` synced.

```mermaid
flowchart TD
    Init["theme-init.js (sync head)"] --> Html["html[data-theme]"]
    ThemeLib["lib/theme.js"] --> Nav["nav.js (.theme-toggle-btn)"]
    Nav --> Html
    Html --> Tokens["main.css (:root dark + [data-theme=light])"]
    Tokens --> SplitCSS["9 Split Feature CSS"]
    Survive["survive.css (Isolated Dark)"]
```

#### Impact
- Visitors can choose Dark, Light, or System with zero flash on load.
- Mobile hamburger icon and browser chrome match the active theme.
- Zero backend or CSP weakening.

## Assumptions
- Delivery 1 (`PR #1671`) merges to `origin/main` before Delivery 2 branches.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` is verified via `music.test.js` and token audit.

## Risks
- Raw hex colors inside `back-office.css`, `messages.css`, or `tools.css` can leave dark boxes in light mode; mitigate with a CSS hex audit and light-mode Chrome checks.
- Adding `lib/theme.js` to `nav.js` grows `app.js` static graph; keep it compact (current headroom is ~19 KB) and verify with `app-entry-budget.test.js`.
- Light `data-theme` on `<html>` can leak into `/survive`; mitigate by scoping light tokens carefully and checking `/survive` with `cbellTheme=light` in Chrome.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 2 of 3 requested improvements.
- Pre-edit spec review (`theme-toggle-spec-reviewer`): `ready` with zero blockers after fixing `R-1` template list (`void/topic.html` added, duplicate tags avoided), scoping `:root[data-theme="light"]:not(:has(body.survive-page))`, adding full light semantic tokens, and replacing `#fca5a5` hover colors.
- Combined code and evidence review (`Theme Toggle Combined Reviewer`): `ready` with zero blockers on commit `424c69282ecbfc0a18625dadbf89bb280d3cf8a6`.
- Spoke PR #1672 passed CI and squash-merged as `1e02c141e69f9fbb13f851d1512eecc7c8777775`. Live production confirmed serving `1e02c14`.
