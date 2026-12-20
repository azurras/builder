# Make the spec authoritative for each change

## Project
builder

## Status
complete

## Problem
At 1338c21 the last change added 559 documentation lines and needed three pushes. A criterion count omits the original obligations.

## Intended Outcome
Keep one durable agreement from scope through delivery. Let the agent adapt its working plan locally.

## Goals
Preserve traceable obligations (R-1), enforce evidence (R-2) and remove duplicate publication (R-3).

## Non-goals
Leave historical documents intact. Keep CI, independent review, local application proof and deployment controls.

## Current Behavior
Fast work can omit a record. Full work publishes the task sequence, transcripts and closeout separately.

## Proposed Behavior
Both tracks use a reviewed spec. Only the execution sequence stays private. Publish the spec with the verified result.

## Requirements
R-1 | Require one persistent spec per change with scope, planning rationale, acceptance criteria and revision history.
R-2 | Check every criterion against actual evidence for the verified revision. Refuse missing or stale proof.
R-3 | Keep working plans and raw logs local by default. Publish once per repository and preserve legacy records.

## Acceptance Criteria
AC-1 | R-1 | The hub indexes and validates specs and refuses missing sections, broken mappings and silent contract edits.
AC-2 | R-2 | Spoke preflight requires a matching reviewed spec and candidate with complete runtime coverage or a justified native path.
AC-3 | R-2 | Builder publication refuses changes without a completed matching spec. Failed or missing results block completion.
AC-4 | R-3 | Both tracks separate internal plans from specs. Existing records pass full validation and the new change uses one Builder push.

## Constraints
Use local Python and Git. No paid service, live spoke PR, production access or history rewrite.

## Design Decisions
Keep specs under docs/specs. Use a reviewed contract fingerprint and require a new review for changes. Capture concise results in the spec.

## Risks
A count or old plan could bypass validation. Test retired CLI paths. Preserve the verified source tree when adding the final spec.

## Verification Strategy
AC-1 | Validate this record and mutate sections, references and reviewed wording. Invalid records must fail.
AC-2 | Run local Git preflight controls with passing, incomplete and stale evidence. Only matching evidence can pass.
AC-3 | Exercise publication checks against missing, stale and valid records. Only the verified tree may ship.
AC-4 | Run all native tests and the hub check. Inspect routing, outgoing commits and remote readback.

## Regression Protection
Exercise the spec validator, preflight and publication gates in the native suite.

## Open Questions
None.

## Revision History
Initial request approved in chat. No scope changes.

## Proof Mode
runtime

## Review
/root/plan | f21653c5f2ddde3c40a4fc1c293608d5d4b2c268cc8e52250ad42fd31352284e

## Candidate
e75b53260e9621e80c5e60ade14b2dc8912ff893

## Completion Evidence
AC-1 | PASS | check_spec accepted the reviewed record. It rejected changed wording, a missing Risks section and an undefined requirement.
AC-2 | PASS | Local spoke preflight accepted matching runtime and native fixtures. It rejected stale HEAD and missing AC-2 coverage, including a follow-up that only named AC-2.
AC-3 | PASS | Local bare remotes stayed unchanged for missing, failed and stale evidence. Only the valid publication moved main. Native tests also checked retry.
AC-4 | PASS | Both tracks use a private checklist and one spec. All 232 tests in 20 files passed in 30.25 seconds. The hub validated 549 schemas. Seed 42 covered 128 fragments and 630 model transitions. One Builder push is prepared for remote verification.

## Outcome
The spec governs both delivery tracks. Review by /root/implementation exposed a scope gap before the first section and a recorder edit to captured output. Both regressions failed before correction and passed afterwards. Re-review cleared e75b532. Independent evidence review by /root/verification cleared all 15 checks for e75b532 with zero blockers. Local tests used isolated Git remotes. No live spoke or production action.
