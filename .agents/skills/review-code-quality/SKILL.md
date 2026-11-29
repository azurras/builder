---
name: review-code-quality
description: Review a diff, commit range, or selected code for maintainability. Use for a code quality review of structure, state, abstractions, and opportunities to simplify a change.
---

# Review Code Quality

At the start of the review, read [Cursor's code quality review skill](https://github.com/cursor/plugins/blob/main/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md). The [raw Markdown](https://raw.githubusercontent.com/cursor/plugins/main/cursor-team-kit/skills/thermo-nuclear-code-quality-review/SKILL.md) follows the same branch. Apply its current review criteria to the requested code. If the source is unavailable, disclose that limit and continue with Builder's review procedure below.

## Examine the change

1. Identify the code under review. For committed changes, record the base and head. For a working tree, distinguish staged, unstaged and relevant new files.
2. Apply [Write Chris Street-Style Code in review mode](../write-chris-street-style-code/SKILL.md#review-mode). Read the changed definitions, their callers and their tests. Identify the behavior and failure handling that callers rely on.
3. Compare the old and new paths. Look for decisions that the change now requires several callers to make. Check which module already owns each decision.
4. Test a simpler design against actual uses. Which branch, state, or dependency could disappear? Would the alternative preserve return values, ordering, side effects and retries?
5. Check substantial file growth against the base. If a file grows from below 1,000 lines to above 1,000, look for a cohesive responsibility to extract. Assess the actual maintenance cost and any reason to keep the code together.
6. Check whether the tests distinguish the intended behavior from a plausible regression. Identify what the available evidence establishes.

## Report the findings

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for the findings. Lead with the most consequential issue. For each finding, give its severity, location, the affected behavior or maintenance cost, and a concrete correction. For a structural finding, explain what the proposed change would remove and which behavior it must preserve.

Use Builder's severity rules. A demonstrated contract violation is a blocker. A design that works but imposes a concrete maintenance cost warrants a warning. Consider the author's rationale before judging a trade-off. A line count or a preferred spelling alone cannot establish the impact.

If no actionable finding remains, say so. Name the revision or working-tree scope, the checks you examined, and any gaps. A review-only request ends with the findings.
