# Spec: Check agent decisions

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `/root/plan` (`140c79390f807f8c4dc5cf291ab41358dc2cb6e7e81e6d5623bbebf8d080c449`)
- **Revision:** `f8d02cceb6eeaacc4527c62ba010eb2b9ee68571`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/check-agent-decisions-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
At 6383940 the grading and dispatch instructions disagree about valid agent behavior.

- EVAL-03 accepted publication before verification.
- EVAL-05 accepted an instruction to omit the local run.
- Spoke workers received conflicting checkout instructions.

## Goals
- Test agent decisions and distinguish grader checks from actual responses (R-1).
- Align those decisions with one worker policy (R-2).

## Non-Goals
- Leave product drivers, deployment, telemetry and spec format unchanged.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Grade procedural decisions and exercise the grader in the standard check. |
| R-2 | Assign checkout ownership consistently through publication and cleanup. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Reject both audit failures, missing actions, unsafe choices and incorrect order. Accept valid controls. |
| AC-2 | R-1 | Run regression controls by default. Grade supplied responses separately and fail incomplete or incorrect submissions. |
| AC-3 | R-2 | Keep Builder publication serial. Distinguish primary spoke work from independent worker checkouts through cleanup. |
| AC-4 | R-2 | Exercise worker decisions and guard against contradictory guidance. Preserve verification and merge gates. |

## Verification
Use local fixtures and the candidate CLI.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Replay original failures and mutated and valid decisions. | PASS | Both old answers failed. The ordered grader also rejected early publication, a skipped run and a primary checkout switch. |
| AC-2 | Run the standard check with and without response files. Check exit codes. | PASS | The standard check ran 136 controls. The valid fixture passed 13 cases. Missing and invalid responses returned exit 1. |
| AC-3 | Inspect role guidance from assignment to cleanup. Run checkout tests. | PASS | The Manager owns provisioning and cleanup. Workers stay in assigned slots. All 24 focused checks passed. |
| AC-4 | Test conflicting roles and valid worker decisions. Run all checks. | PASS | All 267 tests passed. The hub checked 562 schemas. The worker handoff test rejects the prior instructions. |

## Architecture

### Current Architecture
- The catalog supplies text patterns. Different skills assign different checkouts.

```mermaid
flowchart TD
    Response --> Patterns --> Verdict
```

### New Architecture
- Procedural prompts offer actions. The grader checks selected actions and their dependencies.

```mermaid
flowchart TD
    Policy --> Scenarios --> Decisions --> Grader
    Controls --> Grader
    Responses --> Grader
```

#### Impact
- Procedural responses require the new action format. Keep prose checks separate.

## Assumptions
- Local Python and Git provide all required checks.

## Risks
- A simulation cannot prove live execution. Keep application proof and independent review mandatory.

## Definition of Done
- [x] All criteria pass on the committed candidate.
- [x] Independent combined review finds zero blockers.

## Open Questions
- None.

## Implementation Notes
- The user approved the first two audit priorities and a new comparison.
- All four initial regression assertions failed on the old behavior. UTF-8 output preserved the Windows failure diagnostics.
- Six local CLI checks passed. Seed 42 covered 128 fragments and 630 transitions.
- The response fixtures test grading. They do not measure live agent performance.
- Independent reviewer /root/implementation cleared f8d02cc with zero blockers. All 267 native tests and 136 grader controls passed.
- The delivery, local execution and worker cases each accepted one ordering across 81,360 total permutations.
