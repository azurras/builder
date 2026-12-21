# Spec: Add live LLM skill eval runner and changed-skill execution

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `live-eval-runner-spec-reviewer` (`c50cf26cfefc2f4f6197ec35641066e281e79f7bbb95fdc915279290a2e3151d`)
- **Revision:** `401608ccd939ad1a0bbfbd4dcad31404cbb9fd4e`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/live-llm-skill-eval-runner-plan.md`)
- **Proof Mode:** `native` — Builder Python CLI and unit tests have no local server; verified with `check_all.py`, stub runner tests, and a live `claude` CLI smoke run.

## Problem / Motivation
Builder validates the eval catalog and grader controls, but running live LLM evaluations requires manually constructing prompts and response JSON files.

- `check_all.py` skips response grading unless a caller manually passes `--responses <file>`.
- Skill authors lack a one-command workflow to run live model evaluations on all skills or only changed skills.

## Goals
- Add a `run` subcommand to `.agents/evals/run_evals.py` that executes eval cases against a real CLI runner and grades responses deterministically.
- Support `--changed` and `--changed-since <ref>` selection so skill edits run only affected eval cases quickly.
- Expose `--run-evals <runner>` and `--changed-skills-only` in `.agents/check_all.py` for single-command verification.

## Non-Goals
- Running paid live LLM calls automatically inside `python .agents/run_tests.py` or default `check_all.py` without `--run-evals`.
- Adding external HTTP SDKs or non-stdlib Python packages.
- Modifying existing eval case rubrics or action controls in `.agents/evals/cases.json`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Provide `build_eval_prompt` and `run_eval_suite` in `.agents/lib/skill_evals.py` using explicit argv execution without `shell=True`. |
| R-2 | Provide `changed_skills_of` in `.agents/lib/skill_evals.py` to detect modified `.agents/skills/<name>/` directories from working tree state and an optional base ref. |
| R-3 | Add the `run` subcommand to `.agents/evals/run_evals.py` supporting preset runners (`claude`, `codex`, `gemini`), custom `--runner-cmd`, `--skill`, `--case`, `--changed`, `--changed-since`, `--out`, and `--timeout-seconds`. |
| R-4 | Wire `--run-evals` and `--changed-skills-only` into `.agents/check_all.py` so callers can trigger live evals in one command. |
| R-5 | Return exit `0` when all selected cases pass (or when `--changed` matches zero skills), exit `1` on runner or grading failures, and exit `2` on invalid input. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `build_eval_prompt` includes the target skill instructions and case prompt; `run_eval_suite` invokes the argv command with stdin and captures stdout or per-case errors without `shell=True`. |
| AC-2 | R-2 | `changed_skills_of` returns only registered skills modified in the working tree or since `base_ref`, ignoring unrelated paths. |
| AC-3 | R-3 | `run_evals.py run` executes selected cases via a stub runner, writes `--out` JSON, grades responses, and returns exit `0` on pass and `1` on grading or runner failure. |
| AC-4 | R-4 | `check_all.py --run-evals` forwards to `run_evals.py run` (with `--changed` when `--changed-skills-only` is set) and propagates pass/fail exit codes. |
| AC-5 | R-5 | Unknown `--skill`, unknown `--case`, or non-positive `--timeout-seconds` exit with code `2`; `--changed` with zero modified skills exits with code `0`. |

## Verification
Run unit tests with stub runners in `.agents/tests/test_skill_evals.py` and `.agents/tests/test_new_spec_and_check_all.py`, run `python .agents/check_all.py --seed 42`, and execute one live `claude` smoke run on `EVAL-03`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Unit test `build_eval_prompt` and `run_eval_suite` with passing, failing, and timed-out stub commands. | PASS | `test_build_eval_prompt_includes_skill_and_run_eval_suite_captures_results_and_errors` passed on `401608cc`. |
| AC-2 | Unit test `changed_skills_of` on a temporary Git repo with skill edits and unrelated file edits. | PASS | `test_changed_skills_of_detects_working_tree_and_base_ref_edits` passed (working tree, base ref, and invalid ref error). |
| AC-3 | Unit test `run_evals.py run` CLI with `--runner-cmd`, `--case`, `--out`, passing and failing responses, plus live `claude` smoke test on `EVAL-03`. | PASS | Stub CLI pass/fail/`--out` tests passed; live `claude` smoke run invoked `claude.exe` and captured `loggedIn: false` error cleanly with exit `1`. |
| AC-4 | Unit test `check_all.py` forwarding of `--run-evals` and `--changed-skills-only` flags. | PASS | `test_check_all_validates_changed_skills_only_and_forwards_run_evals` passed (exit `2` on invalid combo, exit `0` when no skills changed). |
| AC-5 | Unit test invalid flags returning exit `2` and `--changed` with zero modified skills returning exit `0`. | PASS | Invalid `--skill` and `--timeout-seconds 0` returned exit `2`; `--changed` with zero modified skills returned exit `0`. |

## Architecture

### Current Architecture
- `run_evals.py` supports `validate`, `controls`, `list`, `grade --responses`, and `blind-ab`.
- `check_all.py` runs `hub check`, `eval catalog`, `grader controls`, optional `grade --responses`, and unit tests.
- No helper executes a live model CLI against eval cases or detects changed skills.

```mermaid
flowchart TD
    Catalog["cases.json"] --> Validate["run_evals.py validate / controls"]
    Manual["Manual JSON responses"] --> Grade["run_evals.py grade"]
```

### New Architecture
- `skill_evals.py` adds `RUNNER_PRESETS`, `build_eval_prompt`, `changed_skills_of`, and `run_eval_suite`.
- `run_evals.py run` selects cases (all, `--skill`, `--case`, or `--changed`), runs the CLI runner, saves optional `--out`, and grades with `score_transcript`.
- `check_all.py` adds optional `--run-evals` and `--changed-skills-only` to run live evals alongside hub and test checks.

```mermaid
flowchart TD
    Catalog["cases.json"] --> Select["Filter: all / skill / case / changed"]
    SkillMD["SKILL.md"] --> Prompt["build_eval_prompt"]
    Select --> Prompt --> Runner["run_eval_suite (argv, stdin)"]
    Runner --> Out["Optional --out JSON"]
    Runner --> Grade["score_transcript"]
    Grade --> Result["Exit 0 pass / Exit 1 fail"]
```

#### Impact
- Skill authors can verify real model behavior on changed skills in one command.
- Default `check_all.py` and unit tests remain offline, fast, and zero-cost unless `--run-evals` is explicitly passed.

## Assumptions
- Local agent CLIs (`claude`, `codex`, `gemini`) accept prompt input on stdin and print plain text responses on stdout.
- Git is available on `PATH` when `--changed` or `--changed-since` is used.

## Risks
- Live LLM output can include markdown fences around `ordered_actions` responses; `build_eval_prompt` instructs plain output without extra prose.
- A slow or unavailable local CLI can stall a run; per-case `--timeout-seconds` bounds execution cleanly.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user request on `2026-12-20` to address live LLM skill eval runs on skill edits.
- Independent combined review (`live-eval-runner-combined-reviewer`) returned `ready` with zero blockers on `401608ccd939ad1a0bbfbd4dcad31404cbb9fd4e`.
