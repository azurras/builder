# Spec: Profile redesign and home page cleanup

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-12-spec-reviewer` (`f6c5b193ce761905edbf02b04482a00cae26a571810af6f1331744dcae332490`)
- **Revision:** `21b279f5a31458c2b53683aa64a6c7bdc978d9a3`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery12-profile-home-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The `/profile` and `/u/{username}` pages use a dated two-column card layout with hardcoded dark fills and no bio, location, website, join date, or tabs. The home page (`/`) still promotes Website Monitor, ZIP Coordinates, and VIN Decoder alongside core apps.

- Users cannot edit or display a short bio, location, or website link on their profile.
- `.profile-card` uses a hardcoded dark RGBA fill and a tall hero block above the content.
- `/` displays 7 cards instead of the 4 core destinations (`Void`, `What's For Lunch`, `Raising Canes Box Index`, `Survive`).

## Goals
- Remove Website Monitor, ZIP Coordinates, and VIN Decoder cards from `/` while keeping their routes live (`R-1`).
- Add optional `bio`, `location`, and `website` fields on `Account`, expose them with `joinedOn` on `AccountProfile`, and add `PATCH /api/accounts/2026-07-29/self/profile` (`R-2`).
- Redesign `/profile` and `/u/{username}` into a modern single-column (`max-width: 760px`) social profile matching `/void` in dark and light themes (`R-3`).
- Cover backend validation, JS helpers, home cards, and dark/light rendered screenshots with automated tests and isolated runtime proof (`R-4`).

## Non-Goals
- Do not remove `/site-monitor`, `/zip-coordinates`, or `/vin-decoder` routes, APIs, or Tools menu links.
- Do not add new MongoDB collections or change `DomainCollectionManifest.DIGEST`.
- Do not add avatar file uploads, external CDNs, npm packages, or inline scripts.
- Do not edit `survive.css`, `survive.html`, or `thebell.css`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `/vin-decoder`, `/zip-coordinates`, and `/site-monitor` cards from `index.html`, leaving `/void`, `/wfl`, `/canes-box-tracker`, and `/survive`. Update `index.html` social preview description. Update `ViewControllerTest.homePageRendersPublicTools()` and `ops/local/features/workflows.py` `tools()`. |
| R-2 | Add optional `bio`, `location`, and `website` fields to `Account` and `AccountDetail`. Expose `bio`, `location`, `website`, and `joinedOn` (`account.getCreatedOn()`) on `AccountProfile`. Add `AccountProfileUpdateRequest` and `PATCH /api/accounts/2026-07-29/self/profile` (`USER`-guarded, CSRF-protected, `Cache-Control: no-store`), returning `200 OK` with `Response<AccountDetail>`. All three fields use full replacement: `null` or blank clears to `null`. Validate `bio` (`<= 280` code points, strip control chars except newline), `location` (`<= 60` code points, collapse whitespace), and `website` (`<= 200` chars, strict `http`/`https` URI with non-blank host and no userinfo). Add `API.accounts.selfProfile` to `api.js`. |
| R-3 | Create `static/js/lib/profile-view.js` with pure `formatJoinedDate`, `normalizeSafeWebsiteUrl`, `formatWebsiteLabel`, `filterProfilePosts`, and `profileInitials`. Redesign `profile.html`, `user.html`, `profile.css`, `profile.js`, and `user-feed.js` into a single-column (`max-width: 760px`) social profile using `--cb-*` tokens for dark and light modes. Include cover band, circular avatar, right-aligned actions, bio, metadata row, and horizontal stats. Add an inline edit drawer on `/profile`. Use segmented tabs (`Posts`, `Replies`, `Saved`, `Account` on `/profile`; `Posts`, `Replies` on `/u/{username}`). Keep `.profile-shell`, `.user-profile-shell`, and existing JS-targeted DOM IDs (`#profileTitle`, `#profileHandle`, `#accountDetails`, `#profileFederationEnabled`, `#userHeroTitle`, `#followBtn`, `#messageUserLink`, `#muteUserBtn`, `#blockUserBtn`). Keep `void.css` and `profile.css` linked in both templates. Render all user fields via `textContent` and safe URL checks. |
| R-4 | Add Java unit/MVC tests for `AccountProfile` fields and `PATCH /api/accounts/2026-07-29/self/profile` validation, clearing, and auth. Add `website/src/test/js/profile-view.test.js`. Add `profile.js` and `user-feed.js` to `void-copy-hygiene.test.js`. Pass `:website:check`, `:website:bootJar`, 10 non-Music feature-map groups (`13/13`), and Playwright checks for `/` (4 cards), `/profile` edit/save/reload/tabs, `/u/{username}`, and dark/light screenshots with zero console, page, or CSS errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `/` renders exactly 4 `.home-tool-card` links (`/void`, `/wfl`, `/canes-box-tracker`, `/survive`) and omits `/vin-decoder`, `/zip-coordinates`, and `/site-monitor`. Direct visits to those 3 routes still work. |
| AC-2 | R-2 | `PATCH /api/accounts/2026-07-29/self/profile` updates and clears `bio`, `location`, and `website`, rejects over-long values and unsafe URLs (`javascript:`, `data:`, userinfo), requires authentication, and returns `no-store`. `GET /api/accounts/2025-09-14/profile/{username}` includes `bio`, `location`, `website`, and `joinedOn`. |
| AC-3 | R-3 | `/profile` and `/u/{username}` render the single-column social layout with banner, circular avatar, bio, metadata row, inline stats, and segmented tabs cleanly in dark and light themes. `/profile` edits persist on reload. All user text renders safely via `textContent`. |
| AC-4 | R-4 | Java profile tests, `profile-view.test.js`, `void-copy-hygiene.test.js`, `:website:check`, `:website:bootJar`, `13/13` feature-map cases, and Playwright checks pass with zero console, page, or CSS errors and `0` leftover listeners. Screenshots confirm clean spacing and contrast in both themes. |

## Verification
Run `:website:check` and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks for `/`, `/profile` (dark and light), and `/u/{username}`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Check `ViewControllerTest.homePageRendersPublicTools()`, `workflows.py` `tools()`, and Playwright check on `/`. Inspect `home-clean-desktop.png`. | PASS | `/` renders 4 `.home-tool-card` links in a 2×2 grid. Direct visits to `/site-monitor`, `/zip-coordinates`, and `/vin-decoder` stay live. |
| AC-2 | Run `AccountServiceTest` and `AccountControllerTest` for `self/profile` validation, clearing, auth, and `AccountProfile` fields. Verify persistence via Playwright reload. | PASS | `AccountProfileServiceTest` and `AccountControllerTest` passed. Playwright saved bio, location, and website via `PATCH /self/profile` and confirmed reload persistence. |
| AC-3 | Run `profile-view.test.js`, `void-copy-hygiene.test.js`, and Playwright checks on `/profile` and `/u/{username}`. Inspect dark and light screenshots. | PASS | `profile-view.test.js` and `void-copy-hygiene.test.js` passed. Dark and light screenshots confirm crisp contrast, accent tab focus outline, and safe text rendering. |
| AC-4 | Run `:website:check`, `:website:bootJar`, `13/13` feature-map cases, and Playwright with `0` leftover listeners. | PASS | `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright passed with `0` errors and `0` leftover listeners. |

## Architecture

### Current Architecture
- `index.html` renders 7 tool cards.
- `Account` has no `bio`, `location`, or `website` fields.
- `profile.html` and `user.html` use a two-column layout with hardcoded dark fills and no tabs or profile editing.

```mermaid
flowchart TD
    Home["index.html (7 cards)"] --> OldTools["Includes monitor, ZIP, VIN"]
    Profile["profile.html / user.html"] --> TwoCol["2-column static layout"]
```

### New Architecture
- `index.html` renders 4 core cards in a 2×2 grid.
- `Account`, `AccountDetail`, and `AccountProfile` carry `bio`, `location`, and `website` (plus `joinedOn` on `AccountProfile`); `PATCH /api/accounts/2026-07-29/self/profile` persists validated edits.
- `profile.html` and `user.html` share a single-column `max-width: 760px` theme-aware social profile layout with pure helpers in `profile-view.js`.

```mermaid
flowchart TD
    Home["index.html (4 cards)"] --> Core["Void, WFL, Canes, Survive"]
    ProfileUI["profile.html / user.html"] --> ViewJS["profile-view.js"]
    ProfileUI --> EditAPI["PATCH /api/accounts/2026-07-29/self/profile"]
    EditAPI --> Account["Account (bio, location, website)"]
```

#### Impact
- Gives members an expressive, editable social profile with modern dark/light styling and focuses `/` on the 4 main apps.

## Assumptions
- Storing optional fields directly on `Account` keeps `DomainCollectionManifest.DIGEST` unchanged and defaults existing accounts to `null`.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Hardcoded dark CSS breaks light-mode readability; mitigate by using `--cb-*` tokens only and inspecting dark and light screenshots.
- Unsafe `website` URLs create XSS risk; mitigate with strict server `URI` validation (`http`/`https`, non-blank host, no userinfo) and client `normalizeSafeWebsiteUrl`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 12: profile redesign with editable bio/location/website and home page cleanup removing Website Monitor, ZIP Coordinates, and VIN Decoder.
- PR `#1682` merged as `24eeb23f658e76e87048e3e7a487477a21a4ac40` from verified head `21b279f5a31458c2b53683aa64a6c7bdc978d9a3`. Production serves `24eeb23`.
