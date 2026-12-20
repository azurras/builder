# Spec: Phase 4 — Add Chief of Staff skill, digest CLI, and Manager-Worker split

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-phase4` (`f432fa512d9edff391367a88d7e04e3cc56386a4e8861708034c0625c58af4be`)
- **Revision:** `fb8ca58526bd1b34066178864537a36f90b41c7c`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/phase4-plan.md`)
- **Proof Mode:** `native` — Builder Chief of Staff skill, read-only digest CLI, and unit tests have no standalone runtime server.

## Problem / Motivation
Builder supports parallel spoke worktrees, but has no macro-coordination role. Agents lack a dedicated coordinator to triage specs, summarize active worktrees, and dispatch Manager and Worker agents.

- There is no read-only Chief of Staff skill separating macro triage from code editing.
- Agents have no deterministic digest command summarizing active, blocked, and ready specs alongside spoke worktree state.
- The Manager-to-Worker dispatch boundary is not codified as a repeatable role hierarchy.

## Goals
- Add `.agents/lib/chief_of_staff.py` and `.agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py` to generate prioritized Markdown and JSON digests read-only (`R-1`).
- Add `.agents/skills/chief-of-staff/SKILL.md` and aligned `agents/openai.yaml` codifying the Chief of Staff, Manager, and Worker hierarchy (`R-2`).
- Add `EVAL-13` for `chief-of-staff` to `.agents/evals/cases.json` (`R-3`).
- Cover priority ordering, missing spoke clones, active worktrees, and CLI modes in `.agents/tests/test_chief_of_staff.py` and publish to `main` (`R-4`).

## Non-Goals
- Granting the Chief of Staff permission to edit code, commit, or push changes.
- Automated delivery telemetry metrics and property-test helpers (Phase 5).
- Modifying spoke repositories.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Implement `.agents/lib/chief_of_staff.py` and `.agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py` to collect specs, spokes, and active worktrees read-only and emit Markdown or `--json` digests. |
| R-2 | Add `.agents/skills/chief-of-staff/SKILL.md` and `agents/openai.yaml` defining the read-only Chief of Staff, per-spec Manager, and worktree Worker roles. |
| R-3 | Add `EVAL-13` covering `chief-of-staff` read-only boundaries and delegation rules to `.agents/evals/cases.json`. |
| R-4 | Add `.agents/tests/test_chief_of_staff.py`, verify `check_hub.py` and `run_tests.py` pass, and publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `build_digest_data` prioritizes active specs (`blocked`, `verified`, `reviewed`, `draft`), handles missing spoke clones without failing, lists active worktrees, and `chief_of_staff_digest.py` exits 0 for Markdown and `--json`. |
| AC-2 | R-2 | `.agents/skills/chief-of-staff/SKILL.md` and `agents/openai.yaml` pass `check_hub.py` frontmatter, metadata, link, and portable-path checks, and forbid Chief of Staff code edits. |
| AC-3 | R-3 | `run_evals.py validate` passes with 13 cases across 12 skills, and `EVAL-13` grades read-only delegation responses accurately. |
| AC-4 | R-4 | `test_chief_of_staff.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors. |

## Verification
Run targeted unit tests in `test_chief_of_staff.py` and `test_skill_evals.py`, run `chief_of_staff_digest.py` against the live Builder hub, run `check_hub.py`, and run the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test `build_digest_data`, `render_digest_markdown`, priority order, missing local spoke clones, active worktrees, and CLI Markdown/`--json` output in `test_chief_of_staff.py`. | PASS | `test_chief_of_staff.py` verified priority ordering, missing and corrupt spoke handling, active worktrees, read-only invariance, and CLI Markdown/`--json` exit 0. |
| AC-2 | Inspect `chief-of-staff/SKILL.md` and `agents/openai.yaml` and run `check_hub.py check --root . --seed 42`. | PASS | `chief-of-staff/SKILL.md` forbids code edits; `openai.yaml` references `$chief-of-staff`; `check_hub.py` and `test_skill_consolidation.py` passed. |
| AC-3 | Run `run_evals.py validate` and update `test_skill_evals.py` to assert 13 cases across 12 skills. | PASS | `run_evals.py validate` reported 13 cases across 12 skills; `test_skill_evals.py` passed all 6 tests. |
| AC-4 | Run `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` (including updated `test_skill_consolidation.py` and `test_skill_evals.py`) against the committed candidate. | PASS | `check_hub.py --seed 42` checked 558 schemas with zero errors; `run_tests.py` passed 24 of 24 files (254 tests in 30s). |

## Architecture

### Current Architecture
- `deliver-change` and `coordination.md` cover single-spec delivery and parallel spoke worktree provisioning.
- No skill or script aggregates active specs, spokes, and worktrees into one macro queue or digest.
- `.agents/evals/cases.json` covers 11 skills across 12 cases.

```mermaid
flowchart TD
    Registry["spokes.json"] --> Manage["manage_spoke_repositories.py"]
    Specs["docs/specs/*.md"] --> CheckSpec["check_spec.py"]
    Manage --> WT["Linked Worktrees"]
```

### New Architecture
- `.agents/lib/chief_of_staff.py` aggregates `spokes.json`, `docs/specs/*.md`, and active linked worktrees read-only into prioritized queue data.
- `.agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py` renders Markdown or JSON digests for daily triage and Manager dispatch.
- `.agents/skills/chief-of-staff/SKILL.md` defines the read-only Chief of Staff, Manager, and Worker hierarchy, covered by `EVAL-13`.

```mermaid
flowchart TD
    Registry["spokes.json"] --> COSLib[".agents/lib/chief_of_staff.py (read-only)"]
    Specs["docs/specs/*.md"] --> COSLib
    WT["Linked Worktrees"] --> COSLib
    COSLib --> DigestCLI["chief_of_staff_digest.py (Markdown / --json)"]
    DigestCLI --> COS["Chief of Staff (no code edits)"]
    COS --> Mgr["Manager (per spec / spoke)"]
    Mgr --> Wkr["Worker (isolated worktree slot)"]
```

#### Impact
- Operators and scheduled runs can generate an instant hub status digest across all projects and active worktrees.
- Clear Chief of Staff -> Manager -> Worker boundaries prevent macro coordination agents from making unreviewed code edits.
- All 12 Builder skills remain covered by `cases.json` and `check_hub.py`.

## Assumptions
- Local spoke clones may be absent on some machines; digest generation reports them as `missing` instead of failing.
- GitHub comment triage continues to use `triage_github_comments.py` when online triage is requested.

## Risks
- Adding a 12th skill and 13th eval case breaks tests that hard-code 11 skills or 12 cases. Update `test_skill_consolidation.py` (`expected` skill set) and `test_skill_evals.py`, set `allow_implicit_invocation: true`, and run the full suite.
- Running `list_worker_worktrees` on a missing or corrupt spoke checkout can raise `ValueError`; catch and record the spoke state cleanly in the digest without aborting.

## Definition of Done
- [x] `.agents/lib/chief_of_staff.py` and `.agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py` generate read-only Markdown and JSON digests.
- [x] `.agents/skills/chief-of-staff/SKILL.md` and `agents/openai.yaml` pass all hub frontmatter, metadata, link, and path checks.
- [x] `.agents/evals/cases.json` includes `EVAL-13` for `chief-of-staff` and passes `run_evals.py validate`.
- [x] `.agents/tests/test_chief_of_staff.py`, `test_skill_evals.py`, `test_skill_consolidation.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user approved proceeding to Phase 4 (Chief of Staff -> Manager -> Worker split) on 2026-12-20.
- Combined reviewer `combined-reviewer-phase4` found `fb8ca58526bd1b34066178864537a36f90b41c7c` ready with zero blockers.
- Non-blocking notes: add direct `EVAL-13` `grade_response` tests and consider frozen dataclasses for spoke digest rows in a future touch.
