# Limit dev loop routing

## Status of Change

complete

## Overview

Let agents answer questions and handle limited requests directly. Keep the delivery workflow for changes.

## Problem

At 46f24da AGENTS.md, deliver-change frontmatter and the Codex prompt route every request through the dev loop. This adds work even for a simple question.

## Goals

- Remove mandatory routing from all three surfaces (AC-1).
- Preserve delivery and limited task boundaries (AC-2).

## Non Goals

Keep existing review and publication gates because the user removed the universal entry rule only.

## Requirements

| ID | Requirement |
|---|---|
| AC-1 | Questions, research, status checks and read-only inspection require no dev loop. No active discovery text requires the skill for every request. |
| AC-2 | Route implementation and delivery through the dev loop. Let limited tasks use the relevant procedure directly and stop at the requested boundary. Publish to Builder main. |

## Design

Change the shared instructions, skill discovery description and prompt. Keep the scope table for explicit use.

## Decisions

Use the full procedure for this shared routing change. Preserve the one canonical skill folder. The latest request supersedes older universal routing guidance.

## Open Questions

None.

## Verification

**Runtime proof not applicable:** Only instructions and skill metadata change. There is no executable change.

| ID | Check | Expected result |
|---|---|---|
| AC-1 | Search active guidance and read all three entrypoints. | Questions and research can proceed directly. No universal trigger remains. |
| AC-2 | Trace a fix and a review-only request. Run skill consolidation tests and hub validation. Compare remote files. | A fix enters delivery. Review stops at findings. Checks pass and remote content matches. |

## Implementation Notes

### 2026-12-19 - Confirm the routing boundary

- **Change:** Independent reviewer /root/plan found d70c459b ready with zero blockers.
- **Reason:** Three active surfaces contain the old rule.
- **Impact:** CLAUDE.md imports the shared policy and needs no separate edit.

### 2026-12-19 - Verify direct entry

- **Change:** Independent reviewers /root/implementation and /root/verification found b542b524 ready with zero blockers against 8777e3c.
- **Reason:** The policy, skill description and prompt now agree.
- **Impact:** Questions go directly to an answer. A review stops at findings. A fix enters delivery.

## References

- The requester removed the every-request rule on 2026-12-19.
- [Shared instructions](../../AGENTS.md) at 46f24da.

## Tasks Instructions

### Task 1 - Narrow the entry rule

1. Update the shared heading, discovery description, prompt and scope introduction.
2. Search active instructions and trace representative requests. Validate and publish.

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | AGENTS.md, .agents/skills/deliver-change/SKILL.md and .agents/skills/deliver-change/agents/openai.yaml. |
| **Symbols** | Change the entry rule, description, short_description and default_prompt. |
| **Inspection** | At 46f24da all three surfaces instruct agents to start every request with the skill. |
| **Behavior** | Answer directly unless the requested work needs a specific workflow. |
| **Invariants** | Keep scope limits and delivery gates. |
| **Boundary/API** | Change instruction discovery only. |
| **Effects and failures** | Inconsistent descriptions can reactivate the universal rule. Inspect all three together. |
| **Tests and evidence** | Search for the old wording and check the direct and delivery routes. |
| **Verification** | Run python .agents/run_tests.py skill_consolidation and the hub check. Verify AC-1 and AC-2 on remote main. |

## Branch

Builder main at 46f24da.

## Assumptions

CLAUDE.md imports AGENTS.md. Check that link before publication.

## Expected Changes

Three instruction and metadata files plus routine Builder records.

## Rollback or Recovery

Revert the scoped instruction change and rerun discovery tests. No data migration applies.

## Risks

A limited task could accidentally expand into delivery. Keep explicit stop conditions.

## Outcome

- AC-1 met. The active guidance search found no universal trigger. All three entrypoints allow limited work directly.
- AC-2 met. All 11 skill consolidation tests and hub validation passed. Remote main at 15c3e03 matched the reviewed files. Only instructions and metadata changed.

## Project

builder

## Plan Format

task-contract-v3
