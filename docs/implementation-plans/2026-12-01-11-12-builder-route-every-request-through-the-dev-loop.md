# Route every Builder request through the dev loop

## Status of Change

complete

## Overview

> [!IMPORTANT]
> Agents start with the dev loop for every Builder request. The dev loop selects the procedure and the point at which work ends.

## Problem

At revision 2c004c0, AGENTS.md directs agents to the dev loop for delivery and closure only. It also permits small changes without a plan and omits human plan approval from its list of gates. The skill requires that approval at step 5, but its routing table has no general route for limited requests.

## Goals

- Use one entry point for Builder and spoke requests (AC-1).
- Route limited requests to the applicable specialist or direct answer (AC-2).
- Apply the existing approval gate to every implementation (AC-3).

## Non Goals

- Changes to spoke instructions or application behavior are outside this Builder workflow change.
- Changes to the order of delivery steps are outside this request. Step 5 already defines human approval.

## Requirements

- AC-1. AGENTS.md directs agents to read deliver-change first for every request handled through Builder. The skill and its discovery metadata state the same scope.
- AC-2. The skill routes limited requests, including questions, status checks, planning, review, inspection, and publication-only work. It stops at the requested outcome and preserves each operation's authority limits.
- AC-3. Requests that require implementation follow the plan, independent review, publication, and step 5 approval gates, including fast-track work. Deliver the approved change to Builder main.

## Design

Make AGENTS.md the instruction that selects deliver-change. In deliver-change, use the requested outcome to select a route before invoking a specialist. For a limited request without a named route, use the applicable specialist or answer directly within authorized scope. For a delivery request, use the existing numbered procedure.

## Decisions

Use the current routing table and skill metadata. This keeps the request entry point and delivery rules in one skill. Keep independent review and human approval as separate gates. The user requested both the entry point and the approval sequence.

## Open Questions

None.

## Verification

- AC-1. Read AGENTS.md, the skill frontmatter and its agent metadata. Each identifies deliver-change as the entry point. Run the Builder hub check and skill consolidation tests.
- AC-2. Walk the routing table with a status question, a plan-only request, a read-only review, an inspection and a push-only request. Each case stops at the requested result.
- AC-3. Walk the delivery route with a two-file change and a material plan revision. Both require step 5 approval before implementation. Confirm the change commit on Builder main.
- Runtime proof does not apply because the change edits agent instructions and discovery metadata only. Builder has no application runtime for these files.

## Implementation Notes

### 2026-12-01 - Independent plan review

- Change: The independent reviewer recorded ready with zero blockers for draft 88fa04a87a2ea1b15cce49e44c6ac92828f3c98e at baseline 2c004c0. The review confirmed the timestamped filename after correction.
- Reason: The dev loop requires an independent verdict before publication.
- Impact: Publish the reviewed plan and request human approval in step 5.

### 2026-12-01 - Human plan approval

- Change: The requester approved the published plan at bc85e7d1b156b23ce9827bb21a0e2ed1dd559e5c in the current Codex chat.
- Reason: Step 5 requires explicit human approval after independent review and publication.
- Impact: Implementation can start for the approved scope.

### 2026-12-01 - Independent implementation review

- Change: The independent reviewer reported ready with zero blockers on AGENTS.md blob cfe2d6d, skill blob add429d, and metadata blob c55d57f at baseline bc85e7d.
- Reason: The dev loop requires independent review of the finished change.
- Impact: The reviewed routing was eligible for publication after native checks passed.

## References

- User request in the current Codex chat to make the dev loop the central skill for every request.
- [Builder instructions](../../AGENTS.md) and [dev loop](../../.agents/skills/deliver-change/SKILL.md) inspected at 2c004c0.

## Tasks Instructions

### Task 1 - Centralize request routing

| Field | Instruction |
|---|---|
| Dependencies | Complete independent plan review, publish the plan, and obtain step 5 human approval. |
| Files | AGENTS.md, .agents/skills/deliver-change/SKILL.md, and .agents/skills/deliver-change/agents/openai.yaml. |
| Symbols | Scope and Autonomy, Quality and Delivery, Choose the Scope, skill description, short description and default prompt. |
| Inspection | At 2c004c0 the root scope and quality sections allow implementation routes that conflict with step 5. The existing routing table handles several limited request types. |
| Behavior | Direct every Builder request through deliver-change. Extend its routing for limited requests and add the existing human plan approval gate to the root authority rules. |
| Invariants | Preserve limited scope, existing publication authority, independent reviews and step numbering. Reuse the current plan for fast-track work only when it covers the change. |
| Boundary/API | Agents enter through AGENTS.md and use the skill to select the procedure. Specialist skills own the selected operation. |
| Effects and failures | Edit the three instruction files after approval. If routes conflict, correct the root and skill together before publication. |
| Tests and evidence | Compare the existing root rules with step 5. Exercise the routes in Verification and record the result in the plan. |
| Verification | Run the hub check and skill consolidation tests. Send the scoped diff for independent implementation review before publishing. Confirm AC-1 through AC-3. |

## Branch

Builder main. Start from 2c004c0 and prepare the scoped change in an isolated checkout of current Builder main.

## Assumptions

Builder requests include work in registered spokes that starts in Builder. Spoke instructions continue to own native build and deployment operations.

## Expected Changes

- AGENTS.md makes the dev loop the entry point and aligns scope and approval rules.
- deliver-change expands the limited-request routes and retains the current implementation gates.
- Agent metadata advertises the central routing role.
- Builder records the approved plan and delivery outcome in the normal plan and session-memory checkpoints.

## Rollback or Recovery

If publication fails, retain the commit and check the remote baseline before retrying. If the routing causes a regression, revert the scoped delivery commit and verify instruction links and skill discovery.

## Risks

An agent could interpret central routing as permission to implement a limited request. Test each limited route and state its stop condition.

## Outcome

- AC-1. Met. The root instructions, skill and discovery metadata direct every Builder and spoke request through the dev loop. Hub validation and all 11 skill consolidation tests passed.
- AC-2. Met. Independent review confirmed the stop conditions for questions, status, planning, review, inspection, and publish-only requests.
- AC-3. Met. Independent review confirmed step 5 for standard and fast-track implementation and for material revisions. Builder main reported delivery commit bd1b375ef374d911c156331df997e1718755492b in the remote readback.
- Runtime proof does not apply to these instruction and metadata files. There is no source issue to close.

## Project

builder

## Plan Format

task-contract-v3
