# Spec: Parallel Chief of Staff, recursive Managers, and hub concurrency

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-parallel-cos` (`fb71c58071afd51e015a88d0598be873e5fbed61f9b756c144a97573fc446fc3`)
- **Revision:** `01c44a6d5963c38b0178f21a784b88a365e4278f`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/parallel-chief-of-staff-plan.md`)
- **Proof Mode:** `native` — Builder orchestration libraries, CLI scripts, policy docs, evals, and unit tests have no standalone runtime server.

## Problem / Motivation
Builder defines Chief of Staff, Manager, and Worker roles, but multi-project and multi-task work still serializes in practice. Seven structural gaps force one agent to run sequentially or cause collisions between concurrent Managers.

- `AGENTS.md` routes delivery work directly to `deliver-change` instead of routing the root agent through `chief-of-staff`.
- Role boundaries do not codify recursive Manager dispatch, tool permissions, model tiering, or depth-1 host fallbacks.
- Concurrent Managers writing into `docs/specs/` collide on `docs/specs/index.md` and `publish_builder_changes.py`.
- `spoke_worktrees.py` has a port allocation race, lacks per-slot environment bundles, and lacks an immediate `remove-worktree` CLI mode.
- Managers lack explicit patterns for intra-project Worker fan-out onto a shared integration branch and parallel verification legs.
- CI waits, `autoDeploy` rollouts, and synchronous LLM reviews stall unrelated work without compact review packets or centralized merge queues.
- Active Manager assignments live only in chat history instead of a local gitignored dispatch ledger readable by `chief_of_staff_digest.py`.

## Goals
- Harden spoke worktree isolation with locked slot leases, port blocks, env bundles, and `remove-worktree` (`R-1`).
- Prevent hub publication races with an atomic lockfile and gitignored spec staging with explicit promotion (`R-2`).
- Add a local gitignored dispatch board CLI integrated read-only into the Chief of Staff digest (`R-3`).
- Make Chief of Staff the default top-level coordinator and codify recursive roles, intra-project fan-out, and CI/review pipelining (`R-4`).
- Add behavioral eval `EVAL-17` and regression unit tests covering recursive multi-project delegation and concurrency guards (`R-5`).
- Verify every criterion with `check_all.py`, live CLI checks, and independent reviews before publishing to `main` (`R-6`).

## Non-Goals
- Running concurrent Git commits or pushes directly against Builder `main`.
- Modifying any spoke repository or changing spoke application build commands.
- Adding a background daemon, external database, or remote coordination server.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add locked slot leases (`.slots.json`), non-overlapping port blocks, `.scratch/<worker>/slot.env` bundles, and `remove-worktree` to `.agents/lib/spoke_worktrees.py` and `manage_spoke_repositories.py`. |
| R-2 | Add `.agents/lib/hub_locks.py` with atomic file locking and `.git/builder-staging/` spec staging. Wire `hub-publish.lock` into `publish_builder_changes.py` and add `--staged` and `--promote` to `new_spec.py`. |
| R-3 | Add `.agents/lib/dispatch_board.py` and `.agents/skills/chief-of-staff/scripts/chief_of_staff_board.py` for `.git/builder-dispatch.json` with collision guards. Surface active assignments, publish queue, and staged specs read-only in `chief_of_staff.py`. |
| R-4 | Update `AGENTS.md`, `chief-of-staff`, `deliver-change`, `publish-builder-changes`, and `publish-spoke-changes` docs, plus `chief-of-staff/references/roles-and-parallelism.md`. Codify Chief default routing, recursive roles, tool/model/depth-1-fallback rules, intra-project fan-out, compact review packets, background CI overlap, and centralized `autoDeploy` queues. |
| R-5 | Add `EVAL-17` to `.agents/evals/cases.json` for recursive multi-project delegation with serialized hub publication. Add unit tests across all new and changed modules and eval assertions. |
| R-6 | Pass `validate_hub_state.py`, `quality_checks` (seed 42), `run_evals.py`, `run_tests.py`, and live CLI checks. Complete independent reviews with zero blockers and publish selected files to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `create-worktree` reserves unique port blocks in `.slots.json` and writes `slot.env`. `remove-worktree` refuses dirty or unmerged slots without `--force` and cleanly removes merged slots and leases. |
| AC-2 | R-2 | Concurrent `hub-publish.lock` acquisition fails with an owner diagnostic. `new_spec.py --staged` writes inside `.git/builder-staging/`. `new_spec.py --promote` validates and moves a staged spec into `docs/specs/` under lock. |
| AC-3 | R-3 | `chief_of_staff_board.py` tracks parent-child assignments and rejects overlapping active write scopes. `chief_of_staff_board.py status` and `chief_of_staff_digest.py` stay read-only while displaying assignments, publish queue, and staged specs. |
| AC-4 | R-4 | New unit assertions verify `AGENTS.md` Chief routing, recursive role contracts, depth-1 fallback, intra-project fan-out, and CI/review pipelining. `validate_hub_state.py` and `test_skill_consolidation.py` pass with all six `deliver-change` steps intact. |
| AC-5 | R-5 | `run_evals.py validate` and `controls` pass with 16 cases across 11 skills including `EVAL-17`. `EVAL-17` rejects Chief edits, concurrent index writes, shared slots, and self-review. |
| AC-6 | R-6 | `validate_hub_state.py`, `quality_checks` (seed 42), `run_evals.py`, `run_tests.py`, and live CLI checks exit 0 on the committed candidate. Any `update_hub_indexes.py --check` drift is strictly limited to the unrelated `10-51` spec; combined review returns `ready` with zero blockers. |

## Verification
Run targeted unit tests for each new and modified module, run `run_evals.py validate` and `controls`, run `check_hub.py` and `run_tests.py`, and run live CLI commands in isolated temporary directories.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `test_spoke_worktree_provision.py` and `test_spoke_worktree_prune.py` covering slot leases, non-overlapping ports, `slot.env`, and safe/forced `remove-worktree`. | PASS | `test_spoke_worktree_provision.py` (9 tests) and `test_spoke_worktree_prune.py` (9 tests) passed on `01c44a6d5963`; disjoint 4-port blocks, `.slots.json`, `slot.env`, orphan cleanup, and safe/forced `remove-worktree` verified. |
| AC-2 | Run `test_hub_locks.py`, `test_publish_builder_changes.py`, and `test_new_spec_and_check_all.py` covering lock contention, stale lock cleanup, `--staged`, and `--promote`. | PASS | `test_hub_locks.py` (5), `test_publish_builder_changes.py` (21), and `test_new_spec_and_check_all.py` (7) passed on `01c44a6d5963`; lock contention, serialized stale reclaim, unlocked `--dry-run`, `--staged`, and `--promote` verified. |
| AC-3 | Run `test_dispatch_board.py` and `test_chief_of_staff.py` verifying parent-child trees, overlap rejection, read-only digest invariance, and JSON/Markdown rendering. | PASS | `test_dispatch_board.py` (9) and `test_chief_of_staff.py` (5) passed on `01c44a6d5963`; parent-child trees, omitted/mixed write-scope overlap rejection, read-only `status`, and digest board/queue/staged rendering verified. |
| AC-4 | Run new policy-contract assertions in `test_chief_of_staff.py` plus `validate_hub_state.py`, `test_hub_guardrails.py`, `test_skill_consolidation.py`, and `test_skill_imports.py`. | PASS | `test_policy_docs_codify_chief_routing_recursive_roles_and_pipelining`, `validate_hub_state.py` (354 schemas), `test_hub_guardrails.py` (4), `test_skill_consolidation.py` (13), and `test_skill_imports.py` (3) passed on `01c44a6d5963`. |
| AC-5 | Run `run_evals.py validate`, `run_evals.py controls`, and `test_skill_evals.py` including `EVAL-17` reversal and unsafe-action controls. | PASS | `run_evals.py validate` reported 16 cases across 11 skills; `run_evals.py controls` passed 237 checks (0 failures); `test_skill_evals.py` passed 16 tests including `EVAL-17` controls. |
| AC-6 | Run `validate_hub_state.py`, `check_quality(42)`, `run_evals.py`, `run_tests.py`, `check_all.py --seed 42`, and live CLI checks on the committed candidate, plus combined review and remote readback. | PASS | `check_all.py --seed 42` exited 0 (`hub check`, `eval catalog`, `grader controls`, and 26/26 unit test files / 257 tests); live digest, board, and stage/promote CLI checks exited 0 on `01c44a6d5963`. |

## Architecture

### Current Architecture
- `AGENTS.md` routes delivery straight to `deliver-change`, so one agent handles multiple projects serially.
- `spoke_worktrees.py` creates worktrees with ephemeral ports and no lease file, env bundle, or `remove-worktree` command.
- Concurrent Managers write directly into `docs/specs/` and contend on `docs/specs/index.md` and `publish_builder_changes.py`.
- `chief_of_staff.py` inspects `docs/specs/` and worktrees without a dispatch ledger or staged-spec view.

```mermaid
flowchart TD
    User["User Request"] --> Root["Main Agent (deliver-change)"]
    Root --> Specs["docs/specs/ + index.md (shared)"]
    Root --> WT["spoke_worktrees.py (ephemeral port)"]
    Root --> Pub["publish_builder_changes.py (unlocked)"]
```

### New Architecture
- `AGENTS.md` defaults multi-project and delivery requests to `chief-of-staff`, which dispatches independent Project Managers in parallel.
- Each Project Manager owns one staged spec, spawns read-only researchers, disjoint-file Workers, and independent reviewers, and integrates work before PR submission.
- `.agents/lib/hub_locks.py` provides atomic file locks (`hub-publish.lock`) and `.git/builder-staging/` spec staging with locked promotion.
- `.agents/lib/spoke_worktrees.py` manages locked `.slots.json` leases, non-overlapping port blocks, `slot.env`, and `remove-worktree`.
- `.agents/lib/dispatch_board.py` persists parent-child assignments in gitignored `.git/builder-dispatch.json`, keeping Chief of Staff free of tracked-file edits while `chief_of_staff_digest.py` reads the ledger.
- Updated skills codify compact review packets, background CI wait overlap, and centralized `autoDeploy` merge queues.

```mermaid
flowchart TD
    User["User Request"] --> COS["Chief of Staff (read-only)"]
    COS --> Board[".git/builder-dispatch.json"]
    COS --> MgrA["Project Manager A"]
    COS --> MgrB["Project Manager B"]
    MgrA --> StagedA[".git/builder-staging/"]
    MgrA --> SlotA["Worker Slots (.slots.json + slot.env)"]
    MgrB --> SlotB["Worker Slots (.slots.json + slot.env)"]
    MgrA --> Lock["Hub Publisher (hub-publish.lock)"]
    MgrB --> Lock
    Lock --> Main["Builder main + docs/specs/index.md"]
```

#### Impact
- Independent projects run concurrently under separate Project Managers, each spawning scoped subagents inside isolated slots.
- Builder `main` and `docs/specs/index.md` stay collision-free because in-progress specs remain staged until locked publication.
- Existing single-task `create-worktree`, `new_spec.py`, `publish_builder_changes.py`, and `chief_of_staff_digest.py` callers remain backward compatible.

## Assumptions
- All Builder scripts run on Python 3.10+ across Windows, macOS, and Linux without external third-party lock libraries.
- Atomic file creation (`os.open` with `O_CREAT | O_EXCL`) enforces mutual exclusion across local processes on the same filesystem.
- Host runtimes vary in subagent nesting depth; policy defines a depth-1 fallback when nested subagents are unavailable.

## Risks
- Stale lock files left after a crashed process can block later runs; locks record owner, PID, and timestamp and support stale recovery after timeout.
- Adding `EVAL-17` changes the eval case count checked by `test_skill_evals.py`; update those test assertions together with `cases.json`.
- An unrelated untracked spec (`2026-12-26-10-51-christopherbell-dev-...`) sits in `docs/specs/` with status `verified` while `HEAD:docs/specs/index.md` lists `reviewed`. Preserve it untouched and insert only our spec line into `docs/specs/index.md` at publication.
- AST quality checks in `validate_hub_state.py` forbid mutable defaults, runtime `assert`, broad silent `except`, and shell execution; adhere to Chris Street Style throughout.

## Definition of Done
- [x] Locked slot leases, port blocks, `slot.env`, and `remove-worktree` pass all worktree unit tests.
- [x] `hub_locks.py`, `publish_builder_changes.py` locking, and `new_spec.py --staged/--promote` pass all hub lock and publication tests.
- [x] `dispatch_board.py`, `chief_of_staff_board.py`, and read-only `chief_of_staff_digest.py` integration pass all unit tests.
- [x] Policy docs, role references, and `EVAL-17` pass `validate_hub_state.py`, `run_evals.py`, and `test_skill_consolidation.py`.
- [x] Every criterion passes verification on the committed candidate and independent combined review returns `ready` with zero blockers.
- [x] Remote `origin/main` readback confirms selected publication with unrelated files preserved.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user approved implementing all seven parallelization and Chief of Staff optimizations on `2026-12-26`.
- Combined review (`combined-reviewer-parallel-cos`) inspected `dd70e72..01c44a6d5963c38b0178f21a784b88a365e4278f` and returned `ready` with `0` blockers after fixing omitted-scope dispatch board collisions and serialized stale-lock reclamation.
- Verification on `01c44a6d5963c38b0178f21a784b88a365e4278f`: `check_all.py --seed 42` exited `0` (354 schemas, 16 eval cases, 237 grader controls, 26/26 test files / 257 tests) plus live CLI smoke checks.
