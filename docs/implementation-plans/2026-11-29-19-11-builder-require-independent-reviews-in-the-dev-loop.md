# Require independent reviews in the dev loop

## Status of Change
complete

## Overview

> [!IMPORTANT]
> A delivery agent can start the dev loop by either name. An independent reviewer checks the plan before implementation and the finished change before local runtime verification and publication.

## Problem

The current skill combines plan creation and review in step 2. It combines implementation and review in step 3. An author can perform both reviews alone. The metadata does not name the dev loop.

## Goals

- Route “dev loop” requests to the existing skill (AC-1).
- Give each review its own step and completion condition (AC-2, AC-3).
- Preserve the delivery paths that use the step numbers (AC-4).

## Non Goals

| Exclusion | Reason |
|---|---|
| Require public GitHub reviews or a new human approval | An independent reviewer can work locally. |
| Create a second skill, change the small-change definition or add a new review document | The request changes one delivery procedure. |

## Requirements

| ID | Done when |
|---|---|
| AC-1 | Instructions, skill discovery metadata and the README identify dev loop as another name for deliver-change. |
| AC-2 | A distinct step sends the draft plan to someone who did not author it. Only a zero-blocker verdict on the current plan permits publication as ready and implementation. |
| AC-3 | A distinct step sends the completed implementation to someone who did not implement it. Remaining blockers return to the author for fixes, checks and another independent review. |
| AC-4 | Planning-only, fast-track, resume, changed revisions and spoke publication follow the correct steps. The verified change reaches Builder main. |

## Design

Use nine steps in order. Scope, plan, independent plan review, implement, independent implementation review, verify, publish, record and close. Put shared rules for independence, review evidence and re-review in deliver-change. Reuse the existing plan, code quality and writing skills. Update the instructions that call these steps.

## Decisions

| Choice | Reason |
|---|---|
| Use a separate read-only reviewer for each artifact | The reviewer must be independent of the author of the artifact under review. |
| Use an available reviewer agent for the handoff | The workflow can continue without asking the user for routine approval. |
| Keep the fast track | A change without a new or materially revised plan still needs independent implementation review. |
| Give review handoffs their own inputs and return format | A draft plan has no publication link. A finished local diff may have no remote commit, plan or runtime report. |
| Record verdicts with existing delivery records | The next agent can tell whether the verdict still covers the artifact. |

## Open Questions

None.

## Verification

**Runtime proof not applicable:** These changes affect workflow instructions and skill metadata. Builder has no application to start for this change.

| ID | Check |
|---|---|
| AC-1 | Inspect the skill descriptions, alias and README entry. Confirm that the canonical invocation still works. |
| AC-2 | Send this plan to an independent reviewer. Fix each blocker and obtain a ready verdict before implementing. Check the planning-only path and the response to a changed plan. |
| AC-3 | Send the completed diff and native results to an independent reviewer. Resolve blockers and recheck the final diff before publishing. |
| AC-4 | Trace all nine steps, the fast track, a later CI fix and stale review evidence. Validate the affected skills, run discovery tests and the hub check, then confirm publication. |

## Implementation Notes

### 2026-11-29 - Support review before publication

- **Change:** Added review-specific handoff and return instructions to the planned coordination changes.
- **Reason:** The independent plan reviewer found that the generic handoff expects publication and runtime evidence too early.
- **Impact:** Verify the draft path and hash for plan review. Verify the scoped diff identity and available checks for implementation review, including the fast track.

### 2026-11-29 - Independent plan review passed

- **Change:** The independent reviewer dev_loop_plan_reviewer returned ready with zero blockers and zero warnings for draft `827d7a2e89f3fa35cb21880f804c1cb53b7c2782`.
- **Reason:** The revised plan covers unpublished artifacts and verification after rollback. The initial review of `c9647d2f90f95ee6bfc4b4d6677e4cda37b233e8` returned one blocker and one warning.
- **Impact:** The plan is ready for execution against Builder base `db9c3cb`.

### 2026-11-29 - Independent implementation review passed

- **Change:** Independent reviewer dev_loop_impl_reviewer returned ready with zero blockers and zero warnings for the ten workflow files. The scoped diff from 0e4e49a has SHA-256 ec7f00686dcca1c003d752585e2a068d7d3358f57acd374197a729e0bb63e021.
- **Reason:** The reviewer traced the plan-only path, fast track, resume, later edits and spoke CI fixes against all nine steps.
- **Impact:** AC-1 through AC-4 passed local verification. All 189 Builder tests passed. The four affected skills validated. The hub check passed with its eight historical warnings.

## References

- The user requested the alias and both independent reviews.
- Inspected Builder main at `db9c3cb`. Read the deliver-change steps, plan review contract, review-code-quality, spoke step mapping, and dated memory instructions.
- [Plan review contract](../../.agents/skills/write-implementation-plan/references/review.md)
- [Code quality review](../../.agents/skills/review-code-quality/SKILL.md)

## Tasks Instructions

### Task 1 - Separate the two reviews and update their callers

Required skill: write-chris-street-style-code

1. Update the skill alias, routing and numbered steps.
2. Specify who reviews each artifact, what evidence they receive, and how the author resolves blockers.
3. Update the references to delivery steps and review ownership.
4. Verify the routes and send the finished diff to the independent reviewer.

| Contract | Detail |
|---|---|
| **Dependencies** | The independent plan reviewer reports zero blockers. |
| **Files** | The files listed in Expected Changes. |
| **Symbols** | Skill descriptions, scope table, fast track, steps 2–9, resume, plan readiness and spoke step mappings. |
| **Inspection** | At `db9c3cb`, the delivery skill has seven steps. Spoke publication and dated memory refer to their numbers. |
| **Behavior** | Each review repeats after fixes until it covers the current work and reports zero blockers. |
| **Invariants** | Keep authorization limits, required checks, runtime proof and publication order. Keep standalone review requests read-only. |
| **Boundary/API** | Keep the `deliver-change` skill name and all helper command interfaces. |
| **Effects and failures** | Missing independent evidence leaves the review step open. Later material edits need current review evidence. |
| **Tests and evidence** | Trace both review loops and the small-change path. Record the reviewers and verdicts for this change. |
| **Verification** | Run the skill validators, discovery tests, hub check and independent implementation review. |

## Branch

Builder main at `db9c3cb`.

## Assumptions

The dev loop can use an independent agent or person with access to the artifact. External messages require existing authorization.

## Expected Changes

| Area | Change |
|---|---|
| deliver-change/SKILL.md and agents/openai.yaml | Add the alias, distinct review steps and repeat conditions. |
| deliver-change/references/coordination.md | Accept the draft path and hash for plan review or the scoped diff identity for implementation review. Return the independent verdict and findings. |
| AGENTS.md and README.md | Make the alias and both reviews discoverable. |
| write-implementation-plan/SKILL.md and its plan and review references | Align plan drafting, independent review and readiness for publication. |
| publish-spoke-changes/SKILL.md and save-session-memory/SKILL.md | Correct step references and preserve review through later implementation changes. |

## Rollback or Recovery

Revert the workflow change as one commit. Verify the restored delivery sequence against the parent revision and rerun the discovery and hub checks. Preserve existing review evidence and completed plans.

## Risks

| Risk | Mitigation |
|---|---|
| A self-review or an old verdict clears a review step. | Require the independent reviewer's verdict on identifiable content. |
| A fast-track or post-CI fix skips implementation review. | Trace both paths before publication. |

## Outcome

| ID | Result and evidence |
|---|---|
| AC-1 | Passed. The skill description, default prompt, README and Builder instructions identify the dev loop. The canonical invocation remains `$deliver-change`. |
| AC-2 | Passed. The independent plan reviewer found one blocker in the draft. The author corrected it. The reviewer cleared the revised plan before publication in `0e4e49a`. |
| AC-3 | Passed. The independent implementation reviewer cleared the full scoped change with zero blockers and zero warnings. Implementation Notes identify the exact diff. |
| AC-4 | Passed. The reviewer traced the normal, fast-track, resume and CI correction paths. All 189 Builder tests passed. The remote main reference matched [the workflow commit](https://github.com/azurras/builder/commit/567364d83031c21e73af65e36a6ef9194b629334). |

## Project
builder

## Plan Format
task-contract-v3
