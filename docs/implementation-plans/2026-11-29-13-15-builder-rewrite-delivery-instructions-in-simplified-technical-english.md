# Rewrite the delivery instructions in Simplified Technical English

## Document Status
complete

## Objective

> [!IMPORTANT]
> Give each delivery instruction a clear action and a condition for completion.

## Background

The user asked for a rewrite of the deliver-change skill. Some steps combine several actions and exceptions in one sentence.

## Goals

- Make the entrypoint and references easy to follow (AC-1).
- Preserve the delivery contract (AC-2).
- Publish the revised skill in Builder (AC-3).

## Non-Goals

| Exclusion | Reason |
|---|---|
| Change helper behavior or delivery policy | The request concerns the writing. |

## Acceptance Criteria

| ID | Done when |
|---|---|
| AC-1 | The entrypoint, three references and skill description use direct instructions and plain terms. |
| AC-2 | A reader can identify the same scope, commands, prerequisites, exceptions, evidence and stopping conditions. |
| AC-3 | Builder validates the skill and publishes the rewrite to main. |

## Inputs

- **Request:** Rewrite deliver-change with write-simplified-technical-english.
- **Inspection:** Read the entrypoint, references and metadata at `8bd50dd`. Read the [upstream writing rules](https://raw.githubusercontent.com/danyuchn/asd-ste100-skill/HEAD/SKILL.md).

## Branch

Builder `main` at `8bd50dd`.

## Assumptions

- The skill includes its three reference documents and its discovery text.

## Open Questions

None.

## Design

Keep the section headings and numbered delivery steps. Put conditions before actions. Use a list when order matters.

| Alternative | Reason |
|---|---|
| Rewrite only the entrypoint | A reader would still encounter long instructions in the references. |

## Expected Changes

| File or area | Change |
|---|---|
| `.agents/skills/deliver-change/SKILL.md` | Rewrite the scope table, fast track and delivery steps. |
| `references/closure.md`, `references/coordination.md`, `references/repository-inspection.md` | Rewrite each reference. Preserve commands and handoff labels. |
| `agents/openai.yaml` under deliver-change | Simplify the display text. |

## Task Breakdown

### Task 1 - Rewrite the skill and its references

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | The five files under deliver-change listed in Expected Changes. |
| **Symbols** | Delivery steps 1 through 7, Fast Track, issue closure, handoff and return, spoke commands, and Codex interface fields. |
| **Inspection** | Read the complete skill text and the document policy in AGENTS.md at the stated base. |
| **Behavior** | Readers follow the same workflow for full delivery, small changes and limited requests. |
| **Invariants** | Keep authorization limits, evidence requirements, command arguments and skill links. |
| **Boundary/API** | Keep the skill name, invocation policy, public commands and handoff labels. |
| **Effects and failures** | Edit documentation only. A missing condition could authorize an unintended action. |
| **Tests and evidence** | Compare the original and revised procedures. Check scope limits, merge, runtime proof, blocked work and worktree removal. |
| **Verification** | Check command and link preservation. Run the discovery tests, skill validator and hub check. |

## Test Plan

**Runtime proof not applicable:** The change edits skill prose and discovery text. It has no application to run.

| AC | Check |
|---|---|
| AC-1 | Review each passage against the writing rules. Check sentence length and action order. |
| AC-2 | Compare the new instructions with the original files. Check commands, section links and the decision made in each procedure. |
| AC-3 | Run the skill validator, `python .agents/run_tests.py skill_consolidation` and the hub check. Verify the remote commit. |

## Rollback or Recovery

Revert the rewrite commit to restore the original skill text.

## Risks

| Risk | Mitigation |
|---|---|
| A short sentence omits an exception. | Compare the old and new text at each decision. |

## Implementation Log

No entries yet.

## Outcome

> [!TIP]
> Builder published the rewritten skill and all three references.

| AC | Result | Evidence |
|---|---|---|
| AC-1 | ✅ Met | The [entrypoint](../../.agents/skills/deliver-change/SKILL.md) separates the actions and completion conditions for each step. The three references and skill description use the same writing guidance. |
| AC-2 | ✅ Met | Comparison with `8bd50dd` confirmed 17 command occurrences, the original section headings, flags and links, and all seven delivery steps. Review covered scope limits, runtime proof, merge, closure and worktree removal. |
| AC-3 | ✅ Met | All 10 discovery tests, the skill validator and the hub check passed. Builder published [2cecb11](https://github.com/azurras/builder/commit/2cecb11654a109d8b89bd1f4cd3183aa7475da2f) to main. |

## Project
builder

## Plan Format
task-contract-v2
