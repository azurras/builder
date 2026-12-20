# Spec: Phase 2 — Add behavioral skill eval harness and blind A/B grading

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-phase2` (`802e2fe8b3b4cbf99b07646471d979cd63f479ea77f7092b1bbfbd80aaefcb4a`)
- **Revision:** `0862466062d087dbc37f1b0a7d102b4a2482ac9d`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/phase2-plan.md`)
- **Proof Mode:** `native` — Builder eval library, CLI, and hub validator have no standalone runtime server; unit tests and CLI runs execute all changed code directly.

## Problem / Motivation
Builder unit tests verify Python helper scripts, but Builder has no behavioral evaluation suite for the skills themselves.

- Editing a skill in `.agents/skills/` has no structured benchmark to measure whether agent outputs improve or regress.
- There is no blind A/B comparison helper to grade two skill variants without label or position bias.
- Skill eval cases can drift from `.agents/skills/` if hub validation does not check the eval catalog.

## Goals
- Create a zero-dependency skill eval library in `.agents/lib/skill_evals.py` with deterministic grading and seeded blind A/B shuffling (`R-1`).
- Check in a starter catalog of 12 real Builder skill eval cases in `.agents/evals/cases.json` and a CLI runner in `.agents/evals/run_evals.py` (`R-2`).
- Validate `.agents/evals/cases.json` automatically inside `validate_hub_state.py` during `check_hub.py` (`R-3`).
- Cover schema validation, grading, blind A/B replay, and CLI exit codes in `.agents/tests/test_skill_evals.py` and publish to `main` (`R-4`).

## Non-Goals
- Calling external LLM APIs from `run_evals.py` (keeps Builder offline, stdlib-only, and credential-free).
- Parallel worktree orchestration (Phase 3), Chief of Staff workflows (Phase 4), or delivery telemetry (Phase 5).
- Modifying spoke repositories.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Implement `.agents/lib/skill_evals.py` with suite schema validation, deterministic regex and Spec v2 grading, aggregate scoring, and seeded blind A/B prompt generation and resolution. |
| R-2 | Add `.agents/evals/cases.json` with 12 concrete Builder skill eval cases and `.agents/evals/run_evals.py` supporting `validate`, `list`, `grade`, and `blind-ab`. |
| R-3 | Wire `validate_eval_suite` into `validate_hub_state.py` so `check_hub.py` rejects malformed cases or unknown skill names. |
| R-4 | Add unit tests in `.agents/tests/test_skill_evals.py`, verify `check_hub.py` and `run_tests.py` pass, and publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `skill_evals.py` validates suite schemas, grades passing and failing responses deterministically (including `spec_v2` checks), and reproduces blind A/B assignments from a seed. |
| AC-2 | R-2 | `run_evals.py validate` and `run_evals.py list` succeed on the 12-case `.agents/evals/cases.json`, `grade` exits 0 on passing responses and 1 on failures, and `blind-ab` outputs randomized options with a resolution key. |
| AC-3 | R-3 | `validate_hub_state.py` flags missing fields, duplicate IDs, or unknown skill references in `.agents/evals/cases.json` and passes on the real Builder catalog. |
| AC-4 | R-4 | `test_skill_evals.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` all pass with zero errors. |

## Verification
Run targeted unit tests in `test_skill_evals.py`, invoke `run_evals.py` across all four subcommands, run `check_hub.py`, and run the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test `load_eval_suite`, `grade_response` (regex + `spec_v2`), `score_transcript`, `prepare_blind_ab`, and `resolve_blind_ab` in `test_skill_evals.py`. | PASS | `test_skill_evals.py` verified schema validation, regex and `spec_v2` grading, transcript scoring, and seeded blind A/B replay. |
| AC-2 | Run `run_evals.py validate`, `list`, `grade` (pass and fail fixtures), and `blind-ab` in tests and CLI verification. | PASS | `run_evals.py validate` reported 12 cases across 11 skills; `test_cli_validate_list_grade_and_blind_ab` verified `grade` exit 0 (pass) and exit 1 (fail) plus `list` and `blind-ab`. |
| AC-3 | Test `validate_eval_suite` with unknown skill names, duplicate IDs, and malformed regexes, plus `check_hub.py` on the live repo. | PASS | `test_validate_eval_suite_rejects_unknown_skills_duplicate_ids_and_bad_regex` passed; `check_hub.py --seed 42` passed on the live repository. |
| AC-4 | Run `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` against the committed candidate. | PASS | `check_hub.py --seed 42` checked 556 schemas with zero errors; `run_tests.py` passed 22 of 22 files (248 tests in 30s). |

## Architecture

### Current Architecture
- `.agents/tests/` tests Python scripts and library functions only.
- `validate_hub_state.py` checks skill frontmatter, `agents/openai.yaml`, links, and imports, with no behavioral eval catalog.
- No blind A/B comparison utility exists for skill revisions.

```mermaid
flowchart TD
    Skills[".agents/skills/*"] --> Hub["validate_hub_state.py"]
    Tests[".agents/tests/*"] --> Scripts["Python helpers only"]
    Hub --> Check["check_hub.py"]
```

### New Architecture
- `.agents/lib/skill_evals.py` owns eval schema validation, deterministic grading, and seeded blind A/B comparison.
- `.agents/evals/cases.json` stores 12 versioned behavioral cases mapped to registered skills.
- `.agents/evals/run_evals.py` exposes `validate`, `list`, `grade`, and `blind-ab` CLI commands.
- `validate_hub_state.py` validates `.agents/evals/cases.json` on every `check_hub.py` run.

```mermaid
flowchart TD
    Skills[".agents/skills/*"] --> Hub["validate_hub_state.py"]
    Cases[".agents/evals/cases.json"] --> EvalLib[".agents/lib/skill_evals.py"]
    EvalLib --> Hub
    EvalLib --> CLI[".agents/evals/run_evals.py (validate, list, grade, blind-ab)"]
    EvalLib --> SpecVal["change_spec.validate_spec (for spec_v2 cases)"]
    Hub --> Check["check_hub.py"]
```

#### Impact
- Every skill edit can be graded against concrete regression cases and blind A/B comparisons before merging.
- Hub validation mechanically blocks broken eval cases or stale skill names.
- Zero external dependencies or API keys are added to Builder.

## Assumptions
- Model invocation for blind A/B runs happens in the agent or user harness, which supplies response files to `run_evals.py`.
- Python stdlib (`json`, `random`, `re`, `argparse`, `dataclasses`) is sufficient for all eval operations.

## Risks
- Regex patterns in `cases.json` can become invalid or overly strict if unchecked; validating regex compilation in `load_eval_suite` catches syntax errors immediately.
- Blind A/B labels leak bias if candidate filenames appear in the judge prompt; `prepare_blind_ab` strips source labels and exposes only `Option 1` and `Option 2`.

## Definition of Done
- [x] `.agents/lib/skill_evals.py` implements schema validation, deterministic grading, scoring, and seeded blind A/B helpers.
- [x] `.agents/evals/cases.json` (12 cases) and `.agents/evals/run_evals.py` pass `validate`, `list`, `grade`, and `blind-ab`.
- [x] `validate_hub_state.py` enforces eval catalog validity during `check_hub.py`.
- [x] `.agents/tests/test_skill_evals.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user approved proceeding through the phased SpaceXSI-inspired roadmap starting with Phase 2 behavioral skill evals on 2026-12-20.
- Combined reviewer `combined-reviewer-phase2` found `0862466062d087dbc37f1b0a7d102b4a2482ac9d` ready with zero blockers after fixing `EVAL-02` regex boundaries, CLI exit-0 grading coverage, null checks, and stderr key routing.
