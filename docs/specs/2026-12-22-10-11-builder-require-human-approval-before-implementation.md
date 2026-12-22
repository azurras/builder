# Spec: Require human approval before implementation

- **Status:** `blocked`
- **Project:** `builder`
- **Approval:** `approval_review` (`0b98eed10d238ac370da593624ed44feb8fd5fe4e534b398b80c64d4134522d4`)
- **Revision:** Pending.
- **Last Updated:** `2026-12-22`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/require-human-approval-before-implementation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Independent review currently permits implementation without a separate decision from the requester.

- The Approval header records the reviewer. Chief of Staff treats reviewed work as ready to implement.
- Agents can present local files that the requester cannot inspect on GitHub.

## Goals
- Require an explicit human decision for each reviewed spec (R-1).
- Bind approval to the reviewed contract (R-2).
- Enforce the decision across Builder and spokes (R-3).
- Publish every reviewed spec to GitHub before presenting it to the requester (R-4).

## Non-Goals
- Keep questions, inspection and review requests read-only. Preserve all existing production and publication safeguards.
- Do not introduce a separate approval service or require approval for each routine task.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | After GitHub publication and readback, present the reviewed spec. Wait for explicit requester approval before implementation or implementation dispatch. |
| R-2 | Record the human decision separately from independent review. Include the approver, decision source, date, published Git revision and exact contract fingerprint. |
| R-3 | Require current approval at implementation readiness, verification and delivery gates. Distinguish waiting work in the digest. Preserve historical records. |
| R-4 | Publish independently reviewed specs and their index to Builder main before presentation. Verify the remote files and link each spec at the verified commit. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | The initial request, agent review, silence and ambiguous replies leave implementation paused. A clear reply can approve multiple identified specs together. |
| AC-2 | R-2 | Contract changes require fresh review, publication, readback and approval. Evidence, progress and local checklist edits preserve approval. Resumption checks the same fingerprint. |
| AC-3 | R-3 | Builder and spoke checks reject missing or stale approvals. Completed historical specs remain readable and cannot authorize a new delivery. |
| AC-4 | R-4 | This applies to initial and revised specs for Builder and spokes. A failed push, missing file or mismatched readback prevents presentation and approval requests. |

## Verification
Run local checks on one committed candidate and inspect the actual outputs.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Exercise workflow evaluations for waiting, refusal, partial approval, approval and planning-only scope. | Pending | Pending. |
| AC-2 | Test changed scope, stale decisions, missing fields, unchanged contracts and evidence-only updates. | Pending | Pending. |
| AC-3 | Run readiness, digest, verification, publication and preflight controls, including legacy and bypass cases. Run check_all.py. | Pending | Pending. |
| AC-4 | Test publication order, pinned links, revised contracts and batch publication. Simulate push failure and missing or stale remote files. | Pending | Pending. |

## Architecture

### Current Architecture
- The reviewer supplies the only recorded decision.

```mermaid
flowchart TD
    Review --> Implementation
```

### New Architecture
- Publish the spec after independent review. Check the remote contents before requesting approval. A changed contract returns to review.

```mermaid
flowchart TD
    Review --> PublishSpec --> VerifyRemote --> PresentLink --> Waiting --> Approved --> Implementation
    Waiting --> Revision --> Review
```

#### Impact
- Agents can research and review before approval. Publish the completed spec with the verified delivery in a separate step. Keep local checklists private.

## Assumptions
- The agent checks the actual requester message. Local validation checks the recorded decision and contract binding.

## Risks
- An agent can mistake a reviewer for the requester. Separate their fields and test reviewer-only evidence.
- Older records lack human decisions. Limit compatibility to historical validation.
- A moving branch can show different content. Use the full commit ID in each GitHub link.

## Definition of Done
- [ ] Verify the published contract on GitHub before presenting it to the requester.
- [ ] The requester explicitly approves this reviewed contract before implementation.
- [ ] Every criterion passes verification on the committed candidate.
- [ ] Independent combined review returns ready with zero blockers.

## Open Questions
- None.

## Implementation Notes
- The requester proposed this change to Builder. No source issue applies.
- The requester requires GitHub publication before presentation. This adds a publication step to the prior contract `af0bb498b4afd7a7301d2edf98e2141595ff514a05d0cc8487b2231d1fcc431c`.
- Cancelled by the requester on 2026-12-22. Do not implement or resume this gate. The requester withdrew authorization.
- Independent review found zero blockers. Test that publishing an amended spec cannot release local implementation commits.
