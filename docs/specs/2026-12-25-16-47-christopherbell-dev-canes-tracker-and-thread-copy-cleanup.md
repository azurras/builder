# Spec: Canes tracker and thread copy cleanup

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-11-spec-reviewer` (`dd09150648bc04227fa8b5bf0bac66342dc9a62ef2d3a9a4377680b436303bc5`)
- **Revision:** `de4d40ef6b69c6a3b6463c080bb58d6d96d5c333`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery11-canes-copy-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Two files still carry stray `signal` jargon after Delivery 10.

- `canes-box-tracker.html` shows `Chicken signal`, `One Metro Signal`, and redundant kickers (`Metro trend`, `Latest metro samples`).
- `thread-navigation.js` falls back to `Untitled signal` for blank post text.

## Goals
- Remove `Chicken signal`, `One Metro Signal`, and redundant kickers from `canes-box-tracker.html` (`R-1`).
- Replace `Untitled signal` with `Untitled post` in `thread-navigation.js` (`R-2`).
- Extend `void-copy-hygiene.test.js` and `ViewControllerTest.java` to guard against recurrence (`R-3`).

## Non-Goals
- Do not change Cane's Box Tracker API contracts, charts, CSV logic, or CSS files.
- Do not change `DomainCollectionManifest.DIGEST`, CSP, or unrelated templates.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | In `website/src/main/resources/templates/canes-box-tracker.html`, remove `<p class="thread-label">Chicken signal</p>`, remove `<p class="profile-label">Metro trend</p>`, rename `One Metro Signal` to `Metro Trend`, and remove `<p class="profile-label">Latest metro samples</p>`. |
| R-2 | In `website/src/main/resources/static/js/lib/thread-navigation.js`, change the blank-text fallback `'Untitled signal'` to `'Untitled post'`. |
| R-3 | Add `website/src/main/resources/templates/canes-box-tracker.html` to `SCOPED_FILES` and add `'Chicken signal'`, `'One Metro Signal'`, and `'Untitled signal'` to `BANNED_PHRASES` in `website/src/test/js/void-copy-hygiene.test.js`. Update `getCanesBoxTrackerPage_rendersTrackerMount()` in `ViewControllerTest.java` to assert `Metro Trend` and reject `Chicken signal` and `One Metro Signal`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `/canes-box-tracker` renders `Raising Canes Box Index`, `Metro Trend`, and `Tracked Stores` with zero `Chicken signal` or `One Metro Signal` text. |
| AC-2 | R-2 | `thread-navigation.js` uses `'Untitled post'` instead of `'Untitled signal'`. |
| AC-3 | R-3 | `void-copy-hygiene.test.js`, `ViewControllerTest`, `:website:jsTest`, Checkstyle, `bootJar`, `13/13` feature-map cases, and Playwright `/canes-box-tracker` check pass with zero console, page, or CSS errors. Screenshot confirms clean spacing. |

## Verification
Run Gradle, JS, Java, Checkstyle, and build checks. Run an isolated MongoDB `test` candidate with the 10-group feature map (`13` cases) and a Playwright check on `/canes-box-tracker`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Check `ViewControllerTest` and Playwright check on `/canes-box-tracker`. Inspect screenshot. | PASS | `ViewControllerTest` verified `Metro Trend` and rejected `Chicken signal` and `One Metro Signal`. Playwright passed on `/canes-box-tracker`; screenshot looks clean. |
| AC-2 | Check `void-copy-hygiene.test.js` and `thread-navigation.test.js` via `:website:jsTest`. | PASS | `void-copy-hygiene.test.js` rejected `Untitled signal`; `thread-navigation.test.js` passed inside `:website:jsTest`. |
| AC-3 | Run `:website:jsTest`, Checkstyle, `dev.christopherbell.view.*`, `bootJar`, `13/13` feature-map cases, and Playwright with `0` leftover listeners. | PASS | Recorded `15/15` cases on `de4d40ef`: Gradle `:website:jsTest`, Checkstyle, view tests, `bootJar`, feature map (`13/13`), and Playwright (`errors=0 css_failures=0`). Stop confirmed `0` leftover listeners. |

## Architecture

### Current Architecture
- `canes-box-tracker.html` renders `Chicken signal`, `One Metro Signal`, and stacked kickers.
- `thread-navigation.js` falls back to `Untitled signal`.

```mermaid
flowchart TD
    Canes["canes-box-tracker.html"] --> OldCopy["Chicken signal / One Metro Signal"]
    Nav["thread-navigation.js"] --> Fallback["Untitled signal"]
```

### New Architecture
- `canes-box-tracker.html` uses plain headings (`Metro Trend`, `Tracked Stores`).
- `thread-navigation.js` falls back to `Untitled post`.
- `void-copy-hygiene.test.js` guards both files.

```mermaid
flowchart TD
    Canes["canes-box-tracker.html"] --> Clean["Metro Trend / Tracked Stores"]
    Nav["thread-navigation.js"] --> CleanFb["Untitled post"]
    Guard["void-copy-hygiene.test.js"] --> Clean
    Guard --> CleanFb
```

#### Impact
- Removes the last stray `signal` labels from public templates and thread navigation.

## Assumptions
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Removing kickers shifts vertical spacing on `/canes-box-tracker`; mitigate by inspecting a desktop screenshot in Chrome.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 11: follow-up cleanup for `canes-box-tracker.html` and `thread-navigation.js` blank fallback.
- Combined code and evidence re-review (`Delivery 11 Combined Reviewer`) returned `ready` with zero blockers on `de4d40ef6b69c6a3b6463c080bb58d6d96d5c333`.
- Spoke PR #1681 passed required CI, squash-merged at `de4d40ef6b69c6a3b6463c080bb58d6d96d5c333` as `cd439e5ada0d19b34a8bb17b8d72b18455e484b8`, and live production serves `cd439e5`.
