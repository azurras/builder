# Spec: Rename test reports to verification reports

- **Status:** `reviewed`
- **Project:** `builder`
- **Approval:** `report_review` (`3dd7d283c5bd9fb6d3d119d59e1507b5dff3fa66cac3f1ce4db86895b69e20cf`)
- **Revision:** Pending.
- **Last Updated:** `2026-12-22`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/rename-test-reports-to-verification-reports-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Builder calls its evidence a test report even when it covers local execution, manual checks and delivery verification.

- The term appears in the skill, generated titles, command names, paths, validators and publication instructions.

## Goals
- Use Verification Report for new evidence (R-1).
- Move existing reports safely (R-2).
- Preserve evidence and delivery checks (R-3).

## Non-Goals
- Keep native test names and test results where they describe actual tests. Preserve filenames and historical content except for the single cross-report link target.
- Keep runtime transcripts local by default. Do not change when a durable report is required.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Rename the skill to write-verification-report. Update report headings, templates, helper names, active callers, metadata and examples. |
| R-2 | Move docs/test-reports to docs/verification-reports. Refresh indexes, update active links and keep historical evidence readable. |
| R-3 | Update Builder publication and spoke preflight together. Retain candidate, criterion, approval and proof requirements. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | New reports use Verification Report. Commands and guidance use the new names. The recorder still supports standalone and spec-bound evidence. |
| AC-2 | R-2 | Keep 301 reports byte-identical. Change only the October 4 CI report link to its sibling filename. Maintain only specs and verification reports. |
| AC-3 | R-3 | Current and historical report formats validate under the new path. Missing proof, wrong projects, stale candidates and invalid paths fail. |

## Verification
Run local checks on one committed candidate and inspect the actual outputs.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Exercise record, render, save and validate commands. Check discovery, references and generated titles. | Pending | Pending. |
| AC-2 | Compare all 302 paths and blobs. Verify the exact link replacement at line 88. Run refresh and link validation. | Pending | Pending. |
| AC-3 | Run positive and negative preflight and publication cases. Run check_all.py including grader controls. | Pending | Pending. |

## Architecture

### Current Architecture
- Current writers and consumers use the test report name.

```mermaid
flowchart TD
    Recorder --> TestReport --> Preflight
```

### New Architecture
- One verification report skill serves recording, validation and publication.

```mermaid
flowchart TD
    Recorder --> VerificationReport --> Preflight
```

#### Impact
- Use the new skill and folder for future work. Previous reports remain available.

## Assumptions
- Git preserves the previous folder in earlier revisions.

## Risks
- A partial rename can break a caller. Check the full delivery path and the generated index.
- Bulk moves can alter evidence. Compare the original and moved Git blobs.

## Definition of Done
- [ ] The requester explicitly approves this reviewed contract before implementation.
- [ ] Every criterion passes verification on the committed candidate.
- [ ] Independent combined review returns ready with zero blockers.

## Open Questions
- None.

## Implementation Notes
- The requester proposed this change to Builder. No source issue applies.
- Revised draft `54f9619e6774d6acc8edc21737b6e9ccf02871fbb91d31f2d909b72efd5f6c20` to preserve the October 4 cross-report link after migration.
- The Approval header records independent review only. The reviewer found zero blockers. Human approval is pending.
