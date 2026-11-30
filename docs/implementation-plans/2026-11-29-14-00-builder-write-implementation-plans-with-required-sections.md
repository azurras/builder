# Write implementation plans with the required sections

## Status of Change
complete

## Overview

> [!IMPORTANT]
> Give plan authors a complete, enforceable outline in Simplified Technical English.

## Problem

The user requested fourteen elements. Several existing sections serve the same purposes under different names. Decisions currently have no section of their own.

## Goals

- Make the requested outline usable for authors and reviewers (AC-1).
- Validate the format throughout the plan lifecycle (AC-2).
- Keep older plans usable and publish the change (AC-3).

## Non Goals

| Exclusion | Reason |
|---|---|
| Migrate unrelated historical plans | Their original records and validation contracts still apply. |
| Change test report schemas | The request concerns plans. |

## Requirements

| ID | Done when |
|---|---|
| AC-1 | The skill and example explain all fourteen requested elements, including how to give executable task instructions. |
| AC-2 | New saves require a title and each named section. Requirements map to verification, notes append in order, and complete plans report results. |
| AC-3 | Earlier formats still validate and update. Builder tests pass and the change reaches main. |

## References

- **Request:** Rewrite write-implementation-plan and require the supplied outline.
- **Inspected:** The plan skill and helpers, artifact_quality.py, tests, resume instructions and the no-runtime PR preflight.
- **Writing guidance:** [Write Simplified Technical English](../../.agents/skills/write-simplified-technical-english/SKILL.md).

## Branch

Builder main at `bb44525`.

## Assumptions

A descriptive H1 supplies the title. Preserve existing task contracts and the `AC-N` requirement IDs.

## Open Questions

None.

## Design

Introduce `task-contract-v3`. Use Status of Change, Overview, Problem, Goals, Non Goals, Requirements, Design, Decisions, Open Questions, Verification, Implementation Notes, References and Tasks Instructions. Keep Branch, Assumptions, Expected Changes, Rollback or Recovery, Risks, Outcome, Project and Plan Format. Each requested section has one source of truth.

## Decisions

| Decision | Reason |
|---|---|
| Use the first H1 as the title. | The index and Markdown readers already use it. |
| Give new plans their own format version. | Historical records must remain valid under the rules used to write them. |
| Put numbered acceptance conditions in Requirements. | Authors can trace each requirement through Verification and Outcome without repeating it. |

## Expected Changes

| Area | Change |
|---|---|
| Plan instructions and references | Explain how to write, review and maintain a plan. Provide a finished example. |
| Validation, updates and tests | Select headings by format. Enforce the requested structure for new plans. |
| Delivery and verification | Find both status headings. Use the current names in instructions. |

## Tasks Instructions

### Task 1 - Enforce the new plan contract

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | Use the agreed v3 headings below. |
| **Files** | Shared validator and plan update helper. |
| **Symbols** | Existing v2 validation and status/log edits in artifact_quality.py and log_plan_change.py. |
| **Inspection** | Read the affected implementation, documentation and tests at `bb44525`. |
| **Behavior** | Select the format before validating or updating. Preserve evidence checks and older formats. |
| **Invariants** | Keep acceptance checks, historical records and project ownership. |
| **Boundary/API** | Keep existing command names and arguments. |
| **Effects and failures** | Invalid input must leave the saved plan intact. |
| **Tests and evidence** | Accept a valid v3 plan. Reject a missing title or section. Preserve other bytes when appending notes. |
| **Verification** | Run the relevant native checks and review the resulting document. |

### Task 2 - Write the skill and its working example

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | Use the agreed v3 headings below. |
| **Files** | Plan skill, metadata and all five references. |
| **Symbols** | Plan, review, update and validate modes and the completed example. |
| **Inspection** | Read the affected implementation, documentation and tests at `bb44525`. |
| **Behavior** | Explain what to write in each section. Give verifiable steps for planning, implementation and closure. |
| **Invariants** | Keep acceptance checks, historical records and project ownership. |
| **Boundary/API** | Keep existing command names and arguments. |
| **Effects and failures** | Invalid input must leave the saved plan intact. |
| **Tests and evidence** | Validate the example and review it against the writing rules. |
| **Verification** | Run the relevant native checks and review the resulting document. |

### Task 3 - Verify all entrypoints and align callers

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | Use the agreed v3 headings below. |
| **Files** | Artifact quality tests, delivery and verification instructions, AGENTS.md. |
| **Symbols** | The save, validate, log, resume and publication paths. |
| **Inspection** | Read the affected implementation, documentation and tests at `bb44525`. |
| **Behavior** | New plans use one set of headings. Older plans still support review and updates. |
| **Invariants** | Keep acceptance checks, historical records and project ownership. |
| **Boundary/API** | Keep existing command names and arguments. |
| **Effects and failures** | Invalid input must leave the saved plan intact. |
| **Tests and evidence** | Exercise v3 and v2 in scratch directories and run the Builder suite. |
| **Verification** | Run the relevant native checks and review the resulting document. |

## Verification

**Runtime proof not applicable:** Builder has no application for this change. Exercise its Markdown helpers through their public commands.

| AC | Verification |
|---|---|
| AC-1 | Inspect the entrypoint and example. Run the skill validator. |
| AC-2 | Save a valid plan, reject invalid plans, append a note, update status and validate the outcome. |
| AC-3 | Test existing formats, run the complete suite and verify the remote commit. |

## Rollback or Recovery

Restore the previous instructions and helpers together. Preserve support for any v3 plans already published before rollback.

## Risks

| Risk | Mitigation |
|---|---|
| A renamed heading hides a status, requirement or note. | Exercise save, resume, update, validate and hub checks against both formats. |

## Implementation Notes

### 2026-11-29 - Use the new format for this plan

- **Change:** Converted this plan after publishing the initial plan in v2.
- **Reason:** The first checkpoint needed to pass the validator on main. The conversion exercises the new format on this change.
- **Impact:** The task contracts and AC IDs stay the same. Historical plans keep their own format.

## Outcome

> [!TIP]
> Builder now requires the fourteen requested elements for new implementation plans.

| ID | Result | Evidence |
|---|---|---|
| AC-1 | ✅ Met | The [section guide](../../.agents/skills/write-implementation-plan/SKILL.md) explains each heading. The [completed example](../../.agents/skills/write-implementation-plan/references/example.md) shows how tasks, requirements and verification fit together. The skill validator passed. |
| AC-2 | ✅ Met | The CLI saved a new plan, appended a dated note and updated its status. Removing Decisions caused the next save to fail. The original file remained intact. |
| AC-3 | ✅ Met | All 189 Builder tests and the hub check passed. Review confirmed that v2 and unversioned examples still validate. Builder published [687a431](https://github.com/azurras/builder/commit/687a4310ff6cda1211b437987c6ec461cdbf01e7). |

## Project

builder

## Plan Format
task-contract-v3
