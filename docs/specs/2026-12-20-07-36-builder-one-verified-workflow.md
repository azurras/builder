# Use one verified delivery workflow

## Project
builder
## Status
complete
## Problem
At 0e0e0ee the file count determines how agents review work. This adds a routing decision even though every change needs proof.
## Intended Outcome
Users can expect the same accountability for every change.
## Goals
Remove routing by size (R-1) and keep verification mandatory (R-2).
## Non-goals
Preserve historical records, direct answers, limited requests and existing CI, merge and deployment gates.
## Current Behavior
The dev loop offers two routes with different review timing.
## Proposed Behavior
Review the spec, implement, verify every criterion, review the diff and evidence together, then publish once per repository. Failure stops publication.
## Requirements
R-1 | Give Builder and spokes one implementation workflow regardless of size.
R-2 | Require candidate-specific proof and independent review before publication. Scale checks to risk.
## Acceptance Criteria
AC-1 | R-1 | Active guidance and metadata use one six-step procedure with no file-count exception.
AC-2 | R-2 | A text correction and an application change both require proof for each criterion and combined independent review after verification.
AC-3 | R-2 | Failed or incomplete checks prevent delivery. Application execution, CI, candidate pins and remote readback remain required where applicable.
## Constraints
Use one checkout and one Builder push. Keep working plans and transcripts local.
## Design Decisions
Use one spec review and one combined implementation and evidence review. Increase test depth for risky changes.
## Risks
Stale references can restore a shortcut. Scan active instructions and test step ordering. Restore prior guidance through reviewed delivery if necessary.
## Verification Strategy
AC-1 | Scan active instructions and skill metadata. Check exactly six ordered steps.
AC-2 | Trace a typo and an application change through both reviews. Verify the combined review follows proof.
AC-3 | Inspect failure and retry rules. Run the native suite including negative publication tests and validate the hub.
## Proof Mode
native | Only workflow guidance, skill metadata and their regression tests change. No application or executable delivery helper changes.
## Regression Protection
Test the active routing and review sequence in the native suite.
## Open Questions
None.
## Revision History
The requester approved removing the separate route and retaining mandatory verification.
## Review
/root/plan | e9ce657ca43e6763fbde871ba3dea5a9035aacd5c2e3833282ce03ad440d02e8
## Candidate
6ad646b79572b784bef9cb8c57342c74e99e5da5
## Completion Evidence
AC-1 | PASS | Both new tests failed on the prior instructions. All 14 skill checks now pass. The scan found no obsolete routing in active guidance or metadata.
AC-2 | PASS | Traced steps 1 through 6. A standalone typo requires context and applicable link checks. An app change requires local execution before a PR. Both require evidence for every criterion before combined independent review.
AC-3 | PASS | All 234 tests in 20 files passed in 28.2 seconds, including failed proof, stale candidates and retry controls. The hub checked 550 schemas. Seed 42 covered 128 fragments and 630 transitions. Spoke instructions retain CI, pinned merge and readback.
## Outcome
One workflow covers all implementation work. The verification depth depends on the risk. Review found an obsolete instruction to verify after review. The new ordering assertion failed before removal and passed afterward. Combined reviewer /root/implementation found 6ad646b ready with zero blockers. No application or production change.
