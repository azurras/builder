# Keep a selected island target through combat

## Project

christopherbell-dev

## Player experience

A player can click the visible body or name of a roaming animal, see which animal is selected, Check it and Engage when close enough. The same creature stays selected when Hunt or aggro starts a field encounter and when Disengage stops auto-attacks. Dragging turns the camera. Tab and Shift+Tab cycle through visible targets in both directions. Escape lets keyboard users leave the canvas. The baseline control reference is the [official FFXI basic actions guide](https://www.playonline.com/ff11newplayer/tips/en/list.html).

## Implementation

1. Return the route ID and world pose of the current solo or party animal in the game snapshot. Reuse the field encounter returned by movement.
2. Hand off the roaming model and label to combat using that identity. Exercise both orders of arrival of game and movement replies and keep other animals of the same species visible.
3. Pick the visible mesh on a primary click using one depth-tested pixel from the rendered frame. Distinguish a click from a drag and apply the same commands as selecting by label. Show the field target ring immediately.
4. Verify a mouse click on the hog itself in desktop Chrome, then Engage and Disengage without clicking another target. Run the native build and record the candidate and release.

## Scope

The island server continues to own encounter claims, range, health, attacks and respawn timing. The text adventure retains its non-spatial encounters.

## Document Status

complete

## Objective

Keep the clicked animal selected from the field through Engage and Disengage.

## Background

The field and encounter models could disagree about which animal the player selected.

## Goals

- Route identity, primary-click picking and keyboard target cycling. (AC-1)

## Non-Goals

| Excluded | Reason |
| --- | --- |
| Physical controller certification | Existing evidence covers desktop Chrome and simulated controls. |

## Acceptance Criteria

| ID | Done when |
| --- | --- |
| AC-1 | The documented targeting and combat flow works in the committed local candidate. |

## Inputs

- Existing plan content above and [recorded candidate evidence](../test-reports/2026-11-25-09-26-christopherbell-dev-survive-target-selection.md).

## Branch

codex/survive-persistent-target at e3cc327ee528aa7657cae1e0a4323908d4c0d8ac, based on main 957adb1a.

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
| **Behavior** | Keep the clicked animal selected from the field through Engage and Disengage. |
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
| AC-1 | Desktop Chrome selected the meadow hog by its body, engaged and disengaged with the route intact. The website build and 490 JavaScript tests passed. | [Candidate report](../test-reports/2026-11-25-09-26-christopherbell-dev-survive-target-selection.md) |

## Plan Format

task-contract-v2
