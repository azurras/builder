# Spec: Apply quiet Japanese minimalist design

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `specreview` (`cbdf9b72c338687e0bab43b352bb402c36e672d41e08f3675c59b8f8539e65d7`)
- **Revision:** `4b4efe065c473f17dede2e4034491e5c3f2e639d`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/bell-quiet/plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Visitors see compact controls and a two-column list. The owner approved the Quiet desktop and phone studies for a Japanese minimalist design.

- The home title repeats the domain. The four links do not explain their destinations.
- Void and the Box Index place controls and data in panels that compete with the content.

## Goals
- Give the shared navigation a bell identity and present the four destinations beside the owner's name (R-1).
- Separate Void filters from posts and give the price trend more room (R-2, R-3).
- Support light, dark and system modes across screen sizes (R-4).

## Non-Goals
- Do not change data, calculations, permissions, service contracts, game presentation or layouts of other tools.
- Do not ship example posts or figures from the studies.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Use the approved bell mark, restrained navigation, original mist landscape, serif name, and four descriptive home links with fine dividers. |
| R-2 | Give Void a desktop filter rail, mobile filter row, open composer and readable feed. Preserve signed-out access, drafts, post actions and expiration modes. |
| R-3 | Arrange the Box Index average and comparisons beside the chart on desktop and above it on phones. Retain data states, chart controls and detail sections. |
| R-4 | Match the Quiet studies in both palettes with serif titles, restrained red accents, subtle paper texture and generous spacing. Preserve theme selection, keyboard access and capability menus. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Home shows Christopher Bell, the landscape and four working links in order. Navigation retains search, tools and account destinations where available. |
| AC-2 | R-2 | Void displays the correct prompt or composer, filters and post actions. Users can restore a draft, publish, select a filter and interact with a post. |
| AC-3 | R-3 | The index displays real responses, including empty data, without misleading values. Ranges, units, copy link, comparison and store details remain usable. |
| AC-4 | R-4 | All three routes reflect the approved desktop and phone hierarchy, including both themes. Keyboard focus stays visible. No page overflows horizontally at the tested widths. |

## Verification
Check one committed candidate in a disposable test environment. Compare screenshots with the approved studies.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Check rendered templates, public link targets, search and navigation. Compare anonymous and authorized tools on the running site. | PASS | Template tests passed. Chrome opened all four links, the tools menu and search. Admin tools and shared files remained available after login. |
| AC-2 | Run feed and expiration tests. Check signed-out and authenticated flows in the browser, including drafts, posting, filters and post actions. | PASS | Feed tests and both expiration templates passed. Draft reload, posting, bookmarks, filters and reply controls worked. A second browser received a live post after reload. |
| AC-3 | Run analytics and view tests. Exercise empty and populated chart views, controls and mobile details. Identify any browser fixtures in the report. | PASS | The actual empty response showed no data. A separate browser fixture exercised 54 weeks, chart focus across resize, CPI, copy, comparison and store filtering. |
| AC-4 | Run Gradle checks and browser comparisons at 1440 and 390 pixels in light and dark modes. Probe narrow widths, system mode, focus and adjacent pages. | PASS | Gradle check passed with 590 JavaScript tests. Twelve screenshots matched the layouts. Focus, system theme and adjacent pages passed. No overflow from 320 to 1440 pixels. |

## Architecture

### Current Architecture
- Thymeleaf builds page shells. Browser modules populate navigation, posts and price charts. Feature stylesheets share theme variables.

```mermaid
flowchart TD
    Templates --> Shell
    Modules --> Shell
    Styles --> Shell
```

### New Architecture
- Keep current controllers, data sources and action handlers. Scope the new page layouts and share the palette across the approved surfaces.
- Serve original artwork locally. Preserve text labels and focus feedback for interactive controls.

```mermaid
flowchart TD
    Templates --> Pages
    Artwork --> Pages
    Modules --> Pages
    Theme --> Navigation
    Theme --> Pages
```

#### Impact
- Visitors see a new hierarchy. The same destinations and account restrictions apply.

## Assumptions
- The approved images define the design. Existing controls and dynamic content take precedence over sample text and exact coordinates.

## Risks
- Shared selectors can change adjacent pages. Scope the layout and check unrelated tools and the game.
- Thin controls can lose contrast or clip labels. Check focus, long content, both palettes and narrow screens.

## Definition of Done
- [x] All acceptance criteria pass on the committed candidate.
- [x] Independent combined review returns ready with zero blockers.
- [x] Verify the merge, automatic deployment and recorded revision.

## Open Questions
- None.

## Implementation Notes
- The owner approved the refined Quiet studies for the homepage, Void and Raising Canes Box Index.
- Spec reviewer specreview accepted the approved fingerprint with zero blockers.
- Cases passed in Chrome at 320, 390, 768, 992, 1280 and 1440 pixels. Four workflows passed with seeds 471 and 499 in 36,108 ms.
- Browser reloads produced disconnected event stream log entries. A two-client replay confirmed live updates after reconnection. The isolated runtimes released all listeners.
- Reviewer combined accepted all four criteria at `4b4efe065c473f17dede2e4034491e5c3f2e639d` with zero blockers. The existing Void filter can expose its selected state through `aria-pressed` in future work.
- PR #1694 (`https://github.com/azurras/christopherbell.dev/pull/1694`) merged as commit `499e1e3c`. Production readback confirmed revision `499e1e3`.
