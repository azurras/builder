# Spec: Consolidate repo instructions on AGENTS.md and remove CLAUDE.md

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-single-agents-md` (`684546f9b8be2af0d44577bbd640ff01ced0475e8435bf01292e8b864507fb5a`)
- **Revision:** `7512862a2539c906ba0cedd02d612e4f79657b3d`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/single-agents-md-plan.md`)
- **Proof Mode:** `native` — Removing `CLAUDE.md` and updating Builder docs, hub validator, and unit tests has no standalone runtime server.

## Problem / Motivation
Builder still maintains a `CLAUDE.md` wrapper file importing `@AGENTS.md`, even though Claude Code (since v2.1.277 in September 2026), OpenAI Codex, Cursor, and Antigravity all natively read `AGENTS.md`.

- Maintaining `CLAUDE.md` alongside `AGENTS.md` adds redundant root instruction files.
- `test_skill_consolidation.py` and `validate_hub_state.py` currently assume `CLAUDE.md` exists.

## Goals
- Remove `CLAUDE.md` so `AGENTS.md` is the single root instruction file for every agent (`R-1`).
- Keep the `.claude/skills` symlink to `../.agents/skills` intact because Claude Code still discovers project skills under `.claude/skills/` (`R-2`).
- Update `AGENTS.md`, `README.md`, `validate_hub_state.py`, and unit tests to enforce the single `AGENTS.md` convention (`R-3`).

## Non-Goals
- Removing the `.claude/skills` symlink or `.claude/settings.json`.
- Modifying spoke repositories.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Delete `CLAUDE.md` from the Builder repository root. |
| R-2 | Preserve the `.claude/skills` symlink to `../.agents/skills` and its hub validation check. |
| R-3 | Update `AGENTS.md`, `README.md`, `validate_hub_state.py`, `test_hub_guardrails.py`, and `test_skill_consolidation.py` to remove `CLAUDE.md` references and verify `CLAUDE.md` stays absent, then publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `CLAUDE.md` does not exist in the repository root and `validate_hub_state.py` rejects reintroducing `CLAUDE.md`. |
| AC-2 | R-2 | `.claude/skills` remains a valid symlink to `../.agents/skills` and passes `validate_claude_skills_link`. |
| AC-3 | R-3 | `AGENTS.md` and `README.md` state that all agents read `AGENTS.md` directly; `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` pass with zero errors. |

## Verification
Run targeted tests in `test_hub_guardrails.py` and `test_skill_consolidation.py`, run `check_hub.py`, and run the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Verify `CLAUDE.md` is deleted and add a test in `test_hub_guardrails.py` confirming `validate_hub_state.py` rejects a reintroduced `CLAUDE.md`. | PASS | `CLAUDE.md` deleted in `7512862`; `test_single_root_policy_rejects_reintroduced_claude_md` and `test_skill_consolidation.py` passed. |
| AC-2 | Verify `.claude/skills` symlink passes `check_hub.py` and `test_skill_consolidation.py`. | PASS | `.claude/skills` remains a valid symlink to `../.agents/skills`; `check_hub.py` and `test_skill_consolidation.py` (14 tests) passed. |
| AC-3 | Inspect `AGENTS.md` and `README.md`, run `check_hub.py check --root . --seed 42`, and run `python .agents/run_tests.py`. | PASS | `AGENTS.md` and `README.md` reference `AGENTS.md` directly; `check_hub.py --seed 42` checked 560 schemas; `run_tests.py` passed 25 of 25 files (259 tests in 34s). |

## Architecture

### Current Architecture
- Root instructions split across `AGENTS.md` and a `CLAUDE.md` wrapper importing `@AGENTS.md`.
- `test_skill_consolidation.py` asserts `CLAUDE.md` exists and contains `@AGENTS.md`.
- `.claude/skills` symlinks to `../.agents/skills`.

```mermaid
flowchart TD
    Codex["Codex / Cursor / Antigravity"] --> Agents["AGENTS.md"]
    Claude["Claude Code"] --> ClaudeWrapper["CLAUDE.md (@AGENTS.md)"]
    ClaudeWrapper --> Agents
    Claude --> ClaudeSkills[".claude/skills -> ../.agents/skills"]
```

### New Architecture
- `AGENTS.md` is the sole root instruction file read natively by Claude Code, Codex, Cursor, and Antigravity.
- `validate_hub_state.py` rejects reintroducing `CLAUDE.md`.
- `.claude/skills` remains symlinked to `../.agents/skills` for Claude Code skill discovery.

```mermaid
flowchart TD
    AllAgents["Claude Code / Codex / Cursor / Antigravity"] --> Agents["AGENTS.md (single root policy)"]
    Claude["Claude Code"] --> ClaudeSkills[".claude/skills -> ../.agents/skills"]
    HubCheck["validate_hub_state.py"] --> NoClaude["Rejects CLAUDE.md wrapper"]
```

#### Impact
- Eliminates redundant root instruction wrapper files while keeping every major AI coding tool working natively.
- Mechanically prevents `CLAUDE.md` from creeping back into Builder.
- Preserves Claude Code skill discovery through `.claude/skills`.

## Assumptions
- Claude Code v2.1.277+ (September 2026) natively falls back to `AGENTS.md` when `CLAUDE.md` is absent.
- Claude Code continues to discover project skills from `.claude/skills/`.

## Risks
- Older Claude Code installations prior to v2.1.277 do not read `AGENTS.md` automatically; upgrading Claude Code resolves this without restoring wrapper files.

## Definition of Done
- [x] `CLAUDE.md` is deleted from Builder.
- [x] `AGENTS.md`, `README.md`, and `validate_hub_state.py` reflect and enforce `AGENTS.md` as the single root policy file.
- [x] `.claude/skills` symlink remains valid and tested.
- [x] `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user requested consolidating on `AGENTS.md` after confirming native `AGENTS.md` support across major AI tools on 2026-12-20.
- Combined reviewer `combined-reviewer-single-agents-md` found `7512862a2539c906ba0cedd02d612e4f79657b3d` ready with zero blockers.
