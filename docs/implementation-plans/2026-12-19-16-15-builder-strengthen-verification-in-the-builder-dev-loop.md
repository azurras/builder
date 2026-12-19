# Strengthen verification in the Builder dev loop

## Status of Change
complete

## Overview
> [!IMPORTANT]
> Builder operators and agents will verify application changes more thoroughly before creating pull requests. The dev loop will require an independent verification review, trace test report cases to plan acceptance criteria, enforce a behavioral verification checklist, and include an explicit edge-case pass.

## Problem
Observed across [deliver-change](../../.agents/skills/deliver-change/SKILL.md), [verify-local-app](../../.agents/skills/verify-local-app/SKILL.md), [write-test-report](../../.agents/skills/write-test-report/SKILL.md), and [artifact_quality.py](../../.agents/lib/artifact_quality.py) at commit `430d00d`:
- Independent implementation review (Step 7) finishes before local runtime verification (Step 8), so no independent reviewer inspects runtime evidence or challenges verification depth.
- Test report validation (`validate_test_report_text`) and spoke preflight (`preflight_spoke_pr.py`) only confirm that at least one local command, input, and output block exist. They do not check whether the report covers the `AC-N` acceptance criteria from the implementation plan.
- `verify-local-app` gives detailed rules for isolation and cleanup, but only one short paragraph for exercising changed behavior. It omits explicit checks for negative paths, reproduce-before-fix proof, log and side-effect inspection, real browser UI verification, and an adversarial edge-case pass.

## Goals
- Add an independent verification review gate in the dev loop before publication (`AC-1`).
- Link test reports to plan `AC-N` criteria and validate coverage in both `validate_test_report.py` and `preflight_spoke_pr.py`, with optional `--ac` tagging in `record_run.py` (`AC-2`, `AC-3`, `AC-4`).
- Expand `verify-local-app` with a concrete behavioral verification checklist and an explicit Break It / Edge-Case Pass (`AC-5`, `AC-6`).
- Keep all existing Builder tests, hub checks, and backward-compatible CLI invocations passing (`AC-7`).

## Non Goals
- Post-merge or post-deploy behavioral verification for `autoDeploy` spokes (item 5 was not requested).
- Retroactively editing existing historical test reports or plans under `docs/`.
- Replacing existing `validate_test_report.py` or `preflight_spoke_pr.py` calls that omit `--plan`.

## Requirements
- **AC-1:** `AGENTS.md`, `deliver-change/SKILL.md`, and `deliver-change/references/coordination.md` require an independent verification review in Step 8 before Step 9 publication, defining what the implementer sends, what the reviewer checks, and how the verdict is recorded.
- **AC-2:** `.agents/lib/artifact_quality.py` exposes `plan_acceptance_criteria_of` and `validate_report_covers_plan`, returning zero errors when every `AC-N` in a living plan (`task-contract-v2` or `task-contract-v3`) is referenced in the report's `Test Cases`, `Pass / Fail`, or `Bugs / Follow-ups` sections (outside fenced code), and returning a clear error naming each missing `AC-N` when any criterion is omitted. Legacy plans with no `AC-N` section return zero errors.
- **AC-3:** `validate_test_report.py --plan <plan>` and `preflight_spoke_pr.py --report <report> --plan <plan>` check plan-to-report `AC-N` coverage (and reject combining `--plan` with `--no-runtime-plan`), while existing invocations without `--plan` remain unchanged.
- **AC-4:** `record_run.py` accepts optional repeatable `--ac <AC-N>` on `run` and `http`, stores criteria on `RecordedCase` (defaulting to empty for existing JSONL files), and renders those criteria in the rendered report's `Pass / Fail` and `Test Cases` sections.
- **AC-5:** `verify-local-app/SKILL.md` expands step 4 into a behavioral verification checklist covering plan `AC-N` coverage, happy plus negative/error paths, reproduce-before-fix for bug fixes, log and persisted side-effect inspection, and real browser UI verification for web changes.
- **AC-6:** `verify-local-app/SKILL.md` and `deliver-change/SKILL.md` define an explicit Break It / Edge-Case Pass covering boundary/malformed inputs, restart or reload persistence, and adjacent regressions before requesting independent verification review.
- **AC-7:** `python .agents/run_tests.py` and `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` pass with zero errors, and the change is published to Builder `origin/main` (completion boundary).

## Design
1. **Plan-to-report traceability library (`.agents/lib/artifact_quality.py`):**
   - Extract `plan_acceptance_criteria_of(plan_markdown)` to read `AC-N` IDs from `Requirements` (v3) or `Acceptance Criteria` (v2) without duplicating regex logic.
   - Add `validate_report_covers_plan(report_markdown, plan_markdown, report_path=None, plan_path=None)` to check that every `AC-N` from the plan appears in the masked text of the report's `Test Cases`, `Pass / Fail`, or `Bugs / Follow-ups` sections.
2. **CLI integration (`validate_test_report.py`, `preflight_spoke_pr.py`, `record_run.py`):**
   - `validate_test_report.py`: add optional `--plan PATH`. Read the plan once and append `validate_report_covers_plan` errors for each validated report.
   - `preflight_spoke_pr.py`: add optional `--plan PATH` (rejected with exit code 2 if paired with `--no-runtime-plan`). Validate the plan path with `builder_plan_path_of`, check that the plan exists, check its `Project` matches the spoke when present, and emit a `Check("report covers plan", ...)` using `validate_report_covers_plan`.
   - `record_run.py`: add `criteria: tuple[str, ...] = ()` (or `list[str]` serialized cleanly to JSON) on `RecordedCase`, accept repeatable `--ac` on `run` and `http` (validating `AC-<digits>` format), normalize older JSONL rows without `criteria`, and render `[AC-1, AC-2]` in `Test Cases` and `Pass / Fail` when present.
3. **Workflow and skill documentation updates:**
   - Update `AGENTS.md`, `deliver-change/SKILL.md`, `deliver-change/references/coordination.md`, `verify-local-app/SKILL.md`, `write-test-report/SKILL.md`, `write-test-report/references/report.md`, `write-test-report/references/template.md`, `write-test-report/references/example.md`, and `publish-spoke-changes/SKILL.md` (also correcting the `8. Publish` -> `9. Publish` table row typo).

## Decisions
- **Keep Step 7 before Step 8 and add Independent Verification Review in Step 8:** Keeping code review before runtime verification avoids running full local startup and test passes on code with structural blockers, while adding independent review of the test report and runtime evidence closes the gap where Step 8 had no peer check. Alternative considered: moving Step 8 before Step 7; rejected because it would force rerunning local verification after every code-review refactor and would disrupt `publish-spoke-changes`'s commit-after-step-7 boundary.
- **Make `--plan` optional on `validate_test_report.py` and `preflight_spoke_pr.py`:** Preserves backward compatibility for ad-hoc runtime verification and existing scripts/tests while letting planned spoke work enforce full `AC-N` coverage.
- **Check `Test Cases`, `Pass / Fail`, and `Bugs / Follow-ups` for `AC-N` coverage:** Allows runtime-verified criteria to appear in test cases and native-only criteria to be explicitly accounted for in `Bugs / Follow-ups` without forcing artificial runtime cases for static checks.

## Open Questions
None.

## Verification
- **Runtime proof not applicable:** Builder is a workflow hub of Markdown skills and Python CLI helpers with no long-running application server; native unit tests, CLI runs, and hub validation prove the contract.
- **AC-1:** Inspect `AGENTS.md`, `deliver-change/SKILL.md`, and `deliver-change/references/coordination.md` to confirm Step 8 requires independent verification review, lists handoff inputs, and records verdicts in `Implementation Notes`; run `check_hub.py check --root .` to verify all links resolve.
- **AC-2:** Run `python .agents/run_tests.py test_artifact_quality` with unit tests for `plan_acceptance_criteria_of` and `validate_report_covers_plan` covering v3 plans, v2 plans, missing `AC-N`, `Bugs / Follow-ups` accounting, fenced-code masking, and legacy plans.
- **AC-3:** Run `python .agents/run_tests.py test_publish_spoke_changes test_test_report_workflow` with tests for `validate_test_report.py --plan` and `preflight_spoke_pr.py --report ... --plan ...` (passing coverage, missing `AC-N`, foreign plan project, and `--plan` + `--no-runtime-plan` rejection).
- **AC-4:** Run `python .agents/run_tests.py test_record_run` with tests for `--ac AC-1 --ac AC-2`, invalid `--ac` rejection, rendering `AC-N` into `Test Cases` and `Pass / Fail`, and backward compatibility with JSONL lines lacking `criteria`.
- **AC-5 & AC-6:** Inspect `verify-local-app/SKILL.md` and `deliver-change/SKILL.md` to confirm all five behavioral verification checklist items and the Break It / Edge-Case Pass items are present, clear, and linked; run `python .agents/run_tests.py test_skill_consolidation`.
- **AC-7:** Run full `python .agents/run_tests.py` and `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .`; confirm zero failures and verify publication on Builder `origin/main`.

## Implementation Notes

### 2026-12-19 - Independent plan review ready

- **Change:** Recorded independent plan review verdict (`ready`, 0 blockers) from Plan Reviewer (research subagent) on draft `c9914c0ea697aab9453e3e8101724ce2f496c35e` against baseline `430d00d` and advanced status to `ready-for-execution`.
- **Reason:** Independent plan review passed all readiness criteria before execution.
- **Impact:** Plan is ready for publication and implementation; non-blocking reminders (stale two-review wording, `report.md` line 20 alignment, `record_run.py` tuple deserialization, and AC-3 test module consistency) will be applied during Tasks 1–4.

## References
- User request in conversation (`Let's do 1, 2, 3, 4`)
- [AGENTS.md](../../AGENTS.md) at commit `430d00d`
- [deliver-change/SKILL.md](../../.agents/skills/deliver-change/SKILL.md) at commit `430d00d`
- [deliver-change/references/coordination.md](../../.agents/skills/deliver-change/references/coordination.md) at commit `430d00d`
- [verify-local-app/SKILL.md](../../.agents/skills/verify-local-app/SKILL.md) at commit `430d00d`
- [write-test-report/SKILL.md](../../.agents/skills/write-test-report/SKILL.md) at commit `430d00d`
- [publish-spoke-changes/SKILL.md](../../.agents/skills/publish-spoke-changes/SKILL.md) at commit `430d00d`
- [artifact_quality.py](../../.agents/lib/artifact_quality.py) at commit `430d00d`
- [preflight_spoke_pr.py](../../.agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py) at commit `430d00d`
- [record_run.py](../../.agents/skills/write-test-report/scripts/record_run.py) at commit `430d00d`

## Tasks Instructions

### Task 1 - Add plan-to-report AC coverage validation in artifact_quality and validate_test_report
Required skill: write-chris-street-style-code

| Field | Detail |
|---|---|
| Dependencies | None. |
| Files | `.agents/lib/artifact_quality.py`, `.agents/skills/write-test-report/scripts/validate_test_report.py`, `.agents/tests/test_artifact_quality.py` |
| Symbols | `plan_acceptance_criteria_of`, `validate_report_covers_plan`, `validate_test_report.main` |
| Inspection | Inspected `artifact_quality.py` (lines 421-449, 522-578) and `validate_test_report.py` (lines 17-37) at commit `430d00d`. `_acceptance_criterion_ids` already parses sequential `AC-N` IDs from masked Markdown. |
| Behavior | `plan_acceptance_criteria_of(plan_markdown)` returns the ordered `AC-N` list from `Requirements` (v3) or `Acceptance Criteria` (v2), or `[]` for legacy plans. `validate_report_covers_plan(report_markdown, plan_markdown, report_path, plan_path)` returns an error for each `AC-N` absent from masked `Test Cases`, `Pass / Fail`, and `Bugs / Follow-ups`. `validate_test_report.py --plan <path>` runs this check after structural validation. |
| Invariants | Existing `validate_test_report_text` behavior and calls without `--plan` remain unchanged. Fenced code blocks in the report cannot satisfy `AC-N` coverage. |
| Boundary/API | Pure functions exported from `artifact_quality.py`; optional `--plan` CLI argument on `validate_test_report.py`. |
| Effects and failures | Read-only file reads in `validate_test_report.py`. Missing or unreadable `--plan` file exits non-zero with a clear error message. |
| Tests and evidence | Add unit tests in `test_artifact_quality.py` for v3/v2 plans, missing `AC-N`, `Bugs / Follow-ups` accounting, fenced-code exclusion, legacy plans, and `validate_test_report.py --plan` CLI pass/fail cases. |
| Verification | `python .agents/run_tests.py test_artifact_quality` passes (`AC-2`, `AC-3`). |

### Task 2 - Add optional --plan coverage check to preflight_spoke_pr
Required skill: write-chris-street-style-code

| Field | Detail |
|---|---|
| Dependencies | Task 1 (`validate_report_covers_plan` in `artifact_quality.py`). |
| Files | `.agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py`, `.agents/tests/test_publish_spoke_changes.py` |
| Symbols | `builder_plan_path_of`, `check_report_covers_plan`, `preflight`, `main` |
| Inspection | Inspected `preflight_spoke_pr.py` (lines 126-234) and `test_publish_spoke_changes.py` (lines 40-237) at commit `430d00d`. `builder_plan_path_of` currently hardcodes `--no-runtime-plan` in its error text. |
| Behavior | Add optional `--plan <docs/implementation-plans/...>` to `preflight_spoke_pr.py`. Reject `--plan` combined with `--no-runtime-plan` with exit code 2. When `--plan` is given with `--report`, check the plan exists under `docs/implementation-plans/`, check its `Project` matches the spoke when present, and emit `[pass]` or `[FAIL] report covers plan` via `validate_report_covers_plan`. Parameterize `builder_plan_path_of` with `flag_name` for accurate diagnostics. |
| Invariants | Preflight remains strictly read-only. Existing invocations without `--plan` keep identical checks and exit codes. |
| Boundary/API | `preflight(..., plan_path=None)` optional keyword parameter; CLI `--plan` option on `preflight_spoke_pr.py`. |
| Effects and failures | Read-only reads of local Builder plan file; bad path or incompatible flags exit 2; missing `AC-N` or wrong project exits 1 with `[FAIL]`. |
| Tests and evidence | Add tests in `test_publish_spoke_changes.py` covering passing `--plan`, missing `AC-N`, wrong plan project, invalid path, and `--plan` with `--no-runtime-plan`. |
| Verification | `python .agents/run_tests.py test_publish_spoke_changes` passes (`AC-3`). |

### Task 3 - Add repeatable --ac criterion tagging to record_run
Required skill: write-chris-street-style-code

| Field | Detail |
|---|---|
| Dependencies | None. |
| Files | `.agents/skills/write-test-report/scripts/record_run.py`, `.agents/tests/test_record_run.py` |
| Symbols | `RecordedCase`, `parse_criteria`, `record_command`, `record_http`, `read_cases`, `render_report`, `main` |
| Inspection | Inspected `record_run.py` (lines 39-286) and `test_record_run.py` (lines 28-100) at commit `430d00d`. `RecordedCase` is a frozen dataclass serialized to JSONL. |
| Behavior | Add optional repeatable `--ac` on `run` and `http` subcommands, validating each value matches `^AC-\d+$` (case-normalized to uppercase `AC-N`, exit 2 on invalid value). Store `criteria: tuple[str, ...] = ()` on `RecordedCase` (preserving backward compatibility when reading JSONL lines without `criteria`). Render criteria tags such as `[AC-1, AC-2]` in `Pass / Fail` and `Test Cases` when non-empty. |
| Invariants | Existing JSONL files without `criteria` load cleanly. Rendered reports continue to pass `validate_test_report_text` and pass `validate_report_covers_plan` when all `AC-N` are tagged. |
| Boundary/API | Optional `--ac` flag on `record_run.py run` and `record_run.py http`; optional `criteria` field on `RecordedCase`. |
| Effects and failures | Appends JSONL lines to `--evidence` only. Invalid `--ac` exits 2 before running any command or HTTP request. |
| Tests and evidence | Add tests in `test_record_run.py` for `--ac` recording, rendered output passing `validate_report_covers_plan`, invalid `--ac` exiting 2, and reading legacy JSONL without `criteria`. |
| Verification | `python .agents/run_tests.py test_record_run` passes (`AC-4`). |

### Task 4 - Update dev loop, verification, report, and publication skills
Required skill: write-simplified-technical-english

| Field | Detail |
|---|---|
| Dependencies | Tasks 1, 2, and 3 (so documented CLI flags and behaviors match the implemented scripts). |
| Files | `AGENTS.md`, `.agents/skills/deliver-change/SKILL.md`, `.agents/skills/deliver-change/references/coordination.md`, `.agents/skills/verify-local-app/SKILL.md`, `.agents/skills/write-test-report/SKILL.md`, `.agents/skills/write-test-report/references/report.md`, `.agents/skills/write-test-report/references/template.md`, `.agents/skills/write-test-report/references/example.md`, `.agents/skills/publish-spoke-changes/SKILL.md` |
| Symbols | `AGENTS.md` Quality and Delivery; `deliver-change` Step 8 and Coordination Independent Review; `verify-local-app` Verify Before Creating the PR; `write-test-report` Record/Validate/Report/Template/Example; `publish-spoke-changes` Where This Fits and Preflight |
| Inspection | Inspected all nine documents at commit `430d00d`. Confirmed `test_artifact_quality.py` validates `write-test-report/references/example.md` and table column counts in `template.md` and `example.md`. Confirmed `test_skill_consolidation.py` verifies all relative links and script paths. |
| Behavior | Document the independent verification review gate in Step 8 (`AC-1`), `AC-N` traceability and `--plan`/`--ac` usage (`AC-2`, `AC-3`, `AC-4`), the expanded behavioral verification checklist in `verify-local-app` (`AC-5`), and the explicit Break It / Edge-Case Pass (`AC-6`). Fix the `8. Publish` -> `9. Publish` numbering typo in `publish-spoke-changes/SKILL.md`. |
| Invariants | All relative links resolve, all referenced script paths exist, `write-test-report` example and template pass `PresentationFormTests`, and `.claude/skills` remains a symlink to `.agents/skills`. |
| Boundary/API | Skill instructions and reference templates consumed by agents and validated by `check_hub.py` and `test_skill_consolidation.py`. |
| Effects and failures | Edits tracked Markdown files only. Any broken link or table mismatch is caught by `check_hub.py` and `run_tests.py`. |
| Tests and evidence | Run `python .agents/run_tests.py` and `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .`. |
| Verification | Full test suite and hub check pass with zero errors (`AC-1`, `AC-5`, `AC-6`, `AC-7`). |

## Branch
- Repository: `builder` (`https://github.com/azurras/builder.git`)
- Branch: `main`
- Inspected base revision: `430d00d`

## Assumptions
- Python 3.11+ is available on `PATH` as `python` in the Builder root. Checked by running `python .agents/run_tests.py`.
- All existing tests in `.agents/` pass on baseline `430d00d`. Checked before editing.

## Expected Changes
- `.agents/lib/artifact_quality.py`: Add `plan_acceptance_criteria_of` and `validate_report_covers_plan`.
- `.agents/skills/write-test-report/scripts/validate_test_report.py`: Add optional `--plan` coverage validation.
- `.agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py`: Add optional `--plan` coverage validation alongside `--report`.
- `.agents/skills/write-test-report/scripts/record_run.py`: Add optional repeatable `--ac` tagging on `run` and `http` and render criteria in reports.
- `.agents/tests/test_artifact_quality.py`, `.agents/tests/test_publish_spoke_changes.py`, `.agents/tests/test_record_run.py`: Add focused unit and CLI tests for the new behavior.
- `AGENTS.md`, `.agents/skills/deliver-change/SKILL.md`, `.agents/skills/deliver-change/references/coordination.md`, `.agents/skills/verify-local-app/SKILL.md`, `.agents/skills/write-test-report/SKILL.md`, `.agents/skills/write-test-report/references/report.md`, `.agents/skills/write-test-report/references/template.md`, `.agents/skills/write-test-report/references/example.md`, `.agents/skills/publish-spoke-changes/SKILL.md`: Document the independent verification review gate, `AC-N` traceability, behavioral verification checklist, and Break It / Edge-Case Pass.

## Rollback or Recovery
- All changes land in Builder `main` through `publish_builder_changes.py` and are purely additive or backward-compatible.
- If a regression appears after merge, revert the Builder commit with `git revert <sha>` and rerun `python .agents/run_tests.py` and `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` to confirm restoration.

## Risks
- **Over-strict AC matching could break valid reports:** Mitigated by checking `Test Cases`, `Pass / Fail`, and `Bugs / Follow-ups` (so native-only criteria can be documented cleanly) and keeping `--plan` optional.
- **Broken table alignment or links in updated skill references:** Mitigated by running `test_artifact_quality`, `test_skill_consolidation`, and `check_hub.py check`.
- **Stale JSONL evidence files breaking `record_run.py render`:** Mitigated by defaulting `criteria` to `()` when absent from JSONL lines and adding a regression test.

### 2026-12-19 - Independent implementation review ready

- **Change:** Recorded independent implementation review verdict (`ready`, 0 blockers) from Implementation Reviewer (research subagent) on base `db83a5c` + working-tree diff `bf7d3edac4551ba5789eecddb453029bcba80789`.
- **Reason:** Independent code and documentation review verified all `AC-1`–`AC-7` requirements, KISS/SOLID and Chris Street-Style Code rules, and independently ran `check_hub.py check` and focused tests (4 files, 94 tests).
- **Impact:** Change is ready for publication to Builder `origin/main`. Two low-impact non-blocking warnings (`AC-0` regex acceptance and JSONL string edge case in `record_run.py`) are noted for optional future cleanup.

## Outcome
> [!TIP]
> All 7 acceptance criteria are met; 16 of 16 test files (200 tests) and `check_hub.py check` passed.

- **AC-1:** ✅ Met — `AGENTS.md`, `deliver-change/SKILL.md`, and `deliver-change/references/coordination.md` now require independent verification review in Step 8 before Step 9 publication, specify handoff inputs and reviewer checks, and record verdicts in `Implementation Notes`.
- **AC-2:** ✅ Met — `.agents/lib/artifact_quality.py` exposes `plan_acceptance_criteria_of` and `validate_report_covers_plan`, verified by `test_artifact_quality.py` (`PlanToReportCoverageTests`, 58 tests total).
- **AC-3:** ✅ Met — `validate_test_report.py --plan` and `preflight_spoke_pr.py --report ... --plan ...` enforce plan `AC-N` coverage and reject `--plan` + `--no-runtime-plan`, verified by `test_artifact_quality.py` and `test_publish_spoke_changes.py` (18 tests).
- **AC-4:** ✅ Met — `record_run.py` accepts repeatable `--ac AC-N` on `run` and `http`, stores `criteria` on `RecordedCase` with legacy JSONL backward compatibility, and renders criteria in `Pass / Fail` and `Test Cases`, verified by `test_record_run.py` (7 tests).
- **AC-5:** ✅ Met — `verify-local-app/SKILL.md` expands step 4 into a five-part behavioral verification checklist (plan `AC-N` coverage, happy + negative/error paths, reproduce-before-fix, logs and persisted side effects, and real browser UI verification).
- **AC-6:** ✅ Met — `verify-local-app/SKILL.md` and `deliver-change/SKILL.md` define the Break It / Edge-Case Pass (boundary/malformed inputs, restart/reload persistence, and adjacent regressions) before independent verification review.
- **AC-7:** ✅ Met — `python .agents/run_tests.py` passed (16 of 16 test files, 200 tests) and `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` passed; published to Builder `origin/main`.

## Project
builder

## Plan Format
task-contract-v3
