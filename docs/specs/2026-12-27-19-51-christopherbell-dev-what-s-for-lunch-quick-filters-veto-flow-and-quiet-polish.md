# Spec: What's For Lunch quick filters, veto flow, and Quiet polish

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`bfff441381c2fb843fec48d4c0b5c09057ab6bde353b4678fec32b507547ed9b`)
- **Revision:** `a50cc9f06a875edbadc81e398fa0c552bce4fea0`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\wfl-upgrade\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Diners using `/wfl` cannot filter picks quickly by distance, cuisine, or price tier without opening the secondary Filters tab. They also cannot veto a rejected pick during a browser session to avoid seeing repeats.

- The `/wfl` console hides radius and cuisine controls inside the tabbed `Filters` panel.
- Both `RestaurantService.ALLOWED_NEARBY_LUNCH_RADII_MILES` and `RADIUS_OPTIONS` in `whats-for-lunch.js` omit `3` miles.
- Clicking `Try 3 more` has no session-scoped veto memory, so rejected spots repeat.
- Optional restaurant fields such as price tier are absent on current backend records and need safe handling.
- Visual polish across `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}` lacks consistent hairline dividers and serif editorial rhythm.

## Goals
- Add one-tap quick filters for distance, dynamic cuisine chips, and optional price tier on `/wfl` (`R-1`, `R-2`).
- Support `3` miles in backend validation and frontend `RADIUS_OPTIONS` without breaking saved `15` or `20` mile preferences (`R-1`).
- Add a session-scoped veto list with clear solo, host, and read-only session behavior (`R-3`).
- Apply cohesive Quiet Japanese editorial polish across `.lunch-page` surfaces in dark and light modes (`R-4`).
- Keep MongoDB collection manifests, migrations, and existing WFL APIs backwards compatible (`R-5`).
- Prove all filter, veto, layout, and backend contracts with unit tests and isolated local Playwright verification (`R-6`).

## Non-Goals
- Do not modify `DomainCollectionManifest.java` or any migration `V001` through `V015`.
- Do not invent synthetic price-tier values on backend restaurant records.
- Do not alter shared-session server persistence to store browser-local vetoes.
- Do not modify unrelated pages, stylesheets, READMEs outside owned paths, or the primary spoke checkout.
- Do not add npm dependencies or build tooling.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `/wfl` shows quick distance pills for `1`, `3`, `5`, and `10` miles. `RestaurantService` and `RADIUS_OPTIONS` accept `1, 3, 5, 10, 15, 20` miles and preserve saved `15` or `20` mile defaults. |
| R-2 | `/wfl` derives client-side cuisine chips from unfiltered `currentPicks` split on delimiter punctuation, keeps `Any` visible, and leaves `selectedCuisines` untouched. Price tier (`Any`, `$`, `$$`, `$$$`) keeps all picks when price data is missing. |
| R-3 | `/wfl` stores vetoed IDs in `sessionStorage` (`cbellWflVetoedIds:v1`) with `N vetoed` count and `Reset vetoes`. Anonymous solo hides vetoed picks locally; active session hosts keep 3-pick server updates; archived and non-host sessions hide veto controls. |
| R-4 | `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}` share `.lunch-page` Quiet Japanese serif titles, hairline dividers, tabular rank numerals, and `--cb-*` tokens with zero horizontal overflow at `390x844`. |
| R-5 | Existing anonymous sessions, shared sessions, voting, favorites, freshness, and `main.css` / `whats-for-lunch.css` stylesheet contracts remain intact. |
| R-6 | Pure helpers in `lib/wfl-ui.js`, `RestaurantService` radius validation, and WFL browser flows pass unit tests, incremental `:website:check :website:bootBuildInfo :website:bootJar`, and isolated MongoDB `test` Playwright verification. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Backend accepts `3` miles, updates its error text, and rejects `2` miles. Distance pills filter client-side when origin coordinates exist and re-fetch with `radiusMiles` for ZIP origins. Saved `15` or `20` mile values stay active without resetting. |
| AC-2 | R-2 | Cuisine chips list unique normalized values from unfiltered `currentPicks` split on comma, semicolon, slash, or pipe. `Any` clears quick cuisine filtering without mutating `selectedCuisines`. Price tier `Any` keeps all picks when price data is absent, while `$`, `$$`, and `$$$` filter matching records when present. |
| AC-3 | R-3 | Anonymous solo `Veto / Spin again` saves the ID to `sessionStorage`, hides it locally, and updates `N vetoed`. Reload and draws skip vetoed IDs, showing a calm empty state when all are vetoed. `Reset vetoes` clears storage and restores `currentPicks`. Active session hosts attempt bounded 3-pick server replacements; archived and non-host views hide veto buttons. |
| AC-4 | R-4 | `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}` render Quiet serif headings, hairline dividers, and warm tokens. All four routes have zero horizontal overflow at `1440x900` and `390x844` in dark and light themes. |
| AC-5 | R-5 | All existing WFL Java and JavaScript tests pass. `DomainCollectionManifest.java` and migrations `V001`..`V015` stay untouched. `whats-for-lunch.css` keeps zero legacy teal/blue colors and preserves `background-color: transparent;`. |
| AC-6 | R-6 | Incremental `:website:check :website:bootBuildInfo :website:bootJar` passes. Isolated MongoDB `test` Playwright passes with zero console errors across all four WFL routes. Screenshots are inspected via `read_file` and teardown leaves zero listeners. |

## Verification
Run unit checks, full incremental Gradle verification, and isolated Playwright browser checks against the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `RestaurantServiceTest` for `3` mile accept and `2` mile reject, plus `wfl-ui.test.js` haversine distance and pill active-state cases. | PASS | `RestaurantServiceTest` accepted `3` miles and rejected `2` miles. `wfl-ui.test.js` passed haversine checks. Playwright toggled `1 mi` to `10 mi` cleanly. |
| AC-2 | Run `wfl-ui.test.js` for unfiltered cuisine chip extraction, `Any` reset, missing price fields, and present price-tier matching (`$`, `$$`, `$$$`). | PASS | `wfl-ui.test.js` verified delimiter split, `Any` reset, XSS escaping, and price filtering. Live `/wfl` kept all 3 picks on `Any` with unavailable hint. |
| AC-3 | Run `wfl-ui.test.js` for `sessionStorage` veto persistence, corrupt storage fallback, solo/host/archived eligibility rules, empty state, and reset; verify live veto/reload/reset in Playwright. | PASS | `wfl-ui.test.js` passed persistence, storage errors, eligibility, and reset. Live `/wfl` vetoed 1 card (`1 vetoed`), persisted on reload, and restored 3 cards. |
| AC-4 | Capture and inspect Playwright screenshots via `read_file` for `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}` (dark/light, `1440x900` and `390x844`) plus assert `scrollWidth <= innerWidth`. | PASS | All 16 overflow checks passed (`1440==1440`, `390==390`) on 4 routes and both themes. Inspected screenshots confirm serif headings, hairlines, tabular ranks, and Quiet tokens. |
| AC-5 | Run full `:website:check :website:bootBuildInfo :website:bootJar` including `feature-stylesheets.test.js` and `git diff --stat` confirming zero schema or manifest edits. | PASS | Incremental `:website:check :website:bootBuildInfo :website:bootJar` passed exit 0. Only 7 owned files changed, with zero edits to `DomainCollectionManifest.java` or `V001`..`V015`. |
| AC-6 | Run isolated `Start-Candidate.ps1 -WithTestAdministrator`, execute Playwright using shared `.venv`, record run evidence, and confirm `Stop-Candidate.ps1` leaves zero listeners. | PASS | Isolated MongoDB `test` Playwright passed with 0 console errors, 0 failed requests, and 16 screenshots. `Stop-Candidate.ps1` left 0 listeners on both ports. |

## Architecture

### Current Architecture
- `RestaurantService` allows radii `1, 5, 10, 15, 20` miles and returns `RestaurantDetail` without price fields.
- `whats-for-lunch.js` (`1,216` lines) sets `currentLocation = null` on ZIP submit and auto-creates an active shared session for logged-in 3-pick draws.
- `wfl-ui.js` holds pure helpers for secondary navigation, address lines, cuisine formatting, and vote summaries.
- `whats-for-lunch.css` scopes many Quiet styles to `.lunch-void-page`, while `wfl-list.html` uses only `.lunch-page`.

```mermaid
flowchart TD
    Templates["whatsforlunch.html / wfl-list.html / restaurant.html"] --> Scripts["whats-for-lunch.js / wfl-list.js / restaurant-profile.js"]
    Scripts --> WflUi["lib/wfl-ui.js"]
    Scripts --> Api["RestaurantController -> RestaurantService"]
    Api --> Store["MongoDB restaurants & votes"]
```

### New Architecture
- `RestaurantService` and `RADIUS_OPTIONS` allow radii `1, 3, 5, 10, 15, 20` miles, keeping `15` miles default.
- `lib/wfl-ui.js` owns pure quick-filter helpers, `sessionStorage` veto persistence, session-eligibility rules, and compact quick-bar / veto markup builders so `whats-for-lunch.js` stays minimal.
- Distance pills filter client-side when `currentLocation` coordinates exist and re-fetch with `radiusMiles` for ZIP origins; saved `15`/`20` mile preferences show no false quick-pill highlight.
- Shared Quiet editorial rules (serif headings, hairline dividers, tabular rank numerals, warm tokens) apply to `.lunch-page`, covering `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}`.

```mermaid
flowchart TD
    QuickBar["Quick Filter Bar + Veto Counter (lib/wfl-ui.js)"] --> WflJs["whats-for-lunch.js"]
    WflJs --> Pure["lib/wfl-ui.js (filters, veto storage, eligibility)"]
    Pure --> Session["sessionStorage cbellWflVetoedIds:v1"]
    WflJs --> RadiusApi["RestaurantService (radii 1,3,5,10,15,20)"]
    Templates["WFL templates (.lunch-page)"] --> QuietCss["whats-for-lunch.css (Quiet tokens + hairlines)"]
```

#### Impact
- Users filter lunch picks in one tap and veto unwanted options without repeats during the browser tab session.
- Active shared-session picks stay server-authoritative while solo draws allow instant client-side veto and reset.
- Existing REST payloads, saved `15` and `20` mile preferences, and MongoDB schemas remain unchanged.

## Assumptions
- `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.venv` has Playwright installed and ready.
- Test-profile restaurant fixtures are created through the admin REST endpoint (`POST /api/whatsforlunch/restaurant/2025-09-12`) against isolated MongoDB `test`.
- Current restaurant records omit optional price tier fields; UI preserves all picks on `Any` and disables or labels unavailable tiers honestly.
- Only `website/src/main/java/dev/christopherbell/whatsforlunch/README.md` is updated if needed; `static/js/README.md` and `static/css/README.md` remain outside strictly owned files.

## Risks
- Adding `sessionStorage` calls directly in `whats-for-lunch.js` breaks Node unit tests that import the module without `sessionStorage`. Mitigation: guard storage access in `lib/wfl-ui.js` and accept injectable storage.
- Client-side hiding in an active shared session diverges from polling and other members. Mitigation: host veto triggers bounded 3-pick server replacement, or a calm note if fewer than 3 remain. Archived and non-host views hide veto controls.
- Reloading an anonymous session whose 3 picks are all vetoed shows a confusing generic empty message. Mitigation: distinguish veto-exhausted state and show `Reset vetoes` directly.
- Corrupted `sessionStorage` JSON throws during page load. Mitigation: wrap parse and write calls in `try/catch` and return an empty set on malformed data.
- Re-rolling after veto against a small restaurant pool loops indefinitely. Mitigation: cap replacement fetch retries at two attempts.
- Unintended CSS colors or `background:` shorthands break `feature-stylesheets.test.js`. Mitigation: use only `--cb-*` tokens and preserve `background-color: transparent;` on `.lunch-void-page`.

## Definition of Done
- [x] Independent spec review returns `ready` with zero blockers.
- [x] Quick distance, dynamic cuisine, and safe price-tier filters work on `/wfl`.
- [x] Session-scoped veto flow, count display, session-eligibility rules, and one-click reset work on `/wfl`.
- [x] Cohesive Quiet editorial polish verified across all four routes in dark and light modes at `1440x900` and `390x844`.
- [x] All targeted unit tests and incremental `:website:check :website:bootBuildInfo :website:bootJar` pass.
- [x] Isolated Playwright verification passes with inspected screenshots and zero leftover listeners.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Staged-spec `preflight_spoke_pr.py` passes and PR is opened on `work/wfl-upgrade`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev` (Wave 2 PR `wfl-upgrade`).
- Base revision: `ecd97aa0d84a9b5d0238f7b1f851a5f13da58698` (`origin/main`).
- Revised after Step 2 review (`ae43ac0c3ab4395a62884f276e3869e3c073bae16242d43d0428f4cb30b411d8`) to resolve all 3 blockers and 4 warnings.
- Runtime verification exposed a baseline bug in `RestaurantService.createRestaurant`: `RestaurantMapper` ignores `id`, so `RestaurantLocationIntegrity.requireGenuine` rejected `POST /api/whatsforlunch/restaurant/2025-09-12` with HTTP 500. Fixed by generating a UUID when `id` is blank.
- Step 2 spec review: `independent-reviewer` (`a175c4dd-96f3-4d79-b2f6-d1d763b929f2`), `Verdict: ready`, `0` blockers, fingerprint `bfff441381c2fb843fec48d4c0b5c09057ab6bde353b4678fec32b507547ed9b`.
- Step 5 combined review: `independent-reviewer` (`1a75129b-e6ed-4b8c-8d1f-702e91f154cb`), `Verdict: ready`, `0` blockers, `3` warnings, candidate `50f87ce2a4921fb395ac0bfcf96ae99ad298c075`.
- Merged `origin/main` (`f198b63611febb41268b359bb3460079838d803d`, including Canes #1701 and Survive #1704) cleanly as `a50cc9f06a875edbadc81e398fa0c552bce4fea0`; zero conflicts and zero diff on `DomainCollectionManifest.java` or migrations `V001`..`V015`.
- Step 5 post-merge re-review: `independent-reviewer` (`1a75129b-e6ed-4b8c-8d1f-702e91f154cb`), `Verdict: ready`, `0` blockers, `2` non-blocking warnings, candidate `a50cc9f06a875edbadc81e398fa0c552bce4fea0`.
- Outcome: PR #1705 (`https://github.com/azurras/christopherbell.dev/pull/1705`) passed CI and merged verified head `a50cc9f06a875edbadc81e398fa0c552bce4fea0` as `2776f50a9e6fd61126c2b3d78554c45174a1ff70`. Production readback confirmed revision `2776f50`.
