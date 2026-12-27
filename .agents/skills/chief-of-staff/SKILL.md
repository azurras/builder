---
name: chief-of-staff
description: Coordinate Builder work without editing code. Triage specs, spokes and worktrees, compile daily digests and delegate independent work to subagents.
---

# Chief of Staff

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for digests and dispatch briefs. See [roles and parallelism](references/roles-and-parallelism.md) for the full role matrix, tool boundaries, model tiers, depth-1 fallback, and compact return schema.

## Role Boundary

The Chief of Staff **never edits tracked files, production code, tests, commits, or pull requests**. It coordinates macro priorities, removes collisions, compiles digests, records local coordination metadata in gitignored `.git/builder-dispatch.json`, and dispatches work down the hierarchy:

| Role | Owns | Never Does |
|---|---|---|
| **Chief of Staff** | Queue triage across `spokes.json` and `docs/specs/`, daily digests, GitHub comment triage (`triage_github_comments.py`), local board tracking (`chief_of_staff_board.py`), Manager dispatch, and centralized `autoDeploy` merge queues. | Never edits tracked files, code, tests, commits, pushes, or merges directly. |
| **Project Manager** (one per spec or project) | Staged Spec v2 contract, parallel reconnaissance, independent spec review, worktree provisioning (`manage_spoke_repositories.py create-worktree`), Worker fan-out, parallel verification, combined review, and publication handoff. | Never skips independent review, shares worker slots, or pushes Builder concurrently. |
| **Worker** (ephemeral, scoped) | Implementing and verifying one bounded task inside disjoint owned files or an assigned isolated worktree (`path`, `branch`, `port`, `scratch_dir`). | Never modifies Builder `main` or another worker's checkout. |

## Procedure

1. **Generate the read-only digest:**
   ```bash
   python .agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py --root .
   ```
   Pass `--json` for structured automation or scheduled digests.
2. **Generate delivery telemetry (optional):**
   ```bash
   python .agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py --root .
   ```
   Pass `--json` to inspect completion rates, proof-mode distribution, eval coverage, and Git revert rates.
3. **Triage external GitHub discussions (when requested):**
   Run `.agents/skills/deliver-change/scripts/triage_github_comments.py` so only `azurras` directs scope, acceptance, review, or closure.
4. **Prioritize the queue.** Check the request and latest decisions first. Skip cancelled work. Inspect `blocked` items for dependencies, then `verified`, `reviewed` and `draft` specs. A status alone never authorizes work.
5. **Track assignments on the local board.** Record active managers, child tasks, and write scopes in gitignored `.git/builder-dispatch.json` using `.agents/skills/chief-of-staff/scripts/chief_of_staff_board.py`. Supported commands are `assign`, `update`, `complete`, `fail`, `clear-finished`, and `status`. The board blocks overlapping active write scopes while keeping tracked files untouched.
6. **Choose recursive assignments.** Stop after the digest for a status request. When two or more independent projects need delivery concurrently, spawn one Project Manager per project. Each Manager stages its spec in `.git/builder-staging/` and spawns its own Researchers, Workers, and Independent Reviewers. When the host restricts subagent nesting to depth 1, apply the [depth-1 fallback](references/roles-and-parallelism.md#host-nesting-depth-1-fallback).

## When to delegate

| Situation | Assignment |
|---|---|
| One small change | Keep dependent steps with one Manager. Assign independent reviewers for the spec and for the implementation with its evidence. |
| Review only | Give separate read-only questions to investigators. They can inspect the same file. Collect both answers, reconcile differences and return findings without edits or publication. |
| Two or more independent projects | Dispatch one Project Manager per project concurrently. Each Manager stages its spec with `new_spec.py --staged` and spawns isolated subagents. |
| Independent spoke changes | Managers dispatch bounded Workers in parallel under [checkout ownership](../deliver-change/references/coordination.md#parallel-spoke-worktrees). Only Managers provision and remove slots. |
| Shared files or dependencies | Split read-only investigations. Queue writes behind the current owner. Serialize `autoDeploy` merges with `wait_for_github.py queue` and Builder `main` publication under `hub-publish.lock`. |
| No available subagent | Queue the assignment or let its authorized owner work sequentially. Report the capacity limit. Leave each required review open until an independent reviewer can perform it. |

## Dispatch and follow up

1. Claim each non-overlapping assignment on `.agents/skills/chief-of-staff/scripts/chief_of_staff_board.py assign` and send a [handoff](../deliver-change/references/coordination.md#handoff) through the host's subagent tool. A written brief alone is not dispatch.
2. Track each accepted assignment by agent ID, parent ID, owner, scope, dependencies, and expected compact return (15 lines or fewer). Update the board with `update`, `complete`, or `fail` as results arrive. Attach a 10-minute watchdog timer (`DurationSeconds=600`, `TimerCondition="any"`) when waiting on active subagents or long tasks. When the timer fires, inspect subagent transcripts and task logs immediately to kill or recover hung commands. Keep unrelated work moving.
3. Before implementation or Worker dispatch, the Manager checks authority, scope, mechanical spec checks, and independent review of the current spec and checklist. Require a ready verdict with zero blockers. Managers and Workers must set `NotificationTimeoutSeconds` on commands (`120` for short validation or git helpers, `900` for full builds or verification) and check `$LASTEXITCODE` and non-empty captured paths before chaining commands in PowerShell.
4. Managers may run `preflight_spoke_pr.py` directly against `.git/builder-staging/<spec>.md` and defer promotion to the single post-merge Hub Publisher pass. Before showing a spec, promote any staged copy under `hub-publish.lock` and [publish only the reviewed spec and index](../deliver-change/SKILL.md#2-independently-review-the-spec). Check the GitHub copy and share a link to that commit. Keep unfinished implementation commits local. Continue authorized delivery automatically.
5. The Manager [checks each return](../deliver-change/references/coordination.md#return) against the assigned commit and criteria. Reject stale evidence. Verify the integrated candidate, obtain independent combined review, hand verified `autoDeploy` PRs to the centralized `wait_for_github.py queue`, and promote and publish Builder updates serially under `hub-publish.lock`. Use `python -B .agents/check_all.py --skip-tests` for record-only updates (`docs/specs/*`, `docs/verification-reports/*`, `index.md`). Require the full `python -B .agents/check_all.py` whenever `.agents/`, `AGENTS.md`, or `spokes.json` changes.
6. After readback and slot removal, mark the assignment `complete` on `chief_of_staff_board.py`. Report completed assignments, unresolved checks, and the owner of each next action. Escalate decisions outside the request under [Builder instructions](../../../AGENTS.md#scope-and-autonomy).

## Failed assignments

Decide who can write to each shared file before the first assignment. If a Worker fails, confirm it stopped and preserve its partial work before inspecting the diff. Record the failure on `chief_of_staff_board.py fail`, identify unfinished checks, and return the remaining work to the Manager. Keep the slot reserved if the Worker may still be writing. Report any open review and wait for an independent verdict before publication.
