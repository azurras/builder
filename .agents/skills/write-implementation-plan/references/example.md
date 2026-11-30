# Preserve Unicode when preflight compares published reports

## Status of Change

complete

## Overview

> [!IMPORTANT]
> A developer on Windows can use the normal spoke preflight command to check a published report that contains Unicode.

## Problem

Preflight compared the local UTF-8 report with text from `git show`. On Windows, the shared Git helper used the system encoding to decode that text. A report containing `✅ PASS` appeared different from its published copy. The same command passed in Python UTF-8 mode.

## Goals

- Let the developer compare Unicode reports without a special Python option (AC-1, AC-2).
- Publish the corrected helper and its regression test to Builder (AC-3).

## Non Goals

| Excluded work | Reason |
|---|---|
| Change the published report or its result markers | The report already contains the intended text. |
| Change every subprocess in Builder | The affected comparison uses the shared Git helper. |

## Requirements

| ID | Done when |
|---|---|
| AC-1 | The shared helper returns the exact text `✅ PASS` from a committed UTF-8 report in a temporary Git repository. |
| AC-2 | The normal Windows preflight command accepts the published Unicode report with Python's default settings. |
| AC-3 | Builder `origin/main` contains the corrected helper and its regression test. |

## Design

Set `encoding="utf-8"` when the shared helper opens the Git subprocess in text mode. The preflight comparison then receives the same characters from Git and the local report. Retain the existing return value and Git error handling.

## Decisions

| Choice | Reason |
|---|---|
| Set the encoding in `spoke_state.git`. | Preflight and the other text callers share this decoding boundary. |
| Keep the normal Python invocation. | Requiring `-X utf8` on each invocation leaves the default command vulnerable to the same false comparison. |

## Open Questions

None.

## Verification

**Runtime proof not applicable:** This Builder change affects a Git helper. The test and the preflight CLI exercise its interfaces directly.

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Run the native regression test with one committed UTF-8 report. | Reading the blob through the helper returns `✅ PASS`. |
| AC-2 | Run normal preflight on Windows against the published spoke report listed in References. | The command exits 0 and reports that the local report matches Builder `origin/main`. |
| AC-3 | Run the hub check. After publication, read the helper and the test from `origin/main`. | The hub check passes. The published commit contains both files. |

## Implementation Notes

### 2026-10-05 - Check the normal Python invocation

- **Change:** Ran the candidate preflight with Python's default settings on Windows.
- **Reason:** The earlier run with `-X utf8` hid the decoding error.
- **Impact:** The default invocation confirmed the published report matched, which supplied the evidence for AC-2.

## References

This example uses the results of a completed Builder change.

- The [original plan](../../../../docs/implementation-plans/2026-10-05-08-21-builder-decode-git-output-as-utf-8-for-spoke-preflight.md) records the request and the inspection at `4f6c75d`.
- The [Builder test report](../../../../docs/test-reports/2026-10-05-08-25-builder-decode-git-output-as-utf-8-for-spoke-preflight.md) identifies the input report and records the commands, candidate and output.

## Tasks Instructions

### Task 1 - Decode Git text as UTF-8

Required skill: write-chris-street-style-code

1. Create a temporary Git repository in the test. Commit a UTF-8 report with the text `✅ PASS`.
2. Read the committed blob with `spoke_state.git`. Assert that the returned text equals the marker.
3. Set the text encoding on the shared subprocess call. Run the regression test.
4. Run preflight on Windows with the published input report and the candidate checkout from References. Use the normal Python invocation.
5. Check the hub. Publish the verified change. Compare the published helper and test with the verified commit.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Edit `.agents/lib/spoke_state.py`. Add `.agents/skills/publish-spoke-changes/tests/test_spoke_state.py` in the spoke publication skill's tests. |
| **Symbols** | Change `spoke_state.git`. Add `GitOutputEncodingTest.test_git_preserves_unicode_in_a_committed_report`. |
| **Inspection** | At `4f6c75d`, preflight used the shared Git helper to read the published report. The helper omitted the text encoding. |
| **Behavior** | A committed report preserves its Unicode characters when the helper reads it. |
| **Invariants** | Keep whitespace trimming and the error for a nonzero Git exit code. Preserve the report bytes. |
| **Boundary/API** | Keep the signature `git(repo, *args) -> str`. Existing text callers use the same arguments. |
| **Effects and failures** | The comparison reads the published report. The test owns its temporary repository and removes it after the check. Strict decoding rejects invalid UTF-8. |
| **Tests and evidence** | The initial default-mode comparison reported a false difference. Save the regression result and the default-mode preflight output for the candidate. |
| **Verification** | Run `python -m unittest discover -s .agents/skills/publish-spoke-changes/tests -v`. Check the exact text for AC-1 and the preflight output for AC-2. |

## Branch

Builder `main`, based on `origin/main` at `4f6c75d`.

## Assumptions

Git emits the committed report as UTF-8. The temporary-repository check exercises that assumption with the same Git command that preflight uses.

## Expected Changes

| File | Change |
|---|---|
| `.agents/lib/spoke_state.py` | Set the encoding on the existing subprocess call. |
| `.agents/skills/publish-spoke-changes/tests/test_spoke_state.py` | Add the regression test for a committed Unicode marker. |

## Rollback or Recovery

If the change breaks another Git caller, revert the helper change and its regression test together. Run the affected caller and the hub check. A rollback restores the earlier Windows limitation. The original report needs no repair.

## Risks

| Risk | Mitigation |
|---|---|
| A Git diagnostic uses a different encoding. Strict decoding could fail before the helper returns the Git error. | Check the existing Git consumers and preserve the error path. If a caller fails, capture its input and use the recovery procedure. |

## Outcome

> [!TIP]
> Windows preflight accepted the published report under Python's default settings. Builder published the correction in `8d7e2b5`.

| ID | Result | Evidence |
|---|---|---|
| AC-1 | ✅ Met. The helper returned the committed Unicode marker. | Case 1 in the [test report](../../../../docs/test-reports/2026-10-05-08-25-builder-decode-git-output-as-utf-8-for-spoke-preflight.md#response-received). |
| AC-2 | ✅ Met. Preflight exited 0 and reported the published report as identical. | Case 2 in the [test report](../../../../docs/test-reports/2026-10-05-08-25-builder-decode-git-output-as-utf-8-for-spoke-preflight.md#response-received). |
| AC-3 | ✅ Met. Builder read back the helper and the test from `origin/main`. | The [original outcome](../../../../docs/implementation-plans/2026-10-05-08-21-builder-decode-git-output-as-utf-8-for-spoke-preflight.md#outcome) records the published commit. |

## Project

builder

## Plan Format

task-contract-v3
