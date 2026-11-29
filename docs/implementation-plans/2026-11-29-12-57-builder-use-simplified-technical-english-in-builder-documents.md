# Use Simplified Technical English in Builder documents

## Document Status
complete

## Objective

> [!IMPORTANT]
> Give Builder authors one writing skill for clear technical instructions and accurate reports.

## Background

The user asked for a shared skill and named plans and test reports as examples. Builder also writes session records, handoffs, review findings and pull request descriptions.

## Goals

- Give authors practical rules for drafting and revising technical prose (AC-1).
- Apply the rules at each writing step (AC-2).
- Publish the skill and its instructions in Builder (AC-3).

## Non-Goals

| Exclusion | Reason |
|---|---|
| Rewrite historical documents | The request changes how authors write new text. |
| Certify documents against ASD-STE100 | This project needs writing guidance. Formal assessment requires the applicable specification and vocabulary. |

## Acceptance Criteria

| ID | Done when |
|---|---|
| AC-1 | Authors can use the skill to write a conditional instruction and describe a test result while retaining the original meaning and evidence. |
| AC-2 | Each Builder skill that writes technical prose directs the author to the shared skill at the writing step. |
| AC-3 | The README lists the skill, Builder checks pass, and the files reach Builder main. |

## Inputs

- **Request:** Use the [example skill](https://github.com/danyuchn/asd-ste100-skill) as a reference.
- **Inspection:** Read the eight skill entrypoints, the README skill list, the document formats, and the closure and handoff instructions at `bc061d8`.

## Branch

Builder primary checkout, `main` at `bc061d8`.

## Assumptions

- Builder owns the shared skill set. Spokes use the same skills through Builder.

## Open Questions

None.

## Design

Use one Builder skill to read the upstream writing rules at the start of each writing task. Link to the Builder skill when a workflow writes prose. Keep template and evidence rules with the skill that owns each document.

| Alternative | Reason for the choice |
|---|---|
| Copy writing rules into each skill | Separate copies would make it harder to keep the rules consistent. |
| Install the example repository | Builder needs instructions that work locally with its own records. |

## Expected Changes

| File or area | Change |
|---|---|
| `.agents/skills/write-simplified-technical-english/` | Add the skill and its Codex metadata. |
| Plan, report and session-memory skills | Apply the writing skill to new and revised prose. |
| Delivery, local verification, spoke publication and code review skills | Apply the skill to handoffs, closure notes, verification summaries, PR bodies, briefs and findings. |
| AGENTS.md and README.md | Set the shared document rule and list the skill. |
| `.agents/tests/test_skill_consolidation.py` | Update the skill inventory and check the links from the seven document writers. |

## Task Breakdown

### Task 1 - Add the writing skill and connect the document writers

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | None. |
| **Files** | Add the new skill beside the existing writing skills. Update the seven entrypoints listed above, AGENTS.md and README.md. |
| **Symbols** | Skill frontmatter, Codex interface fields, document writing instructions and README skill list. |
| **Inspection** | Checked the README inventory, adjacent skill metadata and the writing steps in the entrypoints on Builder main. |
| **Behavior** | An author can find the writing skill directly or through a document workflow. |
| **Invariants** | Keep required headings, machine values, commands, sanitized evidence and the strength of requirements. |
| **Boundary/API** | Existing save, validate and publish commands keep their interfaces. |
| **Effects and failures** | A broken link could hide the skill. Check each link from its source file. |
| **Tests and evidence** | Exercise the instructions with a conditional procedure and a test result that includes an untested case. |
| **Verification** | Run the skill validator, Builder tests, the hub check and a review of the writing routes. |

## Test Plan

**Runtime proof not applicable:** The change adds writing instructions and skill metadata. Builder has no application to start for this change.

| AC | Check |
|---|---|
| AC-1 | Review sample rewrites for the actor, condition, requirement, result and limits of the evidence. Validate the skill metadata. |
| AC-2 | Read each author's instructions and resolve its relative link. Review the scope of the hub publisher, which validates and publishes existing documents. |
| AC-3 | Run `python .agents/run_tests.py`, check the hub and verify the change commit on the remote main branch. |

## Rollback or Recovery

Revert the change commit to remove the new skill and its callers together.

## Risks

| Risk | Mitigation |
|---|---|
| A rewrite changes the strength of a requirement or the meaning of a result. | Compare the rewrite with the source requirements and evidence. |

## Implementation Log

### 2026-11-29 - Register the skill in discovery tests

- **Change:** Added the ninth skill to the discovery test and enabled automatic selection in its metadata. Added a test for the seven links.
- **Reason:** The first full run failed two checks. The suite requires an exact inventory and an explicit selection policy.
- **Impact:** Task 1 now includes the discovery tests. The link test detects a removed link even when every remaining link resolves.

### 2026-11-29 - Read the upstream writing skill for each new task

- **Change:** The user asked Builder to use the upstream GitHub skill and receive future revisions. Each new writing task now reads its default branch. The Builder skill supplies local document requirements and a fallback when GitHub is unavailable.
- **Reason:** The original summary omitted much of the upstream guidance. A live reference gives all seven document workflows the full writing rules without maintaining a copy.
- **Impact:** AC-1 now uses the upstream rules and worked examples. The three live links matched the files at upstream commit `d714e5364e16`. The skill validator and all 10 skill discovery tests passed.

## Outcome

> [!TIP]
> Builder now uses one writing skill across all seven workflows that write technical prose.

| AC | Result | Evidence |
|---|---|---|
| AC-1 | ✅ Met | The [Builder skill](../../.agents/skills/write-simplified-technical-english/SKILL.md) passed validation. Its links to the full upstream skill, rules and examples matched the default branch revision recorded in the log. |
| AC-2 | ✅ Met | Each of the seven entrypoints links to the shared skill. In a temporary copy, the regression test detected each removed link and passed after restoration. |
| AC-3 | ✅ Met | All 178 Builder tests passed. The hub check passed. Builder published the skill, metadata, caller instructions and README in [1cb2e18](https://github.com/azurras/builder/commit/1cb2e18415a779f8f3d3038dcb706181468cf009). |

## Project
builder

## Plan Format
task-contract-v2
