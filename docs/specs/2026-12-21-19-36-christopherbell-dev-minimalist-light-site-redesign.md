# Spec: Minimalist light site redesign

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spec-reviewer` (`fbc267f74f1e93c86e4188a1b9efaa7fd68389d7a6a7ebae1ccd1c82761659ef`)
- **Revision:** `1e2a5f60da8654a29de4dd0f1a8dee98ab88b825`
- **Last Updated:** `2026-12-21`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/minimalist-light-site-redesign-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The current `christopherbell.dev` interface uses dark console chrome, grid overlays, radial washes, pill links, and photo-overlay hero banners. Visitors see a busy visual layout across the homepage, navigation bar, Void pages, and utility tools.

- The top navigation bar renders two rows, including a `Signal Online` status strip, a blinking `.void-signal-dot`, and a boxed `V` brand mark.
- The homepage shows icon boxes, decorative arrows, and a separate Void link beneath a heavy card grid.
- Shared and feature stylesheets (`main.css`, `void-discovery.css`, `whats-for-lunch.css`, `command-center.css`, `shared-folder.css`, `music.css`, `site-media-player.css`) duplicate dark backgrounds, gradients, and heavy shadows.
- Multiple templates and scripts use dark-only Bootstrap classes (`navbar-dark`, `btn-outline-light`, `table-dark`), bright yellow `btn-warning`, or dark-theme `.btn-outline-dark` overrides that lose contrast on light surfaces.

## Goals
- Apply one clean light minimalist palette with flat surfaces, dark ink, 1px borders, and one slate-teal accent (`R-1`).
- Replace the two-row Void console header with one flat `christopherbell.dev` navigation bar (`R-2`).
- Convert the homepage (`/`) into a quiet typographic two-column directory that includes Void (`R-3`).
- Move Void, account, message, notification, error, and content pages onto the light minimalist shell (`R-4`).
- Move utility tools, Back Office, Command Center, Shared Folder, Music, and the media player onto light surfaces (`R-5`).
- Replace dark-only and off-accent Bootstrap utility classes with light-safe alternatives to prevent unreadable controls (`R-6`).
- Keep the `/survive` FFXI game UI, HUD, canvas, mobile toggler contrast, and dark aesthetic intact (`R-7`).
- Preserve accessibility, responsive layout, stylesheet ownership, and documentation alongside updated regression tests (`R-8`).

## Non-Goals
- Do not change backend API contracts, MongoDB schemas, security rules, or route paths.
- Do not redesign or restyle the `/survive` game panels, HUD, canvas, or FFXI visual theme.
- Do not restyle the archived standalone pages `/thebell` and `/thebell/tony` (which use `thebell.css` without `main.css` or `#nav`).
- Do not add npm packages, frontend frameworks, transpilers, or external font/CDN dependencies.
- Do not remove existing navigation gating for Music, Shared Folder, or Back Office.
- Do not edit unreferenced legacy stylesheets (`blog.css`, `simple.css`).

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Define `:root` minimalist design tokens in `main.css` (`#fafafa` canvas, `#ffffff` surfaces, `#f3f4f6` subtle fills, `#111827` ink, `#4b5563` and `#6b7280` muted ink, `#e5e7eb` borders, `#0f766e` accent). Style base `body` for bare-body templates (`error/404.html`, `photo/usage.html`, `void/login.html`, `void/sign_up.html`). Remove repeating gridlines, radial washes, heavy shadows, and photo-overlay hero banners. Set `theme-color` in `social-preview.html` to `#fafafa`. |
| R-2 | Update `nav.js` and `main.css` to render one flat light `navbar-light` bar branded `christopherbell.dev` (`aria-label="christopherbell.dev home"`). Remove `.void-nav-status-row`, `Signal Online`, `Void channel / public`, `.void-signal-dot`, `@keyframes voidSignalBlink`, `.void-brand-mark`, and pill chrome. Keep plain links for `Tools` (alphabetized, permission-gated), `Void` (`/void`), `Explore` (`/void/explore`), `Messages`, and auth or notification/avatar menus. |
| R-3 | Update `templates/index.html` and `main.css` to render a quiet typographic two-column directory (one column below `640px`). Remove icon boxes (`.home-tool-icon`), decorative arrows (`.home-tool-arrow`), and the bottom `.home-feed-link`. Include `/void` directly inside `.home-tools-grid` alongside the six tools, preserving `.home-tool-card` class hooks. |
| R-4 | Style `/void`, `/void/explore`, `/void/topic/{topic}`, `/void/login`, `/void/signup`, `/p/{id}`, `/u/{username}`, `/profile`, `/messages`, and `/notifications` on light minimalist surfaces. Style `/report`, `/blog`, `/photos`, `/photos/usage`, `/login`, `/signup`, `/forgot-password`, `/reset-password`, and 404/vanished pages in `main.css` and `void-discovery.css`. |
| R-5 | Style `/wfl`, `/wfl/restaurants/{id}`, `/wfl/favorites`, `/wfl/top-liked`, `/canes-box-tracker`, `/vin-decoder`, `/zip-coordinates`, `/site-monitor`, `/back-office`, Command Center, `/shared`, `/music`, and the persistent site media player shell/bar on light minimalist surfaces. Keep feature-only selectors inside their dedicated stylesheets. |
| R-6 | Replace dark-only Bootstrap classes (`navbar-dark`, `btn-outline-light`, unreadable `btn-light`, `table-dark`) and competing `btn-warning` accents (`nav.js`, `music.js`, `shared-folder.js`) with light-safe classes (`navbar-light`, `btn-outline-secondary`, `table`, or `#0f766e` accent). Fix `.void-shell-page .btn-dark` and `.void-shell-page .btn-outline-dark` contrast overrides in `main.css`. Add defensive `body:not(.survive-page) .btn-outline-light` styling in `main.css`. |
| R-7 | Isolate `/survive` in `survive.css` with `#070b10` dark background, dark footer, and dark minimal navbar. Restore light-on-dark `.navbar-toggler` and `.navbar-toggler-icon` styling. Leave Survive game panels, HUD, canvas, and FFXI styles unchanged. |
| R-8 | Preserve visible `:focus-visible` states and zero horizontal overflow at `375px`. Keep `a11y-markup.test.js`, `feature-stylesheets.test.js`, and `public-content.test.js` invariants (Bootstrap WebJar import on line 1, `var(--lunch-void-teal)` in `whats-for-lunch.css`). Invert `nav-signal-dot-style.test.js` into a removal guard, update `nav-messages-link.test.js`, and update `static/css/README.md` and `static/js/components/README.md`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `main.css` defines `--cb-*` light tokens, base `body` light styling, and removes gridlines, diagonal washes, and photo-overlay hero rules. Non-Survive `main.css` pages (excluding `/thebell` archives) render light `#fafafa` or `#ffffff` backgrounds with `#111827` primary ink. |
| AC-2 | R-2 | Top navigation renders one flat light bar branded `christopherbell.dev` with `Tools`, `Void`, `Explore`, `Messages`, and account controls. DOM and CSS contain no `Signal Online`, `Void channel / public`, `.void-nav-status-row`, `.void-signal-dot`, `@keyframes voidSignalBlink`, or `.void-brand-mark`. |
| AC-3 | R-3 | Homepage (`/`) shows a compact heading and flat two-column directory (one column at `375px`). `.home-tools-grid` lists `/void` and six tools without `.home-tool-icon`, `.home-tool-arrow`, or `.home-feed-link`. |
| AC-4 | R-4 | All Void, discovery, topic, thread, auth, `/void/login`, `/void/signup`, profile, messages, notifications, report, blog, `/photos`, `/photos/usage`, and 404/vanished routes render dark-on-light content with working flows and zero console errors. |
| AC-5 | R-5 | WFL, Canes Box Index, VIN Decoder, ZIP Coordinates, and Website Monitor render light minimalist surfaces. Back Office, Command Center, Shared Folder, Music, and the media player shell/bar also render light surfaces. `feature-stylesheets.test.js` passes. |
| AC-6 | R-6 | No template or JS file in scope retains `navbar-dark`, `table-dark`, unreadable `btn-outline-light`, or off-accent `btn-warning` on light surfaces. `.btn-dark` and `.btn-outline-dark` overrides in `main.css` maintain readable contrast on light surfaces. |
| AC-7 | R-7 | `/survive` renders `body.survive-page` with `#070b10` dark background, dark footer, dark minimal top bar, and visible light mobile toggler icon. FFXI game panels, HUD, and canvas stay intact. |
| AC-8 | R-8 | `node --check`, `:website:jsTest`, `:website:test`, `:website:bootJar`, and `ops/local/features/test_features.py` exit `0`. Mobile `375px` viewports show zero horizontal overflow on checked routes. Updated tests and READMEs match the shipped UI. |

## Verification
Run automated suites, the isolated feature-map driver, and real browser checks against a locally started candidate using disposable MongoDB `test`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `main.css` tokens, bare-body styles, and `social-preview.html` `theme-color`. Verify computed body background and ink color on rendered pages in a real browser. | PASS | `main.css` defines `--cb-*` tokens, bare-body light colors, and zero `images/photos`, `#f4f0e8`, or `#fffdf8` rules. `social-preview.html` sets `theme-color` `#fafafa`. Chrome confirmed `rgb(250, 250, 250)` background and `rgb(17, 24, 39)` ink on all 37 non-Survive desktop, auth, 404, and mobile checks. |
| AC-2 | Run inverted `nav-signal-dot-style.test.js` and `nav-messages-link.test.js`. Verify navbar DOM, dropdowns, mobile toggler, and removal of status row in a browser. | PASS | Both JS tests passed inside `:website:jsTest` (511/511). Chrome confirmed `navbar-light`, `christopherbell.dev` brand, openable Tools dropdown and mobile menu, and zero status row, blinking dot, brand mark, `Signal Online`, or `Void channel` text. |
| AC-3 | Run `ViewControllerTest.homePageRendersPublicTools`. Inspect `/` at `1280x800` and `375x812` for seven directory items, zero icons/arrows, and `.home-tool-card[href="/zip-coordinates"]`. | PASS | `ViewControllerTest` passed in `:website:test`. Chrome desktop and mobile screenshots confirmed compact heading, seven `.home-tool-card` directory entries including `/void`, zero `.home-tool-icon`, `.home-tool-arrow`, or `.home-feed-link`, and `.home-tool-card[href="/zip-coordinates"]` passed in feature map `Tools`. |
| AC-4 | Run feature map cases (`social`, `account`, `messages`, `notifications`, `content`) and verify bare-body routes (`/void/login`, `/void/signup`, `/photos/usage`, `/404`) and zero console errors in a browser. | PASS | Feature map passed: `Content` (2/2), `Account` (2/2), `Void` (1/1), `Messages` (1/1), `Notifications` (1/1). Chrome verified all Void, discovery, topic, auth, bare-body, profile, messages, notifications, blog, photos, and 404 routes rendered light with zero unexpected console errors. |
| AC-5 | Run `feature-stylesheets.test.js` and feature map cases (`tools`, `lunch`, `admin`, `shared`, `music`). Inspect rendered light surfaces and charts in a browser. | PASS | `feature-stylesheets.test.js` passed (511/511 `:website:jsTest`). Feature map passed: `Tools` (1/1), `Lunch` (1/1), `Administration` (1/1), `Shared folder` (1/1). Chrome verified `/wfl`, `/canes-box-tracker`, `/vin-decoder`, `/zip-coordinates`, `/site-monitor`, `/back-office`, and `/shared`. Limit: `/music` live route requires `-MusicMediaToolsRoot` (not installed here); `music.css`, `music.js`, and `site-media-player.css` passed `music.test.js` and static review. |
| AC-6 | Scan templates and JS for `navbar-dark`, `btn-outline-light`, `btn-warning`, and `table-dark`. Inspect rendered `.btn-dark`, `.btn-outline-dark`, tables, and SVG charts for contrast in a browser. | PASS | Scan confirmed zero `navbar-dark`, `table-dark`, `btn-outline-light`, or `btn-outline-warning` in templates/JS; only semantic danger-zone `RESTART_SITE` keeps `btn-warning`. `main.css` overrides `.btn-dark`, `.btn-primary`, `.btn-outline-dark`, `.btn-outline-warning`, `.text-warning`, and `body:not(.survive-page) .btn-outline-light`. Chrome screenshots confirmed readable contrast across buttons, WFL warning label, tables, and Command Center sparklines. |
| AC-7 | Run feature map cases (`target`, `party`) and inspect `/survive` computed background, navbar, mobile toggler icon visibility, footer, and game panels at `1280x800` and `375x812`. | PASS | Feature map `Survive` passed (2/2). Chrome verified `/survive` at `1280x800` and `375x812`: `rgb(7, 11, 16)` dark background, `rgb(233, 235, 228)` ink, dark navbar, visible light `.navbar-toggler-icon` stroke, dark footer, and untouched FFXI UI. |
| AC-8 | Run `node --check` on touched JS, `:website:jsTest`, `:website:test`, `:website:bootJar`, `test_features.py`, and `375px` overflow checks. Inspect `candidate.out.log` and `candidate.err.log`. | PASS | All touched JS `node --check` checks exited `0`. `test_features.py` passed 6/6. `:website:jsTest` (512/512), `:website:test`, and `:website:bootJar` exited `0` on `1e2a5f60`. All 11 mobile `375x812` routes had zero horizontal overflow; Void guest buttons sit cleanly without wrapping. Zero listeners remained after cleanup. |

## Architecture

### Current Architecture
- `nav.js` renders a two-row dark Void console navbar (`Signal Online` status bar, blinking dot, boxed `V` mark, pill links).
- `templates/index.html` renders a dark hero and card grid with icon boxes, arrows, and a separate `/void` link.
- `main.css` and six feature stylesheets apply dark slate backgrounds, repeating gridlines, radial washes, and photo-overlay heroes globally.
- `survive.css` layers FFXI game styling on top of `void-shell-page`.

```mermaid
flowchart TD
    Templates["Thymeleaf Templates"] --> Nav["nav.js (2-row Void Console)"]
    Templates --> MainCSS["main.css (Dark Grid & Photo Heroes)"]
    MainCSS --> FeatureCSS["Feature CSS (Dark Themes)"]
    MainCSS --> SurviveCSS["survive.css (FFXI Game UI)"]
```

### New Architecture
- `main.css` defines shared `--cb-*` light minimalist tokens, base `body` styling, and flat light shell rules with no grid overlays or hero photos.
- `nav.js` renders one flat light `navbar-light` bar branded `christopherbell.dev` with `Tools`, `Void`, `Explore`, `Messages`, and account menus.
- `templates/index.html` renders a quiet typographic two-column directory including `/void` and the six tools without icons or arrows.
- Six feature stylesheets adopt light minimalist surfaces while keeping single-file selector ownership.
- `survive.css` overrides `body.survive-page`, its navbar, mobile toggler icon, and footer back to dark slate so `/survive` stays untouched.

```mermaid
flowchart TD
    Templates["Thymeleaf Templates"] --> Nav["nav.js (1-row Light Bar)"]
    Templates --> Tokens["main.css (--cb-* Light Tokens)"]
    Tokens --> FeatureCSS["Feature CSS (Light Surfaces)"]
    Tokens --> SurviveOverride["survive.css (Dark Shell & Toggler Override)"]
```

#### Impact
- Visitors get a calm, readable light interface with less chrome across desktop and mobile viewports.
- Backend endpoints, database data, auth rules, `/thebell` archives, and `/survive` gameplay remain unchanged.
- Existing tests asserting dark router-dot markup or the `Feed` nav label require targeted updates.

## Assumptions
- The primary spoke checkout `C:\Users\Christopher\Developer\christopherbell.dev` starts clean on `origin/main` commit `042af219a72c9af88303203547bd46a69be841af`.
- `ops/local/Start-Candidate.ps1` and `ops/local/Invoke-Gradle.ps1` can launch an isolated MongoDB `test` candidate on this Windows host.
- Existing `.home-tool-card` class hooks remain on homepage links for `ops/local/features/workflows.py`.

## Risks
- Stale dark rules or `.btn-outline-dark` overrides inside `main.css` can cause unreadable text; mitigate with systematic search and real browser inspection.
- Exact regex assertions in `a11y-markup.test.js`, `feature-stylesheets.test.js`, and `public-content.test.js` can fail if selectors move or reformat; mitigate by running `:website:jsTest` after edits.
- Switching `nav.js` to `navbar-light` darkens the Bootstrap hamburger icon on `/survive`; mitigate with explicit light-stroke/inverted `.navbar-toggler-icon` styling in `survive.css` and `375px` browser verification.
- Changing `/void` nav label from `Feed` to `Void` affects `nav-messages-link.test.js`; mitigate by updating that test assertion while keeping all route/gating checks.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Local test report matches the verified commit and spec fingerprint.
- [x] Spoke PR passes required CI, merges at the verified head, and confirms live deployment readback.
- [x] Spec is validated against the retained reviewed copy and published to Builder `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-21` for project `christopherbell-dev`.
- Prior draft fingerprint `56be5a9a85027767d3d49ef7cc0cabb93484345e7f6412fcf15f2b2210809880` revised after independent review requested 3 blockers and 5 warnings.
- User confirmed clean light minimalist palette, site-wide scope excluding `/survive`, single flat `christopherbell.dev` navbar, and quiet two-column homepage directory including Void.
- Combined independent review (`9504be73`) returned `changes-requested` on `de249dcf` (1 blocker `B-1` for `btn-outline-warning` and 4 warnings `W-1`–`W-4`). All were fixed in `7f51bed39ce5eff5faaf68c9e23af5322ba9d97a`; re-review returned `ready` (0 blockers, 0 warnings).
- PR #1668 (`https://github.com/azurras/christopherbell.dev/pull/1668`) was updated with `main` commit `8ede8589` (PR #1667), producing merge candidate `1e2a5f60da8654a29de4dd0f1a8dee98ab88b825`. Local Gradle (`512/512` jsTest), feature map (`13/13`), Chrome UI (`39/39`), preflight, and merge-commit re-review (`ready`, `0` blockers) all passed.
- Merged via squash as `34f22606770058ea4c662e18e75f713296cc5db9`. Post-merge CI Build rerun (`50953535045`) requested after an initial failure. Live production readback confirmed `https://www.christopherbell.dev/actuator/info` serves `34f2260`.
- Follow-up note: `templates/index.html` still describes Void as a temporary 24-hour feed (pre-PR #1667 wording). That copy can be refreshed in a small follow-up PR.
