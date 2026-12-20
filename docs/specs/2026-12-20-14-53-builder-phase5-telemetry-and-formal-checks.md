# Spec: Phase 5 — Add delivery telemetry and reusable formal/property checks

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-phase5` (`1c41d4664f47b00b57b169e4525d52ba0a18ecf19d59d0ad11fdc573c4d3cccd`)
- **Revision:** `a05f757ade5e1b3123621d7b0c453b5c312af349`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/phase5-plan.md`)
- **Proof Mode:** `native` — Builder telemetry CLI, quality-check primitives, and unit tests have no standalone runtime server.

## Problem / Motivation
Builder produces specs, evals, and commits, but has no automated delivery telemetry report and no reusable state-space or property-check primitives for new state machines.

- Operators have no single command to measure spec completion rates, proof-mode split, acceptance criteria counts, eval coverage, or git revert rates.
- `quality_checks.py` hard-codes one BFS for `EvidenceState` instead of exposing reusable `explore_state_space` and `check_property` helpers.

## Goals
- Add `.agents/lib/delivery_telemetry.py` and `.agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py` to compute read-only Markdown and JSON delivery metrics (`R-1`).
- Generalize `.agents/lib/quality_checks.py` with reusable `explore_state_space` and `check_property` primitives, preserving `check_completion` and `check_quality` (`R-2`).
- Document `report_delivery_telemetry.py` in `chief-of-staff/SKILL.md` (`R-3`).
- Cover telemetry, revert detection, state-space traces, and property shrinking in unit tests and publish to `main` (`R-4`).

## Non-Goals
- Adding third-party property-testing libraries (such as Hypothesis); Builder stays stdlib-only.
- External dashboards, network telemetry, or spoke repository changes.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Implement `.agents/lib/delivery_telemetry.py` and `.agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py` computing spec status counts, completion rate, proof modes, AC totals, eval counts, and git revert rate read-only. |
| R-2 | Add reusable `explore_state_space` (BFS with shortest failing trace and `max_states` bound) and `check_property` (seeded generator with counterexample shrinking) to `.agents/lib/quality_checks.py`. |
| R-3 | Document `report_delivery_telemetry.py` in `.agents/skills/chief-of-staff/SKILL.md`. |
| R-4 | Add `.agents/tests/test_delivery_telemetry.py` and extend `.agents/tests/test_quality_checks.py`, verify `check_hub.py` and `run_tests.py` pass, and publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `collect_telemetry` computes spec, project, proof-mode, AC, eval, and git revert metrics (handling non-git folders cleanly). `report_delivery_telemetry.py` exits 0 for Markdown and `--json` without mutating files. |
| AC-2 | R-2 | `explore_state_space` finds shortest failing traces and enforces `max_states`; `check_property` reproduces failures by seed and minimizes counterexamples; existing `check_completion` and `check_quality` results stay unchanged. |
| AC-3 | R-3 | `chief-of-staff/SKILL.md` documents `report_delivery_telemetry.py` and passes all `check_hub.py` link and skill checks. |
| AC-4 | R-4 | `test_delivery_telemetry.py`, `test_quality_checks.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors. |

## Verification
Run targeted tests in `test_delivery_telemetry.py` and `test_quality_checks.py`, execute `report_delivery_telemetry.py` against the live Builder hub, run `check_hub.py`, and run the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test `collect_telemetry`, `render_telemetry_markdown`, revert commit detection, non-git fallback, read-only invariance, and CLI Markdown/`--json` output in `test_delivery_telemetry.py`. | PASS | `test_delivery_telemetry.py` verified spec, AC, proof-mode, revert-rate, non-git fallback, and read-only CLI Markdown/`--json` output; live CLI reported 11 specs and 0.00% revert rate. |
| AC-2 | Test `explore_state_space` (valid model, shortest failing trace, `max_states` overflow) and `check_property` (seeded replay, shrinking) in `test_quality_checks.py`. | PASS | `test_quality_checks.py` (11 tests) verified `explore_state_space`, `check_property`, and unchanged `check_completion` (63 states, 630 transitions) and `check_quality`. |
| AC-3 | Inspect `chief-of-staff/SKILL.md` and run `check_hub.py check --root . --seed 42` plus `test_skill_consolidation.py`. | PASS | `chief-of-staff/SKILL.md` documents `report_delivery_telemetry.py`; `check_hub.py` and `test_skill_consolidation.py` (14 tests) passed. |
| AC-4 | Run `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` against the committed candidate. | PASS | `check_hub.py --seed 42` checked 559 schemas with zero errors; `run_tests.py` passed 25 of 25 files (258 tests in 37s). |

## Architecture

### Current Architecture
- `chief-of-staff` produces a queue and worktree digest via `chief_of_staff_digest.py` without historical delivery metrics.
- `quality_checks.py` couples BFS exploration directly to `EvidenceState` and couples fuzz shrinking directly to `fenced`.

```mermaid
flowchart TD
    COS["chief_of_staff_digest.py"] --> Queue["Active Queue & Worktrees only"]
    QC["quality_checks.py"] --> HardBFS["check_completion() (EvidenceState only)"]
    QC --> HardFuzz["check_quality() (fenced only)"]
```

### New Architecture
- `.agents/lib/delivery_telemetry.py` aggregates `docs/specs/*.md`, `.agents/evals/cases.json`, and read-only `git log` revert counts into structured metrics.
- `.agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py` renders Markdown or `--json` telemetry reports.
- `.agents/lib/quality_checks.py` exposes reusable `explore_state_space` and `check_property` primitives, keeping `check_completion` and `check_quality` intact.

```mermaid
flowchart TD
    Specs["docs/specs/*.md"] --> TelLib[".agents/lib/delivery_telemetry.py (read-only)"]
    Evals[".agents/evals/cases.json"] --> TelLib
    Git["git log (read-only)"] --> TelLib
    TelLib --> TelCLI["report_delivery_telemetry.py (Markdown / --json)"]
    QC[".agents/lib/quality_checks.py"] --> BFS["explore_state_space() (reusable BFS)"]
    QC --> Prop["check_property() (seeded + shrinking)"]
    BFS --> CheckComp["check_completion()"]
    Prop --> CheckQual["check_quality()"]
```

#### Impact
- Operators gain repeatable, zero-dependency visibility into completion rate, proof-mode distribution, eval coverage, and revert rate.
- Future state machines and parsers in Builder can reuse `explore_state_space` and `check_property` with one function call instead of duplicating BFS/shrinking logic.
- All existing hub quality checks remain backward-compatible.

## Assumptions
- Revert commits follow standard Git subject prefixes (`Revert "..."` or `revert:`).
- Python stdlib (`collections.deque`, `json`, `random`, `subprocess`) is sufficient for telemetry and bounded model checking.

## Risks
- Running `git log` in a non-git temp directory returns non-zero; handle non-git directories cleanly by reporting `git_commits_total = 0` and `revert_rate = 0.0`.
- Refactoring `check_completion` onto `explore_state_space` must preserve its exact `(63, 630)` state/transition counts and JSON trace format so existing tests pass unchanged.

## Definition of Done
- [x] `.agents/lib/delivery_telemetry.py` and `.agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py` produce read-only Markdown and JSON telemetry.
- [x] `.agents/lib/quality_checks.py` exports `explore_state_space` and `check_property` while preserving `check_completion` and `check_quality`.
- [x] `chief-of-staff/SKILL.md` documents `report_delivery_telemetry.py`.
- [x] `.agents/tests/test_delivery_telemetry.py`, `test_quality_checks.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user approved proceeding to Phase 5 (delivery telemetry and reusable property/state-space checks) on 2026-12-20.
- Combined reviewer `combined-reviewer-phase5` found `a05f757ade5e1b3123621d7b0c453b5c312af349` ready with zero blockers.
- Non-blocking notes: tighten `REVERT_SUBJECT_RE` and add isolated eval-fixture telemetry and custom-shrinker tests in a future touch.
