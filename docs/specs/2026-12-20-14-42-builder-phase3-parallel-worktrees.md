# Spec: Phase 3 — Enable parallel spoke workers via isolated linked worktrees

- **Status:** `complete`
- **Project:** `builder`
- **Approval:** `spec-reviewer-phase3` (`8fc1ed9a65302c560328c789b885ff04d3ba4025987a38c38ed7d02dbc8db1b9`)
- **Revision:** `e225e92b0ebe86c6b65450976a1293e4ba74de05`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/builder.git`
- **Implementation Plan:** Local working checklist (`scratch/phase3-plan.md`)
- **Proof Mode:** `native` — Builder worktree provisioning helpers, CLI commands, policy docs, and unit tests have no standalone runtime server.

## Problem / Motivation
Builder currently serializes all work inside a single primary checkout, preventing parallel agents from implementing and verifying independent spoke changes concurrently.

- `AGENTS.md` mandates working one change at a time in the primary checkout.
- `spoke_worktrees.py` can prune stale worktrees, but has no helper to provision isolated worker worktrees with dedicated branches, ports, and scratch folders.
- `manage_spoke_repositories.py` exposes `prune-worktrees` without `create-worktree` or `list-worktrees`.

## Goals
- Add safe linked-worktree provisioning and listing in `.agents/lib/spoke_worktrees.py` with OS-allocated free loopback ports and isolated scratch directories (`R-1`).
- Expose `create-worktree` and `list-worktrees` modes in `manage_spoke_repositories.py` (`R-2`).
- Update `AGENTS.md` and `deliver-change/references/coordination.md` to allow parallel spoke workers in isolated worktrees while keeping Builder `main` single-writer (`R-3`).
- Cover provisioning, collision guards, port allocation, and CLI modes in `.agents/tests/test_spoke_worktree_provision.py` and publish to `main` (`R-4`).

## Non-Goals
- Running parallel writers directly on Builder `main` (Builder publication remains serialized from the primary Builder checkout).
- Chief of Staff triage and daily digests (Phase 4) or delivery telemetry (Phase 5).
- Modifying spoke repositories.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `WorkerSlot`, `allocate_free_port`, `create_worker_worktree`, and `list_worker_worktrees` to `.agents/lib/spoke_worktrees.py` with primary-checkout, slug, and collision guards. |
| R-2 | Add `create-worktree` and `list-worktrees` modes to `manage_spoke_repositories.py`, emitting structured JSON for provisioned slots. |
| R-3 | Update `AGENTS.md` and `deliver-change/references/coordination.md` to document parallel spoke worktrees and preserve single-writer Builder publication. |
| R-4 | Add unit tests in `.agents/tests/test_spoke_worktree_provision.py`, verify `check_hub.py` and `run_tests.py` pass, and publish to `main`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `create_worker_worktree` creates a worktree under `<checkout>-worktrees/<worker>`, creates its branch, allocates a free port, and creates a scratch folder. It rejects invalid slugs, collisions, or linked roots. |
| AC-2 | R-2 | `manage_spoke_repositories.py create-worktree` outputs valid JSON (`name`, `path`, `branch`, `base_ref`, `port`, `scratch_dir`) and `list-worktrees` lists active owned worktrees. |
| AC-3 | R-3 | `AGENTS.md` and `deliver-change/references/coordination.md` document parallel spoke worktrees while preserving single-writer Builder publication on `main`. |
| AC-4 | R-4 | `test_spoke_worktree_provision.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors. |

## Verification
Run targeted unit tests in `test_spoke_worktree_provision.py`, run `test_spoke_worktree_prune.py` to confirm zero regressions, run `check_hub.py`, and run the full Builder test suite.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Test `create_worker_worktree`, `list_worker_worktrees`, `allocate_free_port`, invalid slugs, duplicate branch/path collisions, and linked-worktree rejection in `test_spoke_worktree_provision.py`. | PASS | `test_spoke_worktree_provision.py` verified isolated slot creation, free port allocation, listing, and rejection of invalid slugs, collisions, and linked roots. |
| AC-2 | Invoke `manage_spoke_repositories.py create-worktree` and `list-worktrees` against a temporary spoke fixture and verify JSON output and exit codes. | PASS | `test_cli_create_worktree_and_list_worktrees` verified exit 0, JSON slot output (`name`, `path`, `branch`, `base_ref`, `port`, `scratch_dir`), and `list-worktrees`. |
| AC-3 | Inspect `AGENTS.md` and `deliver-change/references/coordination.md` and verify `check_hub.py` link and policy checks pass. | PASS | `AGENTS.md` and `coordination.md` document parallel spoke worktrees and single-writer Builder `main`; `check_hub.py` and `test_skill_consolidation.py` passed. |
| AC-4 | Run `check_hub.py check --root . --seed 42` and `python .agents/run_tests.py` against the committed candidate. | PASS | `check_hub.py --seed 42` checked 557 schemas with zero errors; `run_tests.py` passed 23 of 23 files (252 tests in 30s). |

## Architecture

### Current Architecture
- `spoke_worktrees.py` inspects and prunes stale linked worktrees inside `<checkout>-worktrees`.
- `manage_spoke_repositories.py` supports `inspect`, `snapshot`, `list`, `register`, `locate`, `clone`, and `prune-worktrees`.
- `AGENTS.md` serializes all work to one change at a time in the primary checkout.

```mermaid
flowchart TD
    Policy["AGENTS.md (single-threaded primary checkout)"] --> CLI["manage_spoke_repositories.py"]
    CLI --> Prune["spoke_worktrees.py (prune only)"]
    Prune --> WT["<checkout>-worktrees/"]
```

### New Architecture
- `spoke_worktrees.py` provisions isolated `WorkerSlot` worktrees under `<checkout>-worktrees/<worker>` with dedicated branches, OS-allocated loopback ports, and per-worker scratch directories.
- `manage_spoke_repositories.py` exposes `create-worktree` (JSON slot output) and `list-worktrees` alongside `prune-worktrees`.
- `AGENTS.md` and `coordination.md` permit concurrent spoke workers in isolated worktrees while keeping Builder `main` single-writer.

```mermaid
flowchart TD
    Policy["AGENTS.md & coordination.md (parallel spoke worktrees, single-writer Builder main)"] --> CLI["manage_spoke_repositories.py"]
    CLI --> Create["create-worktree -> JSON WorkerSlot"]
    CLI --> List["list-worktrees"]
    CLI --> Prune["prune-worktrees"]
    Create --> Lib["spoke_worktrees.py"]
    List --> Lib
    Prune --> Lib
    Lib --> WT["<checkout>-worktrees/<worker> + .scratch/<worker> + free port"]
```

#### Impact
- Multiple workers can implement and verify independent spoke changes in parallel without colliding on files, branches, logs, or localhost ports.
- Existing `prune-worktrees` automatically recognizes and cleans up merged worker worktrees because they live under `<checkout>-worktrees`.
- Builder `main` stays protected by its single-writer primary-checkout guard.

## Assumptions
- Spoke repositories are cloned locally and have `origin/<default_branch>` or `<default_branch>` available.
- OS loopback port allocation (`127.0.0.1:0`) is available on Windows, macOS, and Linux.

## Risks
- A race window exists between releasing the ephemeral socket in `allocate_free_port` and starting the app; workers still verify port availability at startup per `verify-local-app`.
- Invalid worker names containing path separators (`..`, `/`, `\`) escape `<checkout>-worktrees` if unchecked; strict slug validation (`^[a-z0-9][a-z0-9-]{0,47}$`) blocks traversal.

## Definition of Done
- [x] `.agents/lib/spoke_worktrees.py` implements `WorkerSlot`, `allocate_free_port`, `create_worker_worktree`, and `list_worker_worktrees`.
- [x] `manage_spoke_repositories.py` supports `create-worktree` and `list-worktrees`.
- [x] `AGENTS.md` and `deliver-change/references/coordination.md` document parallel spoke worktrees and single-writer Builder publication.
- [x] `.agents/tests/test_spoke_worktree_provision.py`, `check_hub.py check --root . --seed 42`, and `python .agents/run_tests.py` pass with zero errors.
- [x] Independent combined reviewer returns `ready` with zero blockers and remote `origin/main` readback confirms publication.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user authorized proceeding to Phase 3 (parallel workers via linked worktrees) on 2026-12-20.
- Combined reviewer `combined-reviewer-phase3` found `e225e92b0ebe86c6b65450976a1293e4ba74de05` ready with zero blockers.
- Non-blocking notes: clean up `.scratch/<worker>` during `remove_worktree` and refresh module docstrings in a future touch.
