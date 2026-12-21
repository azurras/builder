# Spec: Executable feature map

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `/root/plan` (`b423ab3c52499d106387e0efe5dbff62b8be5f31bdd0aa7f252b1d25bda853ae`)
- **Revision:** `0f8ebe57a752dd18591d90cca9ae726a22291c62`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/executable-feature-map-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Agents must rediscover how to exercise the site on each change.

- The site at 05cd803a lacks a map for the Builder feature runner.

## Goals
- Make page coverage discoverable and repeatable (R-1).
- Verify real interactions and boundaries in isolation (R-2).

## Non-Goals
- Limit product fixes to the broken notification load. Do not bypass authentication or test production.
- Do not claim exhaustive gameplay, media processing or external provider coverage.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Provide a versioned site map and reusable drivers with documented replay and drift checks. |
| R-2 | Verify observable browser behavior and failures on the isolated committed candidate. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Builder lists, selects and replays mapped workflows. Flag unmapped page routes. |
| AC-2 | R-2 | Verify navigation, authentication, social interactions, administration, public tools, content and disk features. Include negative cases. Load notifications without an event cursor. |
| AC-3 | R-2 | Verify Survive interaction and multiplayer state with independent browser sessions. |
| AC-4 | R-2 | Reject unsafe and stale targets. Record evidence without credentials. Confirm cleanup and delivery. |

## Verification
Exercise seeded workflows, failure controls and native checks. Inspect rendered state and server results.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | List features, run a selection and the complete map, and test route drift. | PASS | Seed 42 passed 14 cases across 11 features (41.6s) on `0f8ebe57`. Drift and ownership unit tests passed. |
| AC-2 | Run browser cases on the disposable test server. Inspect results, screenshots and the first notification request. | PASS | All site cases passed on `0f8ebe57`. Seed 7 repeated the first notification request (1.5s) and rendered the empty state. |
| AC-3 | Exercise field controls and a shared interaction in two contexts. | PASS | Seeds 42 and 91 passed F8 targeting, Escape, and two-player party join/leave (20.3s) on `0f8ebe57`. |
| AC-4 | Test rejection controls, run native checks, inspect logs and confirm process cleanup. Check CI and remote readback. | PASS | Feature unit tests, `:website:jsTest`, `:website:bootJar`, and external-origin exit-2 control passed on `0f8ebe57`. Listeners closed and temp data removed. |

## Architecture

### Current Architecture
- Builder replays local commands. The site owns its candidate launcher.

```mermaid
flowchart TD
    Launcher --> Site
    Builder --> Runner
```

### New Architecture
- The site supplies the map and a browser driver. Builder records each result.

```mermaid
flowchart TD
    Map --> Runner --> Driver --> Browser --> Candidate
    Driver --> Evidence
```

#### Impact
- Local verification uses an isolated Python environment and a Chromium browser. Production has no new dependency.

## Assumptions
- The local launcher supplies test credentials and disposable storage.

## Risks
- Changing page structure can break selectors. Check user-visible state and preserve failure diagnostics.
- Restrict requests to the test origin and use fresh browser contexts.

## Definition of Done
- [x] All acceptance criteria pass on the verified revision.
- [x] Independent review finds zero blockers.
- [x] Confirm merge and deployment readback.

## Open Questions
- None.

## Implementation Notes
- The user authorized the executable feature map after the workflow assessment.
- Prior fingerprint 7bbe1d126ad9bdb35bfb854c7a5d6865c823cc5dd8031e792dc84750b8e530ed.
- Builder requires fixing observed failures. The first notification request sent a DOM event as its cursor and returned 400. Correct the listener and test it.
- Combined independent review (`combined-reviewer-cbell-features`) returned `ready` with zero blockers on `0f8ebe57a752dd18591d90cca9ae726a22291c62`.
- PR `#1659` passed required CI and squash-merged as `6551496a19b251bfcc7a93ce1e9c097ae71077bf`. Post-merge `CI Build` run `50707081049` succeeded after a Maven Central 429 rerun, and `https://www.christopherbell.dev/actuator/info` served `6551496`.
