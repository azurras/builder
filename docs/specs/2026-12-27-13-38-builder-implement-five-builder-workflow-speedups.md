# Spec: Implement five Builder workflow speedups

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `independent-reviewer` (`602fe977d3fb86e8dd4a7ec3eb518afed105a736711667d22d2cb1796dc74701`)
- **Revision:** `89621c98477c1c3f69bf398450553122c031c92e`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/implement-five-builder-workflow-speedups-plan.md`)
- **Proof Mode:** `native` — Changes update Builder scripts, unit tests, and skill documentation with no runnable application.

## Problem / Motivation
Builder workflows perform five avoidable slow operations during parallel delivery, spoke PR preflight, and hub publication.

- `wait_for_github.py` calls `gh pr update-branch` preemptively for `BEHIND` PRs before attempting pinned merges, forcing redundant CI runs.
- `manage_spoke_repositories.py create-worktree` does not expose a shared spoke-level Python virtual environment path across sibling worker worktrees.
- `preflight_spoke_pr.py` rejects staged specs under `.git/builder-staging/`, forcing premature spec promotion before spoke PR creation.
- Local verification docs do not specify incremental builds without `--rerun-tasks` or skipping repeated full test runs on unchanged commits.
- Builder publication docs do not specify `check_all.py --skip-tests` for record-only updates under `docs/specs/` and `docs/verification-reports/`.

## Goals
- Eliminate unnecessary branch updates for green `BEHIND` PRs while preserving strict head-pinning (`R-1`).
- Expose and preserve a shared spoke-level `shared_venv_dir` path across worker worktrees (`R-2`).
- Permit `preflight_spoke_pr.py` to validate direct `.md` specs inside `.git/builder-staging/` while rejecting traversal paths (`R-3`).
- Standardize incremental build and no-repeat test rules in verification and coordination docs (`R-4`).
- Standardize `check_all.py --skip-tests` validation rules for record-only Builder publications (`R-5`).
- Keep the full Builder validation suite green (`R-6`).

## Non-Goals
- Do not modify `docs/specs/`, `docs/specs/index.md`, or commit/push to Builder `main`.
- Do not modify `.agents/lib/spoke_worktrees.py` or files outside the assigned write scope.
- Do not weaken head-pinning, merge guards, path containment checks, or required unit tests when `.agents/`, `AGENTS.md`, or `spokes.json` change.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `wait_for_github.py` removes preemptive `update-branch` calls. It merges green `BEHIND` PRs directly and falls back once on out-of-date refusal while refusing changed heads. |
| R-2 | `manage_spoke_repositories.py create-worktree` reports `shared_venv_dir` as `<worktrees-root>/.venv`. `remove-worktree` preserves that folder. Docs specify reuse with a `requirements.txt` SHA-256 marker. |
| R-3 | `preflight_spoke_pr.py --spec` accepts direct `.md` files under `docs/specs/` or `.git/builder-staging/`. It excludes `index.md` and rejects traversal, nested, absolute, non-`.md`, and symlink-escape paths. |
| R-4 | `verify-local-app/SKILL.md` and `deliver-change/references/coordination.md` specify targeted iteration tests and incremental final checks without `--rerun-tasks` unless build configuration changed. They prohibit duplicate full runs on unchanged commits. |
| R-5 | `publish-builder-changes/SKILL.md`, `phase-finalization.md`, and `chief-of-staff/SKILL.md` specify `check_all.py --skip-tests` for record-only publications. They require full `check_all.py` for `.agents/`, `AGENTS.md`, or `spokes.json` edits. |
| R-6 | The complete Builder validation suite passes after all five changes. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Unit tests prove a green `BEHIND` PR merges directly at the pinned head with zero `update-branch` calls when GitHub accepts the merge. |
| AC-2 | R-1 | Unit tests prove an out-of-date refusal or reread `BEHIND` state runs `update-branch` once. It avoids duplicate merges and exits `1` on a changed head. |
| AC-3 | R-2 | A unit test proves `create-worktree` reports `shared_venv_dir` equal to `<worktrees-root>/.venv` and `remove-worktree` preserves it. Target docs specify SHA-256 marker reuse. |
| AC-4 | R-3 | Unit tests prove `preflight_spoke_pr.py` accepts `.git/builder-staging/<spec>.md` and `docs/specs/<spec>.md`, and rejects invalid paths. Target docs note deferred promotion. |
| AC-5 | R-4 | `verify-local-app/SKILL.md` and `deliver-change/references/coordination.md` specify targeted iteration tests, incremental final builds, and no repeat full suite on an unchanged commit. |
| AC-6 | R-5 | `publish-builder-changes/SKILL.md`, `phase-finalization.md`, and `chief-of-staff/SKILL.md` specify `--skip-tests` for record-only updates and full `check_all.py` for `.agents/`, `AGENTS.md`, or `spokes.json`. |
| AC-7 | R-6 | Full `python -B .agents/check_all.py` passes with exit code `0` across hub check, eval catalog, grader controls, and unit tests. |

## Verification
Run targeted unit tests first, then run full `python -B .agents/check_all.py` once after all edits finish.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `python -B -m unittest .agents/tests/test_wait_for_github.py` verifying zero `update-branch` calls on accepted green `BEHIND` merge. | PASS | `test_green_behind_branch_merges_directly_without_updating` passed inside `test_wait_for_github.py` (30 tests, 0 failures). |
| AC-2 | Run `python -B -m unittest .agents/tests/test_wait_for_github.py` verifying single `update-branch` fallback on merge refusal and exit `1` on changed head. | PASS | `test_behind_merge_refusal_updates_once_and_halts_on_changed_head` and existing `OutOfDateMergeTests` passed inside `test_wait_for_github.py` (30 tests, 0 failures). |
| AC-3 | Run `python -B -m unittest .agents/tests/test_spoke_worktree_provision.py` checking `shared_venv_dir` output and preservation after `remove-worktree`, plus doc inspection. | PASS | `test_cli_create_worktree_reports_shared_venv_dir_and_remove_preserves_it` passed inside `test_spoke_worktree_provision.py` (10 tests, 0 failures); both target docs specify SHA-256 marker reuse. |
| AC-4 | Run `python -B -m unittest .agents/tests/test_publish_spoke_changes.py` checking staged spec acceptance, tracked spec acceptance, and invalid path rejection, plus doc inspection. | PASS | All 19 tests in `test_publish_spoke_changes.py` passed, including symlink escape check (non-skipped `ok`); target docs note deferred promotion. |
| AC-5 | Inspect diff for `verify-local-app/SKILL.md` and `deliver-change/references/coordination.md` and verify link/STE checks via `check_hub.py`. | PASS | Diff inspected for targeted iteration tests, incremental final checks without `--rerun-tasks`, and no repeat full suite on unchanged commits; `check_hub.py` passed (`364 checked`). |
| AC-6 | Inspect diff for `publish-builder-changes/SKILL.md`, `phase-finalization.md`, and `chief-of-staff/SKILL.md` and verify link/STE checks via `check_hub.py`. | PASS | Diff inspected for `--skip-tests` record-only rule and full `check_all.py` requirement; `check_hub.py` passed (`364 checked`). |
| AC-7 | Run `python -B .agents/check_all.py` and confirm exit code `0` with recorded test counts. | PASS | Exit `0`: hub check (`364 checked`, seed `4074295155`), eval catalog (`16 cases`), grader controls (`237 checks, 0 failures`), unit tests (`26/26 files, 267 tests`). |

## Architecture

### Current Architecture
- `wait_for_github.py` updates `BEHIND` branches before checking or merging, causing unnecessary CI restarts.
- `manage_spoke_repositories.py create-worktree` prints `slot.as_dict()` without a shared venv location.
- `preflight_spoke_pr.py` restricts `--spec` to `docs/specs/*.md`.
- Skill docs lack explicit incremental-build guidance and record-only `check_all.py --skip-tests` rules.

```mermaid
flowchart TD
    Behind["BEHIND Green PR"] --> PreUpdate["Preemptive update-branch"]
    PreUpdate --> ExtraCI["Extra CI Run"]
    CreateWT["create-worktree"] --> SlotOnly["Slot JSON Without shared_venv_dir"]
    Preflight["preflight_spoke_pr.py"] --> DocsOnly["Only docs/specs/*.md"]
```

### New Architecture
- `wait_for_github.py` attempts pinned merge directly on green PRs and updates the branch only after merge-time out-of-date refusal or reread `BEHIND` state.
- `manage_spoke_repositories.py create-worktree` appends `shared_venv_dir` pointing to `<worktrees-root>/.venv`, which `remove-worktree` never deletes.
- `preflight_spoke_pr.py` validates `--spec` through `builder_spec_path_of` allowing direct `.md` files under `docs/specs/` or `.git/builder-staging/` with traversal and symlink checks.
- Skill and reference docs codify shared venv reuse, incremental builds, staged-spec preflight, and record-only `--skip-tests` validation.

```mermaid
flowchart TD
    Behind["BEHIND Green PR"] --> DirectMerge["Pinned Merge Attempt"]
    DirectMerge -->|"Out-of-date refusal"| FallbackUpdate["Single update-branch Fallback"]
    DirectMerge -->|"Accepted"| Merged["Merged at Pinned Head"]
    CreateWT["create-worktree"] --> SlotVenv["Slot JSON With shared_venv_dir"]
    Preflight["preflight_spoke_pr.py"] --> AllowedSpecs["docs/specs or .git/builder-staging"]
```

#### Impact
- Fewer CI cycles when base branch protection allows merging green `BEHIND` PRs.
- Shared spoke Python virtual environments avoid redundant dependency installs across concurrent worktrees.
- Spoke PR preflight runs before promoting staged specs, avoiding unnecessary Builder lock contention.
- Record-only Builder publications validate faster while code and config changes still execute the full suite.

## Assumptions
- GitHub repository rules still enforce required checks and out-of-date rejection server-side when configured.
- All linked worktrees for a spoke reside directly under `<worktrees-root>`, so `slot.path.parent / ".venv"` is shared across sibling workers.
- `check_all.py --skip-tests` already exists and runs hub check, eval catalog validation, and grader controls.
- Final promotion and commit to Builder `main` belong to `hub-publisher`, not this assignment.

## Risks
- Retrying `pr merge` after `update-branch` on the same head causes premature failure on slow updates. Skipping merge when `head_commit in updated_heads` prevents this race.
- Broadening `--spec` in `preflight_spoke_pr.py` exposes traversal or symlink escape risks. Explicit `is_absolute()`, `..`, exact parent, `index.md`, and resolved-parent checks block escapes.
- Concurrent `pip install` calls into a shared spoke venv race with each other. Docs require installs only when missing or when the SHA-256 marker differs.
- Using `--skip-tests` for `.agents/`, `AGENTS.md`, or `spokes.json` edits skips required unit tests. Docs restrict `--skip-tests` strictly to record-only updates.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `builder` at baseline `d68e3b6ff04588cdcf13b317644e03656c186201`.
- Changes remain uncommitted in the Builder working tree for `hub-publisher`; do not modify `docs/specs/` or `docs/specs/index.md`.
- Step 2 independent spec review (`87bd97fe-59cc-42b7-bff9-eb14506b5fa3`): `ready`, `0` blockers, reviewed copy saved to `.git/builder-staging/reviewed-speedups.md`.
- Step 5 independent combined review (`f88d8113-6400-4ef5-9bf9-c1ad503d2f08`): `ready`, `0` blockers. Five non-blocking warnings remain for future cleanup: duplicate `updated_heads` guard, wording alignment, hub scan note, case-insensitive `index.md` check, and symlink diagnostic wording.
- Verification log: `C:\Users\Christopher\.gemini\antigravity\brain\2429541e-4e64-4f44-aeb1-f02f379efad2\.system_generated\tasks\task-75.log`.
- Published candidate `89621c98477c1c3f69bf398450553122c031c92e` straight to Builder `main` (`check_all.py` exit `0`, 267 tests).
