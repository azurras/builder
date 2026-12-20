# Enforce replayable verification in the dev loop

## Status of Change

complete

## Overview

Give every Builder delivery a way to convert a correction into a durable check. Let agents run feature scenarios, reproduce failures and review measured evidence from one candidate.

## Problem

At a607bb1, deliver-change asks agents to exercise edge cases. Each agent must reconstruct the cases. In record_run.py, render_report can mark mixed or unidentified revisions complete because it tests only the pass count.

## Goals

- Prefer design constraints, static checks and regression tests when an agent needs correction (AC-1).
- Share executable feature maps, exploration and evidence across projects (AC-2, AC-3).
- Reject ambiguous evidence and prove the decision across combinations of states (AC-4, AC-5).

## Non Goals

Do not change individual applications or deploy them. The requester clarified that the target is the shared loop. Do not replace independent review, create unattended production jobs or bypass the sequential checkout rule. Use bounded model checks here. Select external proof tools only for properties that need them.

## Requirements

| ID | Requirement |
|---|---|
| AC-1 | Both delivery tracks route repeated errors to the earliest effective constraint. Reviewers check the regression and its counterexample. Explain remaining judgment calls in the existing plan. |
| AC-2 | A shared CLI lists and validates a reusable feature map and runs a selected feature or all features against an explicit local driver. Reject invalid maps before execution. Ship a working Builder example. |
| AC-3 | Replay happy, negative and boundary inputs with a seed. Record case inputs, expected exit and output, actual results, elapsed time, criterion IDs and revision. Return failure on a mismatch and report measured counts. |
| AC-4 | The recorder must keep failed, unknown and mixed candidate reports in draft. Preserve identified legacy evidence. Check all short combinations of verdict and identity against an independent rule. |
| AC-5 | Integrate feature replay and prevention into verification and review. Publish the reviewed Builder change and measured report to main. |

## Design

Use a reviewed JSON map of user actions with argument vectors and expected results. Keep driver selection on the command line. Use record_run.py for masking, timing and JSONL evidence. Use a fresh evidence file per exploration. Reject malformed expectations and dirty candidate source before execution. Keep failure output for reproduction. Use standard Python tests for an exhaustive bounded check of the report decision.

## Decisions

Use the full dev loop because shared verification changes. The requester corrected the initial site-specific interpretation. Make the capability common to CLI, browser and service drivers. Use native project checks for language rules. Keep skills in Builder and application drivers with product tests. Measure cases and runtime directly. Avoid unsupported claims about defect rates.

## Open Questions

None.

## Verification

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Inspect both tracks and check routing with native tests. | A repeated mistake triggers a check and independent review of the counterexample. |
| AC-2 | List the Builder map, run it and try an invalid map. | Real CLI cases run. Invalid input starts no driver. |
| AC-3 | Repeat a seed. Change one expected output in scratch. Inspect JSONL and totals. | Order repeats and the changed expectation produces a failed case and nonzero exit. |
| AC-4 | Enumerate verdicts with missing and distinct identities. Render mixed, unknown and matching evidence. | Only one identified passing revision can complete. Legacy short IDs still work. |
| AC-5 | Run python .agents/run_tests.py, check the hub, validate the report and read origin/main. | All checks pass and the published files match the candidate. |

## Implementation Notes

### 2026-12-19 - Review the shared scope

- **Change:** Independent reviewer /root/plan found draft 838ab07d ready with zero blockers.
- **Reason:** The requester confirmed the shared delivery loop as the target.
- **Impact:** Review each driver and map before use. Seeded ordering checks order sensitivity only.

### 2026-12-19 - Review the implementation

- **Change:** Reviewer /root/implementation found dcd3c6946fe2f351a3e055285b9f550af23f1cf5 ready with zero blockers against 313ad07.
- **Reason:** Two baseline regressions exposed false completion. The revised rule passes 584 short traces and the shared-prefix case. The native suite passed 208 tests across 17 files.
- **Impact:** Check each driver against its actual candidate. A clean checkout alone cannot identify an external process.

### 2026-12-19 - Verify the committed CLI

- **Change:** Reviewer /root/verification found report 1ca54e1c ready with zero blockers for e47730a.
- **Reason:** The raw runs show the same order on replay, a new order with another seed and one failed check after changing an expectation.
- **Impact:** The shared CLI measures scenario results and order sensitivity. Drivers still own application-specific input generation and isolation.

## References

- The requester accepted the Lauren Tan approach and clarified the shared loop scope on 2026-12-19.
- [Dev loop](../../.agents/skills/deliver-change/SKILL.md) and [recorder](../../.agents/skills/write-test-report/scripts/record_run.py) at a607bb1.
- [Lauren Tan on deterministic checks and runtime verification](https://www.youtube.com/watch?v=O_zcc6Xl12g).

## Tasks Instructions

### Task 1 - Make corrections reproducible

Required skill: write-chris-street-style-code

1. Add a failing regression for ambiguous candidate identity. Exercise the decision with all short state sequences.
2. Add map validation and replay beside compare_responses.py. Reuse record_command and append_case. Test rejected input, a failed assertion and stable replay.
3. Route implementation and review through the prevention and verification steps. Add a reviewed Builder map for a local CLI. Check skill metadata and run the suite.
4. Review and commit the candidate. Run the new CLI twice and inject an incorrect expectation in scratch. Render evidence and publish after review.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit AGENTS.md and .agents/skills/{deliver-change,verify-local-app,write-test-report} entrypoints, references and metadata. Add .agents/skills/verify-local-app/scripts/verify_features.py and references/builder.json. Update .agents/skills/write-test-report/scripts/record_run.py. Add .agents/tests/test_verify_features.py beside test_record_run.py and update recorder tests. |
| **Symbols** | Add load_features and exercise. Update render_report and the independent review handoff. |
| **Inspection** | At a607bb1 render_report ignores absent identities and reports mixed candidates as complete. The verify skill offers compare_responses.py but no replay command. |
| **Behavior** | List named scenarios. Run selected cases with deterministic exploration and summarize actual outcomes. Prevent ambiguous completion. |
| **Invariants** | Keep existing report format, application isolation, independent review, native tests, plan coverage and deployment authority. Never evaluate shell text from a map. |
| **Boundary/API** | Accept a trusted map, explicit driver argv, checkout, seed, evidence path and AC tags. Reject incomplete maps before execution. |
| **Effects and failures** | Run only reviewed local drivers. Refuse evidence overwrite. Preserve failed evidence. Distinguish invalid input and failed checks by exit status. |
| **Tests and evidence** | Show that passing cases from two commits currently complete. Verify the corrected rule and a seeded mismatch in the actual CLI. |
| **Verification** | Run python .agents/run_tests.py and the CLI against Builder main. Inspect AC-1 through AC-5 evidence and remote readback. |

## Branch

Builder main at a607bb1.

## Assumptions

Check the local Python and Git versions and verify a clean committed candidate before replay. The operator reviews driver arguments and isolates state first.

## Expected Changes

Update shared routing, verification, recorder, skill metadata and review guidance. Add replay code, a Builder example and tests.

## Rollback or Recovery

Retain the failed scratch evidence. Use a new path to retry. Revert the scoped Builder commit through normal publication if needed. Run the suite and hub check before resuming.

## Risks

An unsafe driver can change data. Require the normal isolation checks and review map inputs like source. A seeded shuffle tests order sensitivity only. Use a domain model for stateful drivers and keep the shortest failing trace as a regression.

## Outcome

[Runtime evidence](../test-reports/2026-12-19-21-35-builder-replay-feature-checks-in-the-dev-loop.md) covers the committed CLI.

- AC-1 met. Both tracks apply the same prevention and counterexample review. Native tests exercise the actual map and the recorder correction.
- AC-2 met. The Builder map lists three actions. An invalid exit type stopped replay without creating evidence.
- AC-3 met. Seeds 42, 42 and 17 passed three cases each. A wrong output fragment failed one of three. The runner returned 1.
- AC-4 met. Unknown and mixed identities stayed in draft. The matching control completed. All bounded sequences passed.
- AC-5 met. All 208 tests and the hub check passed. Remote main at 056c0f5 contained the unchanged implementation from e47730a and report blob 1ca54e1c. No spoke or deployment changed.

## Project

builder

## Plan Format

task-contract-v3
