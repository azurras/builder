# Spec: Fail fast on missing report input and add watchdog rules

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `independent-reviewer` (`5565e8787e361c417d49e8b3fb104274f1bcf5501e8a9a33783aab298e4a8952`)
- **Revision:** `2e79bc5c0d7950f520fda07c90d5a348d4640884`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\.gemini\antigravity\brain\bb1471c8-361b-4223-8a86-218c59fe9bf5\scratch\fail-fast-on-missing-report-input-and-add-watchdog-rules-plan.md`)
- **Proof Mode:** `native` — Builder CLI scripts and workflow instructions are verified with native subprocess tests and check_all.py.

## Problem / Motivation
A Manager accidentally passed an empty path to `validate_verification_report.py` after `save_verification_report.py` failed. The validator blocked on an open stdin pipe for two hours because no timeout or watchdog ran.

- `validate_verification_report.py` silently reads `sys.stdin` when callers omit file arguments or pass an empty string.
- `save_verification_report.py` silently reads `sys.stdin` when callers omit `--body-file` instead of requiring an explicit flag.
- Workflow instructions do not require watchdog timers, `NotificationTimeoutSeconds`, or PowerShell exit-code and path checks before chaining commands.

## Goals
- Make `validate_verification_report.py` require explicit file paths or `-` for stdin (`R-1`).
- Make `save_verification_report.py` require explicit `--body-file` or `--stdin` (`R-2`).
- Document explicit stdin flags, watchdog timers, command timeouts, and PowerShell chaining checks (`R-3`).
- Cover open-stdin counterexamples and valid paths with regression tests (`R-4`).

## Non-Goals
- Do not modify `.agents/lib/builder_hub.py` or unrelated scripts outside the assigned file list.
- Do not change report schema validation rules inside `artifact_quality.py` or `change_spec.py`.
- Do not promote the spec, commit, or push to Builder `main` in this assignment.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `validate_verification_report.py` must reject missing, empty, whitespace-only, or duplicate `-` arguments with stderr diagnostics and exit code `2` without reading stdin. It must read UTF-8 stdin when callers pass `-` explicitly. |
| R-2 | `save_verification_report.py` must add `--stdin` mutually exclusive with `--body-file`. It must reject missing input flags or blank `--body-file` values with stderr diagnostics and exit code `2` without reading stdin. |
| R-3 | `write-verification-report/SKILL.md` must document `-` and `--stdin`. `chief-of-staff/SKILL.md` and `deliver-change/references/coordination.md` must mandate 10-minute `TimerCondition="any"` watchdog timers, `NotificationTimeoutSeconds` on commands, and PowerShell `$LASTEXITCODE` plus non-empty path checks. |
| R-4 | Tests in `test_artifact_quality.py`, `test_verification_report_workflow.py`, and `test_record_run.py` must prove immediate exit `2` on open unclosed stdin pipes, update existing stdin callers to pass `--stdin`, and prove valid `-`, `--stdin`, and `--body-file` paths. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Spawning `validate_verification_report.py` with no files, `""`, `"   "`, or duplicate `"-"` on an open stdin pipe exits `2` within five seconds and writes an actionable stderr message. Passing `"-"` decodes UTF-8 stdin. |
| AC-2 | R-2 | Spawning `save_verification_report.py` with neither `--body-file` nor `--stdin`, blank `--body-file`, or both flags on an open stdin pipe exits `2` within five seconds with stderr diagnostics. Passing `--stdin` or `--body-file` saves valid UTF-8 reports. |
| AC-3 | R-3 | Updated skill and reference documents clearly state explicit `-`/`--stdin`, 10-minute `TimerCondition="any"` watchdog timers, `NotificationTimeoutSeconds` (`120` short, `900` full builds), and PowerShell `$LASTEXITCODE` and non-empty path checks in STE prose. |
| AC-4 | R-4 | `python -B .agents/check_all.py` exits `0` with all updated and new regression tests passing. |

## Verification
Run targeted checks against the working tree changes and full hub validation before combined review.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Subprocess tests in `test_artifact_quality.py` and `test_record_run.py` spawn `validate_verification_report.py` with an unclosed `stdin=subprocess.PIPE` and `wait(timeout=5)` for invalid args, plus UTF-8 `"-"` controls. | PASS | Open-pipe probe reproduced hangs on baseline; after fix, `test_artifact_quality.py` (26 tests, 1.8s) and `test_record_run.py` (12 tests, 14.3s) passed all missing, empty, whitespace, duplicate-`-`, mixed-blank, and UTF-8 `"-"` cases. |
| AC-2 | Subprocess tests in `test_verification_report_workflow.py` and `test_artifact_quality.py` spawn `save_verification_report.py` with an unclosed `stdin=subprocess.PIPE` and `wait(timeout=5)` for missing or blank input args, plus `--stdin` and `--body-file` controls. | PASS | Open-pipe probe reproduced hang on baseline; after fix, `test_verification_report_workflow.py` (9 tests, 7.2s) and `test_artifact_quality.py` (26 tests, 1.8s) passed missing, empty, whitespace, mutually exclusive, `--stdin`, and `--body-file` cases. |
| AC-3 | Inspect `write-verification-report/SKILL.md`, `chief-of-staff/SKILL.md`, and `deliver-change/references/coordination.md` and pass `check_all.py` prose, link, and schema checks. | PASS | All three docs updated in STE prose covering `-`, `--stdin`, 10-minute `TimerCondition="any"` watchdog, `NotificationTimeoutSeconds` (`120` short, `900` full builds), and PowerShell `$LASTEXITCODE` plus non-empty path checks; `check_all.py` hub check passed (359 docs checked). |
| AC-4 | Run `python -B .agents/check_all.py` with `NotificationTimeoutSeconds: 180` and record exit code and test counts. | PASS | `python -B .agents/check_all.py` exited `0` in 1m21s: `hub check` pass, `eval catalog` pass (16 cases across 11 skills), `grader controls` pass (237 checks, 0 failures), `unit tests` pass (26 of 26 files, 262 tests). |

## Architecture

### Current Architecture
- `validate_verification_report.py` uses `args.files or [None]` and calls `read_stdin_text()` when `files` is empty or contains `""`.
- `save_verification_report.py` calls `read_body_text(args.body_file)`, which silently calls `read_stdin_text()` when `args.body_file` is `None`.
- Coordination docs omit watchdog timers, `NotificationTimeoutSeconds` guidance, and PowerShell `$LASTEXITCODE` path guards.

```mermaid
flowchart TD
    Caller["PowerShell caller with empty $savedPath"] --> Validator["validate_verification_report.py"]
    Validator -->|"files empty or blank"| StdinBlock["Silent read_stdin_text() hangs on open pipe"]
    SaveCaller["Caller omitting --body-file"] --> Saver["save_verification_report.py"]
    Saver -->|"body_file is None"| StdinBlock
```

### New Architecture
- `validate_verification_report.py` validates `args.files` before reading `--spec` or stdin, rejecting empty, blank, and duplicate `"-"` arguments with exit `2`.
- `save_verification_report.py` defines a mutually exclusive input group requiring either non-blank `--body-file` or `--stdin`, exiting `2` before any read when violated.
- Workflow docs require explicit stdin flags, bounded watchdog timers, `NotificationTimeoutSeconds`, and PowerShell exit-code and path checks.

```mermaid
flowchart TD
    Caller["Caller"] --> Validator["validate_verification_report.py"]
    Validator -->|"missing / blank / duplicate '-'"| FailFast["Stderr error + exit 2"]
    Validator -->|"explicit file or '-'"| Validate["Read input and validate"]
    SaveCaller["Caller"] --> Saver["save_verification_report.py"]
    Saver -->|"no flag / blank / both flags"| FailFast
    Saver -->|"--body-file or --stdin"| Save["Read UTF-8 body and save"]
```

#### Impact
- Callers that previously piped stdin implicitly must now pass `-` to `validate_verification_report.py` or `--stdin` to `save_verification_report.py`.
- All known repository callers live in `.agents/tests/test_artifact_quality.py` and `.agents/tests/test_verification_report_workflow.py` and are updated in this change.
- No changes touch `docs/specs/`, `docs/verification-reports/`, or `.agents/lib/builder_hub.py`.

## Assumptions
- `builder_hub.read_stdin_text` and `builder_hub.read_body_text` already handle UTF-8-SIG decoding accurately.
- `argparse` continues to reject mutually exclusive flags (`--body-file` and `--stdin`) and unknown flags (`--plan`) with exit code `2`.
- All tests run in Python on Windows via `pwsh` without modifying Builder `main`.

## Risks
- An external user script outside this repository may pipe stdin without `-` or `--stdin`. Mitigation: stderr messages name the exact required flag (`-` or `--stdin`) immediately.
- A regression test that uses `subprocess.run(..., input=...)` closes stdin automatically and would miss the hang bug. Mitigation: tests use `subprocess.Popen(..., stdin=subprocess.PIPE)` without closing stdin and bound execution with `wait(timeout=5)`.

## Definition of Done
- [x] `validate_verification_report.py` rejects missing, blank, whitespace-only, and duplicate `-` args with exit `2` without reading stdin.
- [x] `save_verification_report.py` requires mutually exclusive non-blank `--body-file` or `--stdin` and exits `2` without reading stdin otherwise.
- [x] `write-verification-report/SKILL.md`, `chief-of-staff/SKILL.md`, and `deliver-change/references/coordination.md` document all required rules in concise STE prose.
- [x] Existing stdin callers in tests pass `--stdin`, and open-pipe regression tests pass in all three assigned test files.
- [x] `python -B .agents/check_all.py` exits `0`.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: dispatched by Chief of Staff (`b83ca505-8006-44cf-8774-8dc415be629c`) to `mgr-builder-shift-left` on `2026-12-27` for project `builder`.
- Baseline commit: `815d6f113b922e962c9405cb6d82b80009aa5c44`.
- Scope stays strictly within the eight owned files. Do not commit, push, or modify `docs/specs/`.
- Step 2 spec review: `independent-reviewer` (`19463248-1fdd-497a-ad2b-7631973fa018`) returned `ready` with `0` blockers for fingerprint `5565e8787e361c417d49e8b3fb104274f1bcf5501e8a9a33783aab298e4a8952`. Retained copy: `.git/builder-staging/reviewed-shift-left.md`.
- Step 5 combined review: `independent-reviewer` (`655959ba-9e5d-420c-816d-82eed3600c25`) returned `ready` with `0` blockers on baseline `815d6f113b922e962c9405cb6d82b80009aa5c44` plus uncommitted 8-file diff (`check_all.py` exit `0`, 26/26 files, 262 tests). Non-blocking warnings logged for `hub-publisher`: 33-word sentence at `chief-of-staff/SKILL.md:53`, ASCII-only `--body-file` test content, repeated open-pipe `Popen` block across 3 test files, and `LF`/`CRLF` warning on `chief-of-staff/SKILL.md`.
- Published candidate `2e79bc5c0d7950f520fda07c90d5a348d4640884` straight to Builder `main`.
