# Define fast-track eligibility in the dev loop

## Status of Change

complete

## Overview

> [!IMPORTANT]
> Give agents a repeatable choice between a brief fast-track plan and the full delivery procedure when a request requires implementation.

## Problem

At 5b52b85 the Fast Track section says that fitting the goals of an existing plan is sufficient. A one-file permission change could therefore qualify even though the same section tells the agent to reassess security changes. The file limit also leaves tests and delivery records ambiguous.

## Goals

- Route implementation consistently by scope and consequence (AC-1).
- Explain the practical difference between tracks and handle discoveries during work (AC-2).

## Non Goals

Changing step numbers, limited-request routes, or human approval requirements is outside this change.

## Requirements

- AC-1. Use fast track only when all eligibility conditions in Design hold. Specify which files count, which changes require the full loop, and how to handle uncertainty.
- AC-2. Explain plan depth, mandatory gates and escalation. Include worked examples and a brief reason for the chosen track in the existing plan. Publish verified instructions to Builder main.

## Design

At scoping, first determine whether the request requires implementation. For implementation, use fast track only for one bounded outcome in one repository that changes at most three implementation files, follows a known design, has a concrete verification check, and can be undone by reverting the scoped change. Count changed source, tests, configuration, documentation and generated files that form part of the deliverable. Exclude routine plan, report, memory and index bookkeeping. Count a rename as one changed file. Assess the whole requested outcome together.

Use the full loop for changes to persistent data or schema, security or permissions, public interfaces or compatibility, build or deployment behavior, or shared workflow gates. Also use it for coordinated changes across components that must ship together or any failed or unresolved eligibility check. Existing plan coverage allows evidence reuse on either track.

Use a brief plan for fast-track work. For full-loop work describe the affected boundaries, dependent tasks, verification and recovery at the depth they require. Both tracks keep independent reviews, plan publication, step 5 human approval and applicable runtime and delivery checks. When new facts disqualify the change, stop affected implementation, update the existing plan for the full loop, and repeat steps 3 through 5 before work based on a material revision.

## Decisions

Retain the existing three-file ceiling and make it a necessary condition. Consequences take precedence over size. Use the full loop for this change because it changes the shared delivery decision.

## Open Questions

None.

## Verification

- AC-1. Classify a label correction and a localized bug fix with its regression test as fast track when all conditions hold. Classify a one-file permission change covered by an existing plan, a schema migration, a four-file refactor and an uncertain compatibility change as full loop.
- AC-2. Walk a case that discovers a fourth implementation file after approval. Confirm escalation and the material revision rule. Check that a read-only review retains its own route. Run the Builder hub check and skill consolidation tests, obtain independent implementation review, and verify the published revision.
- Runtime proof does not apply because the deliverable is workflow documentation with no runnable application.

## Implementation Notes

### 2026-12-01 - Independent plan review

- Change: The independent reviewer track_plan_review reported ready with zero blockers on draft 8e045a9c54d1ed899034cd36ca5b1203a4ec60fa at baseline 5b52b85.
- Reason: The dev loop requires independent review before plan publication.
- Impact: The reviewed plan can proceed to step 5 for human approval.

### 2026-12-01 - Human approval

- Change: The requester replied “approved” in this chat for the published plan at 9f18dc50887f2ff406550d2c5792a48e9d1109c2.
- Reason: Step 5 requires approval after independent review and publication.
- Impact: Begin full-loop implementation because the change defines a shared workflow gate.

### 2026-12-01 - Implementation review and publication

- Change: Independent reviewer track_implementation_review returned ready with zero blockers on skill blob cacb26d52156ea21eaa9ec7c32aa62e3e56763de.
- Reason: Review checked the routing examples, limited requests, and escalation against the approved plan.
- Impact: The reviewed skill was published and verified on Builder main.

## References

- Current chat request to clarify fast-track and full-loop eligibility.
- [Dev loop](../../.agents/skills/deliver-change/SKILL.md#fast-track) and [root instructions](../../AGENTS.md) inspected at 5b52b85.

## Tasks Instructions

### Task 1 - Define and verify the routing decision

| Field | Instruction |
|---|---|
| Dependencies | Complete independent plan review, publish the plan and obtain human approval in step 5. |
| Files | .agents/skills/deliver-change/SKILL.md |
| Symbols | Choose the Scope and Fast Track. |
| Inspection | At 5b52b85 either plan coverage or a small file count qualifies. AGENTS.md delegates eligibility to this skill. |
| Behavior | Apply Design at scope selection, on resume and when the diff grows. Include the worked examples and escalation procedure. |
| Invariants | Keep the step order, limited-request stop conditions and existing gates. |
| Boundary/API | Builder and spoke agents read the same rule from the dev loop. |
| Effects and failures | Full-loop work can reuse valid evidence. Record the track decision in the existing plan. |
| Tests and evidence | Apply the scenarios in Verification and inspect references to both tracks. |
| Verification | Run native checks and review the scoped diff against AC-1 and AC-2 before publication. |

## Branch

Builder main, inspected at 5b52b85. Recheck the baseline before implementation.

## Assumptions

The existing three-file limit remains appropriate for a low-risk implementation. The requester can change this threshold during plan approval.

## Expected Changes

Update the dev loop skill and the normal Builder delivery records.

## Rollback or Recovery

Revert the scoped instruction commit if routing regresses. Check the skill links and rerun the classification scenarios.

## Risks

File count alone can hide a consequential change. Apply the full-loop triggers before accepting fast-track eligibility.

## Outcome

- AC-1 met. The independent reviewer classified the label fix and localized fix with test as eligible when all checks pass. The permission change, migration, four-file refactor and uncertain compatibility change require the full loop.
- AC-2 met. The fourth-file scenario pauses affected work and material revisions repeat steps 3 through 5. A read-only review keeps its limited route. The hub check and all 11 skill consolidation tests passed. The remote readback confirmed [the implementation commit](https://github.com/azurras/builder/commit/d91ecd8678a6e6c8b06855f889a69e6c42a300df).

## Project

builder

## Plan Format

task-contract-v3
