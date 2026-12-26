# Spec: Minimalist dialogs, SSE eviction event, and PWA manifest

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-16-spec-reviewer` (`f280cc1ad64825d4529f5df70d67ec32b6a8e14a0d7392c0753234f1315cf4bc`)
- **Revision:** `f3bf92ab40e7626a7f864a131fe67d5dab34ccac`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery16-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Browser `alert()`, `window.confirm()`, and `window.prompt()` popups still appear across `feed-render.js`, `shared-folder.js`, `back-office.js`, and `site-monitor.js`. On multi-tab connections, FIFO-evicted SSE streams reconnect in a loop instead of stopping cleanly. `profile.js` hides `#profileLoadMoreBtn` after unbookmarking all page-1 items and swallows `Load more` errors. The site also lacks a web app manifest and SVG favicon.

- Native popups clash with the flat dark and light minimalist theme.
- Server-closed SSE slots trigger `error` reconnects unless marked as evicted.
- Mobile browsers lack a web app manifest and vector icon.

## Goals
- Replace every browser `alert()`, `confirm()`, and `prompt()` call with a shared minimalist toast and native `<dialog>` helper (`R-1`).
- Stop reconnect loops on FIFO-evicted SSE streams and harden `profile.js` `Saved` pagination (`R-2`).
- Add a public SVG icon and web app manifest linked across site templates (`R-3`).
- Verify changes with Java/JS tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright proof (`R-4`).

## Non-Goals
- Do not add Void image or avatar uploads.
- Do not import `ui-feedback.js` statically from `app.js`.
- Do not alter `survive.*`, `thebell.css`, or backend schemas.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `static/js/lib/ui-feedback.js` exporting `showToast`, `confirmDialog`, and `promptDialog`, plus minimalist `--cb-*` styles in `static/css/main.css` (within `45,000` LF bytes). Use native `<dialog>` elements (`#uiConfirmDialog`, `#uiPromptDialog`) with safe `textContent`, explicit button `type` attributes, Escape cancel handling, focus restoration, and raw input return values. Replace all `22` popup calls in `feed-render.js` (`5` `alert` + `1` `sharePost` `prompt` fallback), `shared-folder.js` (`7`), `back-office.js` (`7`), and `site-monitor.js` (`2`). Update `lib/shared-folder.js`, `lib/back-office-shared-folder.js`, `website/src/test/js/shared-folder.test.js`, and `ops/local/features/workflows.py` (`shared`). |
| R-2 | Add `TYPE_EVICTED = "stream-evicted"` and `evicted()` to `NotificationStreamEvent.java`. In `NotificationStreamService.java`, emit `stream-evicted` outside `synchronized (lock)` before closing FIFO-evicted slots. In `static/js/lib/sse.js`, close without reconnecting and emit state `evicted` on `stream-evicted`. Strengthen `NotificationStreamServiceTest.java` to distinguish dead-slot pruning (`created.get(1)`) from live FIFO eviction. In `static/js/profile.js`, preserve `hadNextCursor` before clearing `savedNextCursor`, reload saved posts when `activeTab === 'saved'` if unbookmarking empties page 1 while `hadNextCursor` is true, and show an error toast on `Load more` failures. |
| R-3 | Add `static/images/icon.svg` and `static/manifest.webmanifest`. Allowlist `GET:/manifest.webmanifest` in `SecurityConfig.PUBLIC_URLS` and add `read("/manifest.webmanifest")` and `read("/{assetVersion}/manifest.webmanifest")` to `StaticAssetRequestMatcher.java`. Link the manifest and SVG icon in `templates/fragments/social-preview.html`, `templates/error/404.html`, and `templates/void/topic.html`. |
| R-4 | Add `ui-feedback.test.js`, async mock cases in `shared-folder.test.js` and `back-office-shared-folder.test.js`, and extend `realtime-stream.test.js` and `NotificationStreamServiceTest.java`. Pass `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` non-Music feature-map cases, and Playwright checks verifying `#uiPromptDialog`, `#uiConfirmDialog`, `GET /manifest.webmanifest` (`200`, JSON, `Content-Type`), `GET /images/icon.svg` (`200`), dark and light `theme-color` meta sync, and `0` console, page, or CSS errors with `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Zero `alert()`, `confirm()`, or `prompt()` calls remain in `website/src/main/resources/static/js/` (including `sharePost`). `ui-feedback.js` uses native `<dialog>` and safe `textContent`, `shared-folder.test.js` asserts `confirmDialog`, `app.js` static graph stays `<= 86,434` bytes, and `main.css` stays `<= 45,000` LF bytes. |
| AC-2 | R-2 | FIFO-evicted SSE streams receive `stream-evicted` and `sse.js` closes without scheduling a reconnect. `NotificationStreamServiceTest` proves dead-slot pruning beats FIFO eviction. `profile.js` preserves pagination and reports `Load more` errors. |
| AC-3 | R-3 | `GET /manifest.webmanifest` returns HTTP `200` valid JSON referencing `/images/icon.svg` with no auth filter interference, `GET /images/icon.svg` returns HTTP `200`, and `social-preview.html`, `error/404.html`, and `void/topic.html` link both alongside live `theme-color` sync. |
| AC-4 | R-4 | Unit tests, `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright checks pass with `0` errors and `0` leftover listeners. |

## Verification
Run `:website:check`, `:website:bootBuildInfo`, and `:website:bootJar`. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and Playwright checks for dialogs, PWA endpoints, and `theme-color`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run popup grep, `ui-feedback.test.js`, `app-entry-budget.test.js`, `a11y-markup.test.js`, and Playwright dialog checks with screenshots. | PASS | Popup grep returned `0` matches. `ui-feedback.test.js`, `app-entry-budget.test.js`, and `a11y-markup.test.js` passed (`559/559` JS). Playwright verified dark and light `#uiPromptDialog` and `#uiConfirmDialog` with `0` native dialogs. |
| AC-2 | Run `NotificationStreamServiceTest`, `realtime-stream.test.js`, and `profile.js` review and JS tests. | PASS | `NotificationStreamServiceTest` (`3/3`) verified `stream-evicted` and dead-slot priority. `realtime-stream.test.js` verified no reconnect on `stream-evicted`. `profile-view.test.js` verified `nextSavedStateAfterBookmarkChange` reload logic. |
| AC-3 | Run Playwright HTTP checks on `/manifest.webmanifest` and `/images/icon.svg` and verify dark and light `theme-color` meta values. | PASS | `/manifest.webmanifest` returned `200` valid JSON (`application/manifest+json`). `/images/icon.svg` returned `200` (`image/svg+xml`). All three templates link both with live `theme-color` sync. |
| AC-4 | Run `:website:check`, `:website:bootBuildInfo`, `:website:bootJar`, `13/13` feature-map cases, and Playwright teardown check. | PASS | Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exited `0`. Feature map passed `13/13`, Playwright passed with `0` errors, and teardown left `0` listeners. |

## Architecture

### Current Architecture
- `feed-render.js`, `shared-folder.js`, `back-office.js`, and `site-monitor.js` call native browser `alert()`, `confirm()`, and `prompt()`.
- `NotificationStreamService` completes FIFO-evicted emitters silently, so `sse.js` treats EOF as `error` and reconnects.
- Templates reference no web app manifest or vector favicon.

```mermaid
flowchart TD
    JS["Feature JS"] --> Native["alert / confirm / prompt"]
    SSE["FIFO eviction"] --> EOF["Silent EOF -> reconnect loop"]
    HTML["Templates"] --> NoPWA["No manifest or SVG icon"]
```

### New Architecture
- Feature modules call `ui-feedback.js` for flat toast notifications and native `<dialog>` prompts and confirmations.
- `NotificationStreamService` sends `stream-evicted` before closing FIFO-evicted emitters, and `sse.js` closes cleanly without reconnecting.
- Templates link `manifest.webmanifest` and `icon.svg`, served publicly with matching theme colors.

```mermaid
flowchart TD
    JS["Feature JS"] --> UI["ui-feedback.js (toast + dialog)"]
    SSE["FIFO eviction"] --> Evicted["stream-evicted -> close"]
    HTML["Templates"] --> PWA["manifest.webmanifest + icon.svg"]
```

#### Impact
- Removes all native browser popups, eliminates multi-tab SSE eviction reconnect loops, hardens `Saved` pagination, and adds PWA installability with a vector icon.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Making `confirmReplace` async in `lib/shared-folder.js` and `lib/back-office-shared-folder.js` can break callers or unit tests expecting sync booleans; mitigate by inspecting and running all JS tests.
- Native `<dialog>` styles can clash with dark or light theme tokens or focus outlines; mitigate by inspecting dark and light screenshots in Playwright.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev`.
- Delivery 16 (Part 1 of 3): shared minimalist toast and `<dialog>` helpers replacing all browser popups, SSE `stream-evicted` event, `profile.js` `Saved` hardening, and PWA manifest with SVG icon.
- Review fixes applied in `99a186dc` and `f3bf92ab`. `profile.js` now calls `loadSavedPage` via `nextSavedStateAfterBookmarkChange`. `ui-feedback.js` checks concurrent open guards before `replaceChildren()`, focuses prompt inputs after `showModal()`, and ignores modal padding clicks. `site-monitor.js` re-checks `requestInFlight`. `DiskFeaturesWebConfiguration` maps `.webmanifest` to `application/manifest+json` via Spring Boot 4.1.1 `MimeMappings`.
- Independent combined re-review returned `ready` with `0` blockers (`Delivery 16 Combined Reviewer`).
- PR #1686 (`https://github.com/azurras/christopherbell.dev/pull/1686`) passed required CI and merged as `db3ee8c97810423e33c23b150c27c5374ec31263`. Production serves `db3ee8c`.
