# Plan Mode

## What a Plan Is

A plan records one change from the request through its authorized completion. The implementer uses it to do the work. The reviewer uses it to compare the result with the requirements. Check existing plans and the small-change rule in AGENTS.md before you create a plan.

## Sections

Use the [section guide](../SKILL.md#write-a-new-plan) for every heading in a new plan. The [completed example](example.md) applies that guide to a real Builder change. It links to the published evidence.

Start with the problem you observed. For example, “On Windows, preflight reports a difference between two identical UTF-8 reports.” In Overview, describe the intended result in terms the user can recognize. In Goals, connect that result to its requirements.

Write each requirement as a condition that can pass or fail. For example, “AC-1. Given a committed report containing `✅ PASS`, the helper returns the exact text.” In Verification, specify the fixture, command and expected text. In Outcome, record the text you observed and link its evidence. Keep the same ID throughout the plan.

Use Design to describe how the components will work. Use Decisions to explain why you chose that design. For example, set the encoding in the shared Git helper because all report comparisons use that helper. Record the consequence of another option if it affected the choice.

Record an open question only after you check the available evidence. An implementer can usually locate a file by inspecting the repository. Conflicting product requirements can require a user decision. Identify the task that depends on that decision.

## Status of Change

| Status | When to use it |
|---|---|
| `draft` | You are still inspecting targets or defining the work. |
| `ready-for-review` | The draft contains enough detail for a reviewer to check the proposed work. |
| `ready-for-execution` | Validation passed. An independent reviewer reported zero blockers on this plan. Every decision needed to start the work has an answer. |
| `in-progress` | Authorized implementation has started. |
| `blocked` | An AGENTS.md gate or an unsuccessful recovery prevents further progress. Identify what must happen before work can resume. |
| `complete` | The Outcome records actual results and evidence through the authorized completion boundary. |

## Presentation

Keep Status of Change, Project and Plan Format as bare values on their own lines. Use bullets for separate outcomes and tables for facts with the same fields. Put long commands below the table in fenced blocks. Escape literal pipes inside table cells as `\|`.

Use one `> [!IMPORTANT]` callout for the Overview and one summary callout for the final Outcome. Use `> [!TIP]` for success or `> [!WARNING]` when work remains. Result markers such as `✅ Met` accompany the observed result. Put long raw output under `<details>` or link to the report.

Each heading needs content. Use `None.` for an empty list, such as Open Questions. Explain why another section has no applicable work. Use `No entries yet.` in Implementation Notes and `Pending.` in Outcome until evidence exists. Remove drafting prompts, `TBD`, `TODO` and pending inspection before execution.

## Task Contracts

In Tasks Instructions, start at `### Task 1 - Title`. Number each subsequent task in execution order. Start each title with an action. Give the implementer the steps in the order they will perform them. State the expected observation where it controls the next step.

For each code change, include `Required skill: write-chris-street-style-code` under the task heading. Use a two-column table with the labels below in the first column. Each label also supports the form `Label: value`. Supply a value for every field.

| Field | What the implementer needs |
|---|---|
| Dependencies | Name the prior task, its required output and why this task needs it. Use `None.` for an independent task. |
| Files | Give repository-relative paths. For a new file, identify the existing neighboring file you used as a pattern. |
| Symbols | Name the functions, types, configuration keys or document headings to change. |
| Inspection | Name the revision and what you learned from the existing implementation, caller or test. |
| Behavior | State the observable change, including the input that triggers it. |
| Invariants | State what must remain true after the change. Include compatibility rules. |
| Boundary/API | Name the affected interface, its callers and the contract those callers need. |
| Effects and failures | Identify writes, external calls and resource owners. Explain what happens on failure or retry. |
| Tests and evidence | Name the observation that exposes the defect or establishes the baseline. Define the evidence that will prove the result. |
| Verification | Give the command or observable check and its expected result. Identify the requirement it proves. |

Behavior, Invariants, Boundary/API, Effects and failures, and Tests and evidence form the Before-Edit Brief. Reuse it while it still matches the inspected revision. For documentation tasks, name the headings and reader actions to check.

For a fragile literal edit, you can use a `#### Code Edit N.N` block. Give the File, Lines, Action, Proposed content in a code fence, and Verification. For a replacement, deletion or move, include the Current content. Check the line range against the inspected revision.

## Verification and recovery

1. Assign every `AC-N` a native check or another observation that would fail if the requirement broke.
2. For an application change, use verify-local-app to run the candidate locally. Exercise the changed behavior through its normal entry point.
3. Record the candidate revision, actual inputs, responses and pass conditions. Publish the runtime test report before creating a PR, including a draft.
4. After a runtime-affecting edit, rerun the affected checks before creating or updating the PR.
5. For work without a runnable application, state the concrete reason and the native checks. In a spoke, put a standalone `**Runtime proof not applicable:** <reason>` line in Verification.
6. Describe how to recover after a partial change. Identify the last safe state and the observation that confirms recovery.
7. State the delivery check the request requires, such as reading the merged commit from the deployed service.

## Workflow

1. Read the request, repository instructions and applicable records. Inspect the affected files, callers and tests at the branch revision.
2. Draft the plan with the current format. Use `draft` while resolving design or inspection gaps.
3. Set `ready-for-review`, run the [validator](validation.md) and save the draft locally with the helper below.
4. Assign the [readiness review](review.md) to an independent reviewer. Fix each blocker, validate the revised draft and send it back. When the reviewer reports `ready` with zero blockers, record the verdict and set `ready-for-execution`. Publish the reviewed plan and its index through the [phase finalizer](../../publish-builder-changes/references/phase-finalization.md).
5. For a delivery request, follow [update mode](update.md) through closure. A planning-only request ends after publication.

## PowerShell Helper

From the Builder root, set `$draftPath` to the UTF-8 Markdown draft. Supply a concise title for the filename.

```powershell
python .agents/skills/write-implementation-plan/scripts/save_implementation_plan.py --root . --title 'Preserve Unicode in report comparisons' --body-file $draftPath
```

The helper reads Project from the draft and validates it before writing. The filename is `docs/implementation-plans/YYYY-MM-DD-HH-MM-project-title.md`. The date and time default to the local creation time. Use `--date`, `--time` or `--plan-dir` when the request needs them.

Before using `--overwrite`, read the entire existing plan and its latest changes. The option replaces a plan with the same date and title, including older filenames without a time. Update older plans in their original format.
