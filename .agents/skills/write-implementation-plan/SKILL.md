---
name: write-implementation-plan
description: Create, update, review or validate a Builder implementation plan. Define the problem, requirements and task instructions. Record verification, decisions and the outcome.
---

# Write Implementation Plan

Fast-track work uses the inline scope in deliver-change. For full-loop work keep one plan for each change that needs a plan under AGENTS.md. Reuse an existing plan when its goals cover the request. Use the [Simplified Technical English skill](../write-simplified-technical-english/SKILL.md) for plans and reviews.

## Write a new plan

Start with one descriptive H1. Name the result, for example, `# Preserve Unicode in published report comparisons`. Use each of the following H2 headings once. The names and spaces matter.

| Heading | What to write |
|---|---|
| Status of Change | Write one bare status value. Choose `draft`, `ready-for-review`, `ready-for-execution`, `in-progress`, `blocked` or `complete`. |
| Overview | In one or two sentences, state who needs the change and what they will be able to do. |
| Problem | Describe the current behavior, the conditions that cause it and its effect. Cite the observation that supports it. |
| Goals | List the intended outcomes. Link each goal to its requirement IDs. |
| Non Goals | Name nearby work that the request excludes. Give the reason for each exclusion. |
| Requirements | Assign consecutive IDs from `AC-1`. For each ID, state an observable condition for acceptance. Include the authorized delivery boundary. |
| Design | Describe how the proposed change meets the requirements. Identify the affected components, their interactions and failure behavior. |
| Decisions | Record each material choice, its reason and the alternatives considered. Identify the source of a scope decision. |
| Open Questions | For each unresolved question, name who can answer it and which task depends on the answer. Write `None.` when all are resolved. |
| Verification | For each requirement ID, name the check, input and expected result. Include native checks and applicable local runtime proof. |
| Implementation Notes | Start with `No entries yet.` Append dated entries for discoveries, deviations and corrections. Each entry needs Change, Reason and Impact. |
| References | Link the request, relevant records and inspected sources. Identify the revision when the source can change. |
| Tasks Instructions | Write ordered `### Task N - Title` entries. For each task, give executable steps, the inspected targets and the check that proves completion. |
| Branch | Identify the repository, working branch and inspected base revision. |
| Assumptions | Name conditions the design relies on. State how to check each assumption that could change the plan. |
| Expected Changes | Identify each file or area and the change the reviewer should expect there. |
| Rollback or Recovery | Give the steps to restore service or complete interrupted work. Include data handling and the check that confirms recovery. |
| Risks | For each credible failure, describe the consequence and how to detect or reduce it. |
| Outcome | Start with `Pending.` At closure, record the actual result and evidence for every requirement ID. Identify any remaining work. |
| Project | Write one registered project slug from `spokes.json`, or `builder` for hub work. New records require an active project. |
| Plan Format | Write the bare value `task-contract-v3`. Preserve the original format when you update an older plan. |

Inspect the targets and validate the draft. At the [independent plan review step](../deliver-change/SKILL.md#3-independent-plan-review), send it to a reviewer who did not write it. Correct blockers and repeat review until the reviewer reports `ready` with zero blockers on the current plan. Then mark it `ready-for-execution` and publish it. For delivery, [confirm scope](../deliver-change/SKILL.md#5-confirm-scope) and continue authorized development automatically. For application changes, plan to run the local candidate and publish its test report before the PR, including a draft PR.

## Choose the mode

- **Plan.** Follow the [authoring and save instructions](references/plan.md). Use the [completed example](references/example.md) to see how requirements connect to tasks, checks and evidence.
- **Update.** Follow the [update instructions](references/update.md) when work starts, evidence changes the plan, or the work ends. Link the plan from dated session memory.
- **Review.** Apply the [readiness criteria](references/review.md). Return findings for the requested revision.
- **Validate.** Run the [structural checks](references/validation.md) for the plan's format.

Review and validation requests authorize inspection. A planning-only request ends at the published plan. Use the [phase finalizer](../publish-builder-changes/references/phase-finalization.md) for the applicable publication checkpoint.
