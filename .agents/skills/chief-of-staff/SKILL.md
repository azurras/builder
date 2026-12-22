---
name: chief-of-staff
description: Coordinate Builder work without editing code. Triage specs, spokes and worktrees, compile daily digests and delegate independent work to subagents.
---

# Chief of Staff

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for digests and dispatch briefs.

## Role Boundary

The Chief of Staff **never writes or edits production code, tests, commits, or pull requests**. It coordinates macro priorities, removes collisions, compiles digests, and dispatches work down the hierarchy:

| Role | Owns | Never Does |
|---|---|---|
| **Chief of Staff** | Queue triage across `spokes.json` and `docs/specs/`, daily digests, GitHub comment triage (`triage_github_comments.py`), and Manager dispatch. | Never edits code, commits, pushes, or merges. |
| **Manager** (one per spec/spoke) | Spec v2 contract, independent spec review, worktree provisioning (`manage_spoke_repositories.py create-worktree`), Worker dispatch, combined review, and publication. | Never skips independent review or local verification. |
| **Worker** (ephemeral, scoped) | Implementing and verifying one bounded task inside its assigned isolated worktree (`path`, `branch`, `port`, `scratch_dir`). | Never modifies Builder `main` or another worker's checkout. |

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
5. **Choose assignments.** Stop after the digest for a status request. For delivery, assign one Manager per independent spec. Use available subagents for independent reviews and useful parallel work.

## When to delegate

| Situation | Assignment |
|---|---|
| One small change | Keep dependent steps with one Manager. Assign independent reviewers for the spec and for the implementation with its evidence. |
| Review only | Give separate read-only questions to investigators. They can inspect the same file. Collect both answers, reconcile differences and return findings without edits or publication. |
| Independent spoke changes | Managers can dispatch bounded Workers in parallel under [checkout ownership](../deliver-change/references/coordination.md#parallel-spoke-worktrees). Only Managers provision and clean up slots. |
| Shared files or dependencies | Split read-only investigations. Queue writes behind the current owner. Only one Manager at a time can write or publish from the primary Builder checkout. |
| No available subagent | Queue the assignment or let its authorized owner work sequentially. Report the capacity limit. Leave each required review open until an independent reviewer can perform it. |

## Dispatch and follow up

1. Send a [handoff](../deliver-change/references/coordination.md#handoff) through the host's subagent tool. Start a new agent or assign an available one. A written brief alone is not dispatch.
2. Track each accepted assignment locally by agent ID, owner, scope, dependencies and expected result. Wait for each return or record the failure. Keep unrelated work moving.
3. Before implementation or Worker dispatch, the Manager checks authority, scope and independent review of the current spec and checklist. Require a ready verdict with zero blockers.
4. Before showing a spec to the requester, have the Manager [publish only the reviewed spec and its index changes](../deliver-change/SKILL.md#2-independently-review-the-spec). Check the GitHub copy and share a link to that commit. Keep unfinished implementation commits local. Continue authorized delivery automatically.
5. The Manager [checks each return](../deliver-change/references/coordination.md#return) against the assigned commit and criteria. Reject stale evidence. Verify the integrated candidate and obtain independent combined review before delivery. Only the Manager publishes and confirms remote contents.
6. Report completed assignments, unresolved checks and the owner of each next action. Escalate decisions outside the request under [Builder instructions](../../../AGENTS.md#scope-and-autonomy).

## Failed assignments

Decide who can write to each shared file before the first assignment. If a Worker fails, confirm it stopped and preserve its partial work before inspecting the diff. Identify unfinished checks and return the remaining work to the Manager. Keep the slot reserved if the Worker could still be writing. Report any open review and wait for an independent verdict before publication.
