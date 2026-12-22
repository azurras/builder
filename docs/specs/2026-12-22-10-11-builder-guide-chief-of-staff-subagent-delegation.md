# Spec: Guide Chief of Staff subagent delegation

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `revised_delegation_review` (`49dd12bdf37e98b55c5d48f5332818618661ff2423fa8ba450f1fa442fa74870`)
- **Revision:** `7d177ab0d510bb3540de5ea427aa3d8317134eb5`
- **Last Updated:** `2026-12-22`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/guide-chief-of-staff-subagent-delegation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Chief of Staff describes roles but gives little direction on when to use subagents or how to coordinate their work.

- Dispatch instructions can result in a written brief without an assigned agent or a checked result.

## Goals
- Make delegation decisions explicit (R-1).
- Define ownership and handoffs (R-2).
- Check that delegation preserves delivery safeguards (R-3).

## Non-Goals
- Keep Chief of Staff read-only. Do not add a background scheduler, mandatory worker count or new service.
- Keep existing independent reviews and checkout restrictions.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Use available subagents for independent reviews and useful parallel investigations. Assign a Manager per independent spec and bounded Workers when tasks can run safely. |
| R-2 | Require explicit ownership, scope, authorization limits, dependencies, acceptance checks and expected returns. Track delegation through results and escalation. |
| R-3 | Keep read-only coordination, isolated spoke workers and one Builder publisher. Add regression coverage to the Chief of Staff evals. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Guidance shows when to delegate, when to work sequentially and how to handle unavailable agents. A written brief alone does not count as delegation. |
| AC-2 | R-2 | Managers check scope and independent spec review before implementation. They verify returned revisions and evidence and obtain independent review before publication. |
| AC-3 | R-3 | Controls reject unauthorized edits, premature dispatch, self-review, shared mutable resources and conflicting publication. Valid assignments pass. |

## Verification
Run local checks on one committed candidate and inspect the actual outputs.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Review examples for a single task, concurrent work, shared files and unavailable capacity. Exercise the decision rubric. | PASS | One Manager keeps dependent work. Two subagents chose parallel review and sequential recovery in separate scenarios. They preserved scope and partial work. |
| AC-2 | Walk through a limited request, stale evidence, a failed worker and successful delivery. Check handoff and return instructions. | PASS | The third subagent checked scope and review, published the spec before presentation in simulation, and checked corrected evidence before delivery. |
| AC-3 | Run the read-only digest, positive and negative eval controls, and check_all.py. Inspect the resulting queue and evaluation rubric. | PASS | Both digest formats left 334 files unchanged. All 86 Chief controls passed. The full suite passed 228 tests and 206 controls. |

## Architecture

### Current Architecture
- Chief of Staff prioritizes work and describes the three roles.

```mermaid
flowchart TD
    Chief --> Brief
```

### New Architecture
- Chief of Staff delegates coordination. Managers own assignment, verification and publication.

```mermaid
flowchart TD
    Chief --> Manager --> Worker --> Evidence --> Manager
    Manager --> IndependentReview
```

#### Impact
- Independent tasks can run concurrently. Shared files and dependent work stay sequential.

## Assumptions
- The host controls available subagents and capacity. If independent review is unavailable, the review gate stays open.

## Risks
- Unnecessary dispatch adds overhead. Keep small dependent tasks with one owner.
- Overlapping assignments can conflict. Check ownership before dispatch and verify returned evidence.

## Definition of Done
- [x] Managers respect existing authority and all required independent reviews.
- [x] Every criterion passes verification on the committed candidate.
- [x] Independent combined review returns ready with zero blockers.

## Open Questions
- None.

## Implementation Notes
- The requester proposed this change to Builder. No source issue applies.
- The requester withdrew mandatory human approval on 2026-12-22. This supersedes that requirement in `1f9aca1b1c13c3176098da16873c003af7ede6a9cb3c744d250f12086bc55d9e`.
- Keep independent review and the scope limits in AGENTS.md. No new human approval step applies.
- Four local cases passed in 35343 ms. The hub used seed 28641. Initial simulations exposed unclear publication and recovery instructions. The updated scenario checks both initial and corrected evidence. Review found a missing publication rule for direct planning. The spec writer now checks publication before presentation and stops after planning when requested.
- The hub checked a tracked export without the unrelated theme draft. Three subagent responses passed again on identical Chief prompts. A fourth passed the direct planning scenario. Other scenarios ran controls only.
- delegation_combined inspected the complete candidate and evidence. The verdict was ready with zero blockers.
