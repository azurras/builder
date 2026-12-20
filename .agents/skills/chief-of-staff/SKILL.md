---
name: chief-of-staff
description: Read-only macro coordinator for Builder. Triage active specs, spokes, and worktrees, compile daily digests, and dispatch Manager and Worker briefs without editing code.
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
4. **Prioritize the queue:**
   Address specs in order: `blocked` -> `verified` (ready for combined review/publication) -> `reviewed` (ready for implementation) -> `draft` (ready for spec review).
5. **Dispatch Manager briefs:**
   Use [checkout ownership](../deliver-change/references/coordination.md#parallel-spoke-worktrees). Send the Manager a brief for each independent task. The Manager alone provisions concurrent spoke slots via `manage_spoke_repositories.py create-worktree --spoke <slug> --worker <worker-slug>` and serializes all Builder `main` publications through one Manager at a time.
