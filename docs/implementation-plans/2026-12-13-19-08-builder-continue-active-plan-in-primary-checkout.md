# Continue the active plan in the primary checkout

## Status of Change
complete

## Overview
The requester wants agents to finish authorized plan tasks in sequence without routine prompts or extra worktrees.

## Problem
The delivery skill resumes a plan but does not explicitly select the next unfinished task after delivery. Spoke publication directs agents to create linked checkouts for concurrent work. Those copies use disk space.

## Goals
Continue through authorized tasks (AC-1) and use one checkout safely (AC-2).

## Non Goals
Keep independent review, deployment authority and explicit stop conditions. Disk cleanup is a separate request.

## Requirements
- AC-1. Select the next unfinished in-scope task. Resolve routine failures and finish reviews, checks, merge and applicable deployment verification before advancing. Stop at the requested boundary or when authority is missing.
- AC-2. Work on one change at a time in the primary checkout. Preserve unrelated edits and avoid automatic worktree creation. Publish the guidance on Builder main.

## Design
Set the standing rule in AGENTS.md. Apply it to resume, implementation and completion in deliver-change and branch selection in publish-spoke-changes. Preserve per-change records and use feature branches in the primary checkout.

## Decisions
The requester accepted the proposed autonomy wording and prefers a single checkout. If unrelated work prevents safe progress, preserve it and resolve the conflict before switching branches.

## Open Questions
None.

## Verification
- AC-1. Trace a two-task request, an inspection request and an unavailable deployment. Check scope, order and recovery.
- AC-2. Trace a clean and a busy primary checkout. Search active guidance, run Builder tests and hub checks, then read back remote main.
- **Runtime proof not applicable:** The change affects guidance and skill prompts only. No application runs these files.

## Implementation Notes
### 2026-12-13 - Independent plan review

- **Change:** Reviewer review returned ready with zero blockers on a60fb492 against 00a233c.
- **Reason:** The requester wants authorized tasks to continue in sequence.
- **Impact:** Include switching back to the default branch before branch cleanup.

## References
User instruction in the Survive conversation on 2026-12-13. Inspected the authority table, delivery steps and spoke branch rules at 00a233c.

## Tasks Instructions
### Task 1 - Align delivery and spoke instructions
Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| Dependencies | Current authority gates and automatic scope check |
| Files | AGENTS.md, SKILL.md and agents/openai.yaml in each of deliver-change and publish-spoke-changes |
| Symbols | Scope and Autonomy, Resume, steps 6 and 11, Branch, default_prompt |
| Inspection | Step 6 offers a worktree and Branch instructs automatic creation |
| Behavior | Apply sequential continuation and keep work in the primary checkout |
| Invariants | Preserve user work, separate review gates, PR branches and limited requests |
| Boundary/API | Instructions and skill metadata only |
| Effects and failures | Resolve routine blockers safely. Stop for missing authority |
| Tests and evidence | Walk the routes in Verification and run native checks |
| Verification | Inspect diff, hub validation and remote main |

## Branch
Builder main at 00a233c.

## Assumptions
The active plan is bounded by the user request. Check explicit limits before choosing each task.

## Expected Changes
Five guidance files named in Task 1 plus delivery records.

## Rollback or Recovery
Revert only the guidance change and validate the hub again. No data changes.

## Risks
Confusing the primary checkout with the main branch could bypass PRs. Keep feature branches explicit.

### 2026-12-13 - Implementation review

- **Change:** Reviewer review cleared b7a90993 against e9a0e0b with zero blockers.
- **Reason:** The primary checkout must remain usable while preserving other work.
- **Impact:** A busy checkout waits. A clean spoke uses a feature branch and switches back before cleanup.

## Outcome
- AC-1 passed. A second authorized task resumes after closure. Inspection stops at its stated boundary. A deployment requiring new authority remains blocked. The scope check and independent reviews remain.
- AC-2 passed. Verified branch selection, safe switching and removal of automatic worktree creation from live guidance. All 189 tests and hub validation passed. Remote main confirmed [f0f4edc](https://github.com/azurras/builder/commit/f0f4edc5ecb50a7d0d8331f058fab87b11ee62aa).

## Project
builder

## Plan Format
task-contract-v3
