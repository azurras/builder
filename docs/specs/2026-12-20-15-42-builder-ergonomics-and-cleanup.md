# Spec: Add Spec v2 scaffolding, one-command check runner, and Builder hygiene fixes

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-ergonomics` (`c56e84729746c6e96358af65fcd4544a33286ea19979b7152ec69359e19554f8`)
- **Revision:** `0386b9fcbcf98aaa716b8c6c3fc85bae7a0b7226`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/ergonomics-plan.md`)
- **Proof Mode:** `native` — Builder scaffolding CLI, check wrapper, hub hygiene fixes, and docs have no standalone runtime server.

## Problem / Motivation
Starting a new Spec v2 requires manual boilerplate, and validating Builder locally requires three separate commands. Minor doc and code rough edges also remain across Builder.

- Authors hand-write Spec v2 headers, tables, and Mermaid blocks when creating a new spec.
- Local validation requires invoking `check_hub.py`, `run_evals.py validate`, and `run_tests.py` separately.
- `README.md` omits `docs/specs`, `x-spam-sieve`, `chief-of-staff`, and new day-to-day commands.
- Minor rough edges remain from prior reviews (`.scratch` cleanup on prune, `REVERT_SUBJECT_RE`, `URL_RE`, `first_link_line`, unused imports, v1 section names, and verbose `AGENTS.md` prose).

## Goals
- Add `.agents/skills/write-implementation-plan/scripts/new_spec.py` to generate valid Spec v2 drafts (`R-1`).
- Add `.agents/check_all.py` to run hub validation, eval catalog validation, and unit tests in one command (`R-2`).
- Refresh `README.md`, trim redundant prose in `AGENTS.md`, and update v1 section names in `ste-rules.md` and `write-test-report/SKILL.md` (`R-3`).
- Fix reviewer rough edges in `spoke_worktrees.py`, `delivery_telemetry.py`, `validate_hub_state.py`, and three script imports, plus remove local untracked `.codex/` and `.superpowers/` folders (`R-4`).

## Non-Goals
- Adding GitHub Actions CI workflows (excluded by user selection).
- Changing spoke repositories or rewriting historical completed specs.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `.agents/skills/write-implementation-plan/scripts/new_spec.py` generating a `check_spec.py`-valid Spec v2 draft with automatic `Source Repo` lookup from `spokes.json`. |
| R-2 | Add `.agents/check_all.py` executing `check_hub.py`, `run_evals.py validate`, and `run_tests.py` with a pass/fail summary and combined exit code. |
| R-3 | Update `README.md` (spokes, docs, skills, commands), `write-implementation-plan/SKILL.md`, `ste-rules.md`, `write-test-report/SKILL.md`, and trim redundant prose in `AGENTS.md` without weakening any gate. |
| R-4 | Clean `.scratch/<worker>` in `remove_worktree`, tighten `REVERT_SUBJECT_RE` and `URL_RE`/`first_link_line`, remove unused `markdown_sections` imports, remove untracked `.codex/` and `.superpowers/`, add tests, and publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `new_spec.py` generates a valid Spec v2 draft passing `check_spec.py`, looks up spoke `Source Repo` from `spokes.json`, and rejects unknown projects or missing native reasons. |
| AC-2 | R-2 | `python .agents/check_all.py` runs hub check, eval validation, and the unit test suite, printing per-step results and exiting 0 only when all steps pass. |
| AC-3 | R-3 | `README.md`, `AGENTS.md`, `write-implementation-plan/SKILL.md`, `ste-rules.md`, and `write-test-report/SKILL.md` are current and pass `check_hub.py` and `test_skill_consolidation.py`. |
| AC-4 | R-4 | `remove_worktree` removes `.scratch/<worker>`, `REVERT_SUBJECT_RE` ignores non-revert titles, `URL_RE` and `first_link_line` pass tightened tests, untracked `.codex/` and `.superpowers/` are absent, and `check_all.py` exits 0. |

## Verification
Run new tests in `test_new_spec_and_check_all.py`, updated tests in `test_spoke_worktree_prune.py`, `test_delivery_telemetry.py`, and `test_hub_guardrails.py`, and execute `python .agents/check_all.py --seed 42`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test `new_spec.py` for `builder` and spoke projects, `validate_spec` pass on generated draft, unknown project rejection, and missing `--reason` rejection in `test_new_spec_and_check_all.py`. | PASS | `test_new_spec_scaffolds_valid_builder_and_spoke_drafts` verified valid Spec v2 drafts, `spokes.json` repo lookup, and exit-2 rejection of bad projects or missing `--reason`. |
| AC-2 | Run `python .agents/check_all.py --seed 42` on Builder and test non-zero exit on a failing step in `test_new_spec_and_check_all.py`. | PASS | `test_check_all_reports_pass_and_failure_without_recursion` verified exit 1 on failure and per-step summaries; `check_all.py --seed 42` passed eval catalog and 26 of 26 test files (261 tests). |
| AC-3 | Inspect updated docs and run `check_hub.py check --root . --seed 42` plus `test_skill_consolidation.py`. | PASS | `README.md`, `AGENTS.md`, `write-implementation-plan/SKILL.md`, `ste-rules.md`, and `write-test-report/SKILL.md` updated; `check_hub.py` (561 schemas) and `test_skill_consolidation.py` (14 tests) passed. |
| AC-4 | Verify `.scratch/<worker>` deletion in `test_spoke_worktree_prune.py`, non-revert subject in `test_delivery_telemetry.py`, tightened `URL_RE`/`first_link_line` in `test_hub_guardrails.py`, absence of `.codex`/`.superpowers`, and `check_all.py` exit 0. | PASS | `.scratch/<worker>` cleanup, tightened `REVERT_SUBJECT_RE`, `URL_RE`/`first_link_line`, unused import removal, and `.codex`/`.superpowers` deletion verified across 26 of 26 test files (261 tests). |

## Architecture

### Current Architecture
- Authors write Spec v2 files manually without a generator script.
- Local verification requires running `check_hub.py`, `run_evals.py validate`, and `run_tests.py` separately.
- `remove_worktree` leaves `.scratch/<worker>` behind, and minor regex/import rough edges remain across four scripts.

```mermaid
flowchart TD
    Author["Author / Agent"] --> ManualSpec["Manual Spec v2 editing"]
    Author --> Hub["check_hub.py"]
    Author --> Evals["run_evals.py validate"]
    Author --> Tests["run_tests.py"]
```

### New Architecture
- `new_spec.py` scaffolds valid Spec v2 drafts directly from `spokes.json` metadata.
- `check_all.py` orchestrates `check_hub.py`, `run_evals.py validate`, and `run_tests.py` in one pass/fail command.
- `spoke_worktrees.py`, `delivery_telemetry.py`, `validate_hub_state.py`, and docs are tightened and aligned with Spec v2.

```mermaid
flowchart TD
    Author["Author / Agent"] --> NewSpec["new_spec.py -> valid Spec v2 draft"]
    Author --> CheckAll[".agents/check_all.py"]
    CheckAll --> Hub["check_hub.py"]
    CheckAll --> Evals["run_evals.py validate"]
    CheckAll --> Tests["run_tests.py"]
```

#### Impact
- Zero boilerplate friction when creating new Spec v2 documents.
- One command verifies the entire Builder hub locally before publication.
- Cleaner worktree pruning, fewer false positives in telemetry and link/path checks, and leaner `AGENTS.md` context.

## Assumptions
- `.codex/` and `.superpowers/` contain no Git-tracked files (verified via `git ls-files`).
- `AGENTS.md` trimming preserves every authority gate, trust boundary, and assertion checked by `test_skill_consolidation.py`.

## Risks
- Over-trimming `AGENTS.md` can break assertions in `test_skill_consolidation.py` or weaken a policy gate; run `test_skill_consolidation.py` and review the full `AGENTS.md` diff carefully.
- `check_all.py` invoking `run_tests.py` inside a unit test would recurse if not scoped; test `check_all.py` with `--skip-tests` or a targeted test filter.

## Definition of Done
- [x] `.agents/skills/write-implementation-plan/scripts/new_spec.py` generates valid Spec v2 drafts and is documented in `SKILL.md`.
- [x] `.agents/check_all.py` runs hub check, eval validation, and unit tests in one command.
- [x] `README.md`, `AGENTS.md`, `ste-rules.md`, and `write-test-report/SKILL.md` are updated and aligned.
- [x] Reviewer rough edges are fixed, untracked `.codex/` and `.superpowers/` are removed, and `python .agents/check_all.py --seed 42` exits 0.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user approved items 2, 3, 4, 5, 6, and the local `.codex`/`.superpowers` cleanup on 2026-12-20.
- Combined reviewer `combined-reviewer-ergonomics` found `0386b9fcbcf98aaa716b8c6c3fc85bae7a0b7226` ready with zero blockers.
- Non-blocking note: add a dedicated earlier-line plain-text test for `first_link_line` in a future touch.
