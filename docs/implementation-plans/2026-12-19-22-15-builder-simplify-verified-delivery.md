# Simplify verified delivery

## Status of Change

complete

## Overview

Give routine changes a short path to publication. Use executable checks to protect the reviewed revision and the evidence for each requirement.

## Problem

At 9cae639 both tracks require the same steps. A routing edit produced 130 record lines for eight instruction additions. The coverage validator accepts an untested criterion in follow-ups. The merge waiter follows a different green head after review.

## Goals

- Bind proof and merge to the actual work (AC-1, AC-2).
- Reduce repeated planning, reporting and validation (AC-3, AC-4).
- Publish verified shared rules and helpers together (AC-5).

## Non Goals

No live PR, deployment, paid service or worktree is needed. Keep CI, application checks, authority boundaries and full review for consequential changes. Project-specific drivers belong to their projects.

## Requirements

| ID | Requirement |
|---|---|
| AC-1 | Count only matching numbered test cases and passing result rows with explicit criterion tags. Reject note-only, fenced, conflicting and failed evidence. Generate the coverage check from recorded cases for planned and compact work. |
| AC-2 | Require a verified full commit ID for every merge, including each queue entry. Refuse a missing, stale or changed head before merge. Retain the atomic head guard, CI and deployment ordering. |
| AC-3 | Both tracks have clear risk boundaries. Routine Builder changes need one publication and no standalone plan. Keep real runtime proof for applications. Require explicit coverage scope in report preflight. |
| AC-4 | Run independent test files concurrently. Reuse successful unchanged document schema checks during refresh. Invalidate reuse for changed content or rules. Keep global link and index checks and a full check. |
| AC-5 | Run native tests and local CLI verification. Publish reviewed code and evidence on Builder main. |

## Design

Use the full loop for this shared gate change. Reuse the recorder and preflight validator. Accept a plan or a compact list of criteria. Keep explicitly ad hoc work distinct. Pass the reviewed SHA to the waiter and use one pin per queue entry. Replace auto-merge instructions with pinned waits. Keep the primary checkout sequential. Reuse only local validation results. Keep cached information outside tracked files.

## Decisions

The user accepted the audit recommendations. Keep one combined independent review for routine executable changes and direct checks for harmless text edits. Replace separate fast-track planning records with the scope, check and result in the existing delivery entry. Use the standard library and offline fixtures.

## Open Questions

None.

## Verification

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Reproduce the follow-up false pass and exercise generated positive, negative and native cases. | Only matched passing evidence clears coverage. |
| AC-2 | Simulate a changed PR before and during CI and a changed queued head. Check a valid control. | No stale merge request. A valid merge uses the pinned ID. |
| AC-3 | Trace a typo, a small executable fix and a workflow change. Exercise compact and planned preflight. | Gates follow risk. Missing evidence scope fails. |
| AC-4 | Run the native suite with bounded parallelism. Refresh twice and change a document. Run a full check. | Reuse skips only unchanged valid schemas. An invalid edit fails. |
| AC-5 | Run committed helpers against scratch inputs and inspect logs and Git readback. | No live merge or production access. Remote main matches reviewed files. |

## Implementation Notes

### 2026-12-19 - Review the shared change

- **Change:** Independent reviewer /root/plan found 64fd9abf ready with zero blockers.
- **Reason:** The evidence rule and revision guard protect the compact route.
- **Impact:** Test changed heads on merged readback. Keep registry and link checks independent of schema reuse.

### 2026-12-20 - Review implementation and test the new checks

- **Change:** Reviewer /root/implementation found one blocker on d083148e. A second inconsistent row could hide behind a valid case. A tag in the case name could also replace recorded criteria. Both regressions failed before the fixes and passed afterwards.
- **Reason:** Every tagged pair must agree. Scoped rendering must check the recorded tags. The initial cache test also expected a different registry diagnostic. Corrected the assertion and verified the exit status.
- **Impact:** The reviewer found 4bb5c4b1f8223504c45dbb7167ab38f0f22d2a4e ready with zero blockers against ba074b1. The native suite passed 230 tests in 19 files in 30.6 seconds with four workers. The cache only skips matching plan and report schemas. Global checks remain active.

### 2026-12-20 - Verify the published candidate

- **Change:** Independent reviewer /root/verification found report bf7d78e7 ready with zero blockers for 0c1f902.
- **Reason:** The two audit failures need negative controls and a valid path through each check.
- **Impact:** All 13 CLI cases passed. GitHub and deployment responses were simulated. Remote main at 5be5374 matched the tested helpers, instructions and reviewed report.

## References

- The user accepted the preceding read-only audit on 2026-12-19.
- [Dev loop](../../.agents/skills/deliver-change/SKILL.md) and [Builder policy](../../AGENTS.md) at 9cae639.

## Tasks Instructions

### Task 1 - Bind delivery to passing evidence and reviewed revisions

Required skill: write-chris-street-style-code

1. Reproduce the missing coverage and changed head cases. Add passing controls and negative tests.
2. Update coverage, renderer, preflight, waiter and queue together. Update the fast track and publication guidance.
3. Add bounded test concurrency and incremental schema validation. Exercise fallback and failure cases.
4. Run native checks. Review the full diff. Commit, exercise the local candidate and publish verified results.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit AGENTS.md, .agents/run_tests.py, .agents/lib/artifact_quality.py and related tests under .agents/tests. Update .agents/skills/deliver-change/scripts/wait_for_github.py, publish-spoke-changes/scripts/preflight_spoke_pr.py, write-test-report/scripts/record_run.py and publish-builder-changes/scripts/check_hub.py and validate_hub_state.py under .agents/skills. Align affected skills, references and metadata. |
| **Symbols** | Change validate_report_covers_plan, render_report, preflight, wait_for_pull_request, merge_queue and hub validation. |
| **Inspection** | At 9cae639 coverage searches free text. The waiter takes the latest head. The runner serializes processes and the hub repeats schema checks. |
| **Behavior** | Reject unproved criteria and head changes. Offer a short path for bounded work. |
| **Invariants** | Require real application evidence, trusted scope, required CI, pinned merge and live ordering. Keep historical reports readable. |
| **Boundary/API** | Add explicit coverage and expected-head inputs. Reject malformed or incomplete arguments before external effects. |
| **Effects and failures** | Use fixture repositories and simulated GitHub commands. Never merge a live PR in tests. Fail closed and retain actionable diagnostics. |
| **Tests and evidence** | Preserve both audit reproductions. Check valid and invalid maps, queue ordering, cache invalidation and worker failure accounting. |
| **Verification** | Run python .agents/run_tests.py, hub validation and recorded local commands for AC-1 through AC-5. |

## Branch

Builder main at 9cae639.

## Assumptions

Use the current recorder's numbered rows and tags. Check fixtures against its actual output. Use a full check when local reuse is unavailable.

## Expected Changes

A smaller routine workflow and stronger shared delivery checks. No spoke changes.

## Rollback or Recovery

Revert the scoped change through normal Builder publication. Run the full hub check and native suite. Reverify any changed candidate before resuming its merge.

## Risks

A missing pin or an older free-form report can stop delivery. Print the required input and rerun verification. Keep automatic checks distinct from semantic review.

## Outcome

The [runtime report](../test-reports/2026-12-20-07-08-builder-simplify-verified-delivery.md) records all 13 cases.

- AC-1 and AC-2 passed. The note failed coverage. A replacement head caused zero merge requests. The unchanged head caused one pinned request in simulation.
- AC-3 passed. Qualifying Builder work uses inline criteria and one publication. Application proof remains required.
- AC-4 passed. Four workers ran the suite. The full check validated 547 schemas in 2063 ms. Refresh reused 547 in 1188 ms. The fixture rejected an invalid edit.
- AC-5 passed. Verified the reviewed files and report on origin/main at 5be5374. No live merge or deployment occurred.

## Project

builder

## Plan Format

task-contract-v3
