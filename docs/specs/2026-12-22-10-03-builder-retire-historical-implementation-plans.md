# Spec: Retire historical implementation plans

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `plan_retirement_review` (`f395476415eb146a08c49fe89f7a9dfaf38497414fec206daaa26ef1dea8f255`)
- **Revision:** `504ec0a48b3ec2f7037168a27e578670eea6a967`
- **Last Updated:** `2026-12-22`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/retire-historical-implementation-plans-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Agents keep implementation checklists local. The requester wants to delete historical plans and retire their tooling.

- Builder still indexes and validates 254 archived plans.
- The same skill contains the current spec generator and the obsolete plan commands.

## Goals
- Remove the plan archive and obsolete commands under R-1.
- Preserve spec authoring, independent review and report checks under R-2.
- Preserve citations in historical test reports under R-3.

## Non-Goals
- Do not rewrite Git history, edit spokes, publish private checklists or create another archive.
- Keep the existing spec contract and the standalone report coverage option.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Delete the plan folder, plan scripts, ledger helper, templates, validators and plan options. Remove plan support from publication and hub checks. |
| R-2 | Move spec authoring to write-change-spec. Keep local planning, review, registry checks, report validation and delivery gates. |
| R-3 | Redirect historical report links to the last committed plan files. Preserve report content and fragments. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | The archive and plan tools are absent. Both report commands reject --plan. Refresh generates two indexes and rejects a restored plan folder. |
| AC-2 | R-2 | The renamed skill creates valid specs. Reports require matching evidence for each spec criterion. Hub checks, evals and publication tests pass. |
| AC-3 | R-3 | Each rewritten link preserves the baseline target and fragment. No report needs a local plan. |

## Verification
Run CLI cases and native tests against one committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect the tree. Exercise invalid CLI options and refresh with and without the old folder. | PASS | Removed 254 plans, the index and the old skill. Both commands rejected --plan. Refresh created two indexes and rejected the old folder. |
| AC-2 | Create and validate a spec. Test matching and missing evidence. Run check_all.py and the publication preview. | PASS | Spec creation, validation and publication preview passed. Incomplete evidence failed. All 225 tests and 124 grader controls passed. |
| AC-3 | Compare changed reports to baseline Git objects. Check targets, fragments and local links. | PASS | Verified 129 links in 124 reports against 98 Git files and four heading anchors. Hub link checks passed. |

## Architecture

### Current Architecture
- One skill owns spec creation and plan scripts. Hub checks and report commands parse plans.

```mermaid
flowchart TD
    Skill --> Plans --> Hub
    Skill --> Specs --> Hub
    Plans --> Reports
```

### New Architecture
- The spec skill owns the contract. Agents keep the working checklist local. Reports use the reviewed spec.

```mermaid
flowchart TD
    SpecSkill --> Specs --> Hub
    Specs --> Reports --> Hub
```

#### Impact
- Use write-change-spec for new specs. Historical citations resolve through Git.

## Assumptions
- The current main revision contains all referenced plans.

## Risks
- Report checks share Markdown helpers with plan checks. Keep negative coverage cases and run the full suite.
- Stale callers can reference removed paths. Check skill discovery, commands and citations.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- The requester authorized deletion of all historical plans and retirement of their tooling. No source issue applies.
- plan_retirement_review approved the spec and checklist against `d94c692ad8c68211b3045f41f588871dffb43620` with zero blockers.
- Regression cases detected the old folder and report option before implementation. Four final cases passed in 33.201 seconds.
- Seed 311227 covered 128 fragments and 630 transitions. Seed 712 exercised refresh. The hub validated 328 schemas on the tracked export.
- Two October 5 reports contained doubled carriage returns. Only the edited citation lines changed line endings. All surrounding report text matched.
- The local report binds all three criteria to the reviewed contract. Live model grading was outside scope.
- retirement_final_review inspected the candidate and evidence. Verdict `ready` with zero blockers and zero warnings.
