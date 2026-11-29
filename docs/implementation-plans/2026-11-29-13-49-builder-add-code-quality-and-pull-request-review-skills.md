# Add code quality and pull request review skills

## Document Status
complete

## Objective

> [!IMPORTANT]
> Give reviewers a shared code quality procedure and a pull request procedure that uses it.

## Background

The user requested two linked skills. Builder already has code review rules, a helper for GitHub discussions, and a technical writing skill.

## Goals

- Use the current Cursor guidance to review maintainability (AC-1).
- Review a specific PR revision and write clear comments (AC-2).
- Make both skills available in Builder (AC-3).

## Non-Goals

| Exclusion | Reason |
|---|---|
| Review or modify a live PR | The request creates skills. |
| Change the delivery or merge gates | The request adds review procedures. |

## Acceptance Criteria

| ID | Done when |
|---|---|
| AC-1 | A code quality review reads the supplied upstream reference and ties each finding to code, impact and a correction. |
| AC-2 | A PR review applies the code quality skill and the writing skill. Comments identify the reviewed change and distinguish evidence from an unverified concern. |
| AC-3 | Both skills have working links and metadata. Builder publishes the verified change to main. |

## Inputs

- **Request:** Reference the [Cursor review skill](https://github.com/cursor/plugins/blob/main/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md).
- **Inspection:** Read the skill inventory, delivery routes, code review mode, writing skill, discussion helper and discovery tests at `76c0fe9`.

## Branch

Builder `main` at `76c0fe9`.

## Assumptions

- Use a live reference as Builder does for the upstream writing skill.
- A review request authorizes reporting findings to the user. Follow existing authorization for external comments.

## Open Questions

None.

## Design

Use one skill for code quality and one for PR context, evidence and comments. The PR skill calls the quality skill. The quality skill uses the review mode of the existing code-style skill.

| Alternative | Reason for the choice |
|---|---|
| Copy the upstream rules into both skills | A live reference lets both reviews use the current rules. |

## Expected Changes

| File or area | Change |
|---|---|
| `.agents/skills/review-code-quality/` | Add the quality procedure and Codex metadata. |
| `.agents/skills/review-pull-request/` | Add the PR procedure and Codex metadata. |
| Delivery skill and README | Route explicit review requests and list both skills. |
| `.agents/tests/test_skill_consolidation.py` | Check discovery, writing dependencies and the PR-to-quality link. |

## Task Breakdown

### Task 1 - Create and connect the review skills

Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| **Dependencies** | Create the quality skill before the PR skill. |
| **Files** | The two new skill folders, deliver-change/SKILL.md, README.md and test_skill_consolidation.py. |
| **Symbols** | Skill descriptions, Codex invocation metadata, the review-only route and SkillDiscoveryTests. |
| **Inspection** | Read the current entrypoints and the skill discovery tests on Builder main. |
| **Behavior** | An author can request either review. A PR review uses the same quality procedure as a standalone review. |
| **Invariants** | Retain the existing review mode, trusted comment rules, review scope and authorization for external actions. |
| **Boundary/API** | Existing callers and delivery gates continue to work. Use repository-relative links between skills. |
| **Effects and failures** | An unreachable upstream source or incomplete PR diff must produce an explicit coverage limit. |
| **Tests and evidence** | Exercise an actionable finding, an unsupported claim, a clean change and a changed PR head. |
| **Verification** | Validate both skills, resolve their links, review sample comments and run the Builder tests. |

## Test Plan

**Runtime proof not applicable:** Builder loads Markdown instructions and metadata. The change adds no application or review service.

| AC | Check |
|---|---|
| AC-1 | Fetch the actual upstream file. Check the review against a small code change and its callers. |
| AC-2 | Walk through PR evidence, review comments and a head update. Verify both dependencies and the read-only default. |
| AC-3 | Validate the skill metadata and hub. Run `python .agents/run_tests.py`. Confirm the remote commit. |

## Rollback or Recovery

Revert the implementation commit to remove the two skills and their routes together.

## Risks

| Risk | Mitigation |
|---|---|
| A style preference becomes a blocking comment. | Require a concrete consequence and consider any documented design constraint. |
| A comment refers to a different revision. | Check the PR head and changed line before reporting or posting. |

## Implementation Log

### 2026-11-29 - Clarify review submission after a revision change

- **Change:** Clarified what the reviewer returns when a PR changes and the new revision is unavailable. The reviewer gives the user the last reviewed commit and waits to submit a GitHub review.
- **Reason:** In a simulated PR, an independent reviewer found a lost retry at the first head and correctly discarded that comment after a later fix. The exercise exposed ambiguity about submitting an older draft.
- **Impact:** The PR skill now states the required action for a stale review. A separate quality exercise identified duplicated parsing and accepted a generated file that had to remain in one piece.

### 2026-11-29 - Check KISS and SOLID in each code quality review

- **Change:** Added a KISS check and a review question for each SOLID principle. Updated the skill description. Reviewers must tie a proposed abstraction to a real use and describe the cost it removes.
- **Reason:** The user asked for explicit checks in the shared code quality skill. The existing PR workflow calls that skill for code changes.
- **Impact:** The skill validator and all 11 discovery tests passed. Review confirmed that the KISS check preserves failure behavior and the substitution check covers rejected valid inputs and weaker result guarantees. This change affects instructions and metadata only.

## Outcome

> [!TIP]
> Both review skills are available on Builder main.

| AC | Result | Evidence |
|---|---|---|
| AC-1 | ✅ Met | The [quality skill](../../.agents/skills/review-code-quality/SKILL.md) links to the current Cursor source. In a simulated review it identified a duplicated parsing rule and accounted for the constraint on a generated file. |
| AC-2 | ✅ Met | The [PR skill](../../.agents/skills/review-pull-request/SKILL.md) uses both required skills. An independent simulated review identified a lost retry, discarded the stale finding after a fix, and reported a gap in test evidence. |
| AC-3 | ✅ Met | Both skill validators, all 179 Builder tests, and the hub check passed. Builder published [0bed01f](https://github.com/azurras/builder/commit/0bed01f37f2a60b479fa580e63bde9debf508338). |

## Project
builder

## Plan Format
task-contract-v2
