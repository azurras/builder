# Follow a field target into combat

## Project
christopherbell-dev

## Player experience
F8 selects the nearest visible creature or NPC. Players can lock the camera while approaching, open Commands and start combat with the same target. The lock releases on reset, loss of the target or an explicit unlock. Square Enix documents F8 for NPC targeting and keypad * or the left stick button for target lock. [FFXI basic actions](https://www.playonline.com/ff11newplayer/tips/en/list.html)

## Change and verification
1. Use the visible field labels for F8 and track a locked actor by its route or NPC ID. Carry a lock into combat only when the encounter ID matches.
2. Route the camera shortcut from the canvas and target Commands. Return focus to the world so keyboard or controller movement works after locking.
3. Test hidden and same-species candidates, refreshes, controller input and handoff to the same or a different encounter. Walk from beyond Engage range into combat in desktop Chrome and compare the rendered camera heading with the server-confirmed route.

## Document Status

complete

## Objective

Select a visible actor and follow it into melee range with the camera locked.

## Background

Players need to keep the same field target while closing the distance for Engage.

## Goals

- F8 selection, route-based camera lock and combat handoff. (AC-1)

## Non-Goals

| Excluded | Reason |
| --- | --- |
| Physical controller certification | Existing evidence covers desktop Chrome and simulated controls. |

## Acceptance Criteria

| ID | Done when |
| --- | --- |
| AC-1 | The documented targeting and combat flow works in the committed local candidate. |

## Inputs

- Existing plan content above and [recorded candidate evidence](../test-reports/2026-11-27-19-23-christopherbell-dev-survive-field-lock.md).

## Branch

codex/survive-field-lock at 4e27ab631aec0dce0bb3eb87e1822bd82a9323ed, based on main 04937ce8.

## Assumptions

- Desktop runtime evidence applies to the candidate named in the report.

## Open Questions

Physical controller playtesting remains open.

## Design

Reuse server-provided route identity for the field-to-combat handoff, preserving the visual target's identity across the transition.

## Expected Changes

| File or area | Change |
| --- | --- |
| Survive game snapshot and browser world controls | Carry the selected route across the handoff and update the desktop controls. |

## Task Breakdown

### Task 1 - Preserve field target identity

Required skill: write-chris-street-style-code

| Contract | Detail |
| --- | --- |
| **Dependencies** | None recorded. |
| **Files** | Survive game snapshot and browser world scripts described above. |
| **Symbols** | Selected route, field target selection and Engage. |
| **Inspection** | Historical plan and candidate report record the affected runtime and observed behavior. |
| **Behavior** | Select a visible actor and follow it into melee range with the camera locked. |
| **Invariants** | Other animals retain their distinct identities. |
| **Boundary/API** | Server snapshot identifies the current animal by route. |
| **Effects and failures** | Losing the matching target cannot transfer selection to another animal. |
| **Tests and evidence** | Recorded browser playthrough and native checks. |
| **Verification** | See the linked runtime report. |

## Test Plan

| AC | Native check | Local runtime check |
| --- | --- | --- |
| AC-1 | Run the website build and JavaScript suite | Exercise the targeting and combat flow in desktop Chrome. |

## Rollback or Recovery

Use the supported release rollback if desktop targeting regresses.

## Risks

Physical controller behavior remains unverified.

## Implementation Log

No entries yet.

## Outcome

| AC | Result | Evidence |
| --- | --- | --- |
| AC-1 | Desktop Chrome verified the approach, combat handoff and unlock. The application build and 491 JavaScript tests passed. | [Candidate report](../test-reports/2026-11-27-19-23-christopherbell-dev-survive-field-lock.md) |

## Plan Format

task-contract-v2
