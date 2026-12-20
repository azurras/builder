# Automate local quality checks

## Status of Change

complete

## Overview

Give both Builder delivery tracks automatic static analysis, model checking and generated regression cases. Run all checks locally with the Python standard library.

## Problem

At adf847d the hub checks imports but does not explore behavior. record_run uses a four-backtick fence even if the output contains a longer delimiter. Preflight searches the entire report for a revision. Unrelated output can therefore supply the candidate identity.

## Goals

- Enforce objective coding constraints during normal validation (AC-1).
- Explore evidence decisions and generate new regression inputs automatically (AC-2, AC-3).
- Bind preflight to an explicit candidate and publish measured proof (AC-4, AC-5).

## Non Goals

Keep applications, external services, paid runners, schedules and production unchanged. The requester selected the shared local loop. Prove the finite abstraction only. Do not claim arbitrary programs are correct.

## Requirements

| ID | Requirement |
|---|---|
| AC-1 | The hub reports the location and repair for mutable literal defaults, bare or broad exception handlers that discard failures, and production assert statements that disappear under optimization. Exclude tests. |
| AC-2 | Explore all reachable pairs of the real report completion state and an independent reference model over a defined finite alphabet. Return a shortest failing trace for a divergent transition. |
| AC-3 | Check and refresh automatically run local model checks and seeded generation of Markdown evidence. Print counts and the replay seed. Minimize a failing example. Preserve output with embedded fences and headings. |
| AC-4 | New reports show the full available candidate revision in Branch. Preflight accepts one explicit matching Branch identity, including the documented short form. Reject conflicting, absent and log-only matches. Keep historical files readable. |
| AC-5 | Run the suite, exercise the committed tools, review evidence and verify publication to Builder main without paid execution. |

## Design

Keep production transitions and safe fencing in runtime_evidence. Put independent reference checks and input generation in the shared library. Invoke them from the hub with a fresh local seed and a replay option. Never import code from a supplied fixture root. Extend the existing syntax tree pass. Require the documented Branch line for new preflight submissions. Exercise representative defects with test doubles and scratch fixtures.

## Decisions

Use the full loop for shared gates. A finite product traversal checks all sequence lengths in the chosen abstraction. Seeded input generation complements that proof. No packages, network services or metered jobs are needed. Keep external proof assistants optional for problems outside this domain.

## Open Questions

None.

## Verification

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Run valid and invalid Python fixtures. | The hub rejects each prohibited construct with a file and line. Controls pass. |
| AC-2 | Run the product traversal and inject an implementation that forgets an earlier failure. | The real decision agrees. The mutant yields a shortest counterexample. |
| AC-3 | Replay a seed twice and vary it. Generate long closing delimiters and heading text. Exercise the prior formatter as a mutant. | Counts and inputs reproduce. The old version fails and the new one protects all structural headings. |
| AC-4 | Render a full revision. Exercise real preflight on fixture reports with short, stale and log-only identities. | Only an explicit matching candidate passes. |
| AC-5 | Run python .agents/run_tests.py and the committed hub CLI. Compare the remote files. | Native checks pass and origin/main contains the reviewed code and evidence. |

## Implementation Notes

### 2026-12-19 - Review the scope and reproduce the defects

- **Change:** Independent reviewer /root/plan found 96db03d6 ready with zero blockers. Reproduced the two failures on adf847d.
- **Reason:** Four backticks exposed a fake heading and hid Project. The old matcher found abc1234 in output despite a stale Branch.
- **Impact:** Use the existing fence-aware heading parser. Limit proof claims to the stated model.

### 2026-12-19 - Expand exception checks

- **Change:** Independent reviewer /root/implementation found one blocker on feb18678. Added failing controls for qualified built-ins, silent continue, break and constant return. Fixed those cases and checked that the fixture compiles.
- **Reason:** The first static check missed failures that a loop discarded. A bare handler also needs to appear last in valid Python.
- **Impact:** Final review of 516f7d284446ebdad780234db70f31f955e23a91 against 45eb8e8 returned ready with zero blockers or warnings. The eight quality tests pass. The initial preflight regression returned 0 on the stale report before the fix and 1 after it.

### 2026-12-19 - Verify local execution

- **Change:** Independent reviewer /root/verification found df655a5b ready with zero blockers for 8b3f3f1.
- **Reason:** The two broken controls yielded a two-event trace and a four-backtick input. The corrected controls passed.
- **Impact:** The checks run during local hub validation. The completion proof applies only to the stated finite alphabet.

## References

- User request on 2026-12-19 to continue the shared loop at no added cost.
- [Prior static check](2026-12-19-21-37-builder-enforce-skill-import-boundaries.md) and [recorder](../../.agents/skills/write-test-report/scripts/record_run.py) at adf847d.

## Tasks Instructions

### Task 1 - Check the evidence pipeline on every hub run

Required skill: write-chris-street-style-code

1. Reproduce a broken fence and a stale Branch with a current ID elsewhere. Add controls and negative tests.
2. Extract the completion transition. Traverse it against a reference model. Generate and shrink fence examples. Integrate checks with the hub and enforce Branch identity.
3. Document the replay command and scope. Run native tests. Review, commit, exercise the candidate and publish the report and change.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit .agents/lib/runtime_evidence.py and add .agents/lib/quality_checks.py beside it. Update .agents/skills/publish-builder-changes/scripts/check_hub.py and validate_hub_state.py, .agents/skills/write-test-report/scripts/record_run.py and .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py. Align the affected skills, metadata and dev loop. Add .agents/tests/test_quality_checks.py beside test_skill_imports.py and extend existing CLI tests. |
| **Symbols** | Add completion transitions, check_quality and a Branch matcher. Update fenced, render_report and validate_skill_imports. |
| **Inspection** | At adf847d the renderer checks all revisions in a batch. The fixed fence and whole-report search can confuse observations with metadata. |
| **Behavior** | Check all reachable model states and generate fresh inputs on hub runs. Report replay information on failure. |
| **Invariants** | Keep all independent reviews, native tests, isolation and publication checks. Do not execute fixture code. |
| **Boundary/API** | Preserve check and refresh modes. Accept a replay seed. Retain the documented short Branch form and require it for preflight. |
| **Effects and failures** | Inspect source and synthetic observations in memory. Return nonzero on violations. Only refresh writes indexes. |
| **Tests and evidence** | Check valid controls, malicious-looking literal output, failing mutants and repeated seeds. Verify actual output and status with record_run. |
| **Verification** | Check AC-1 through AC-5 with native tests, committed CLI cases and remote readback. |

## Branch

Builder main at adf847d.

## Assumptions

Inspect the Python version and the documented Branch form before enabling the check. Review ambiguous historical submissions before reuse.

## Expected Changes

Add local automatic checks and fail closed on ambiguous candidate evidence. Update the shared skills and tests.

## Rollback or Recovery

Revert the scoped change through Builder publication. Rerun the suite and hub check. No service or persistent data migration applies.

## Risks

Generated cases sample a bounded input family. Keep fixed regressions for known failures. A short legacy revision can be ambiguous. Prefer full IDs in new evidence.

## Outcome

[Runtime evidence](../test-reports/2026-12-19-21-50-builder-automate-local-quality-checks.md) covers nine CLI cases.

- AC-1 met. Refresh rejected three source defects at lines 1, 2 and 5. The repaired fixture passed.
- AC-2 met. The product search verified 63 reachable pairs and 630 transitions. A broken transition produced a shortest two-observation trace.
- AC-3 met. Check and refresh generated 128 examples each. Replayed seed 42 and varied it with 17. A nine-backtick output remained literal.
- AC-4 met. The renderer emitted the full candidate ID. Spoke preflight accepted the documented short form and rejected a stale Branch despite a matching log entry.
- AC-5 met. All 220 tests in 19 files passed. Remote main at ff22ee2 contained the reviewed report df655a5b and the unchanged code from 8b3f3f1. No paid runner or service was added.

## Project

builder

## Plan Format

task-contract-v3
