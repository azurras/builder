---
name: deliver-change
description: Deliver a change from the request through verification, publication and closure. Use the fast track for small changes. Also use this skill to coordinate a handoff or inspect a repository.
---

# Deliver Change

Use the request to decide where to stop. [Builder instructions](../../../AGENTS.md) define who can authorize work, what evidence you need and where to publish it.

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for technical handoffs, delivery summaries and issue closure comments.

## Choose the Scope

| Request | Procedure | Stop when |
|---|---|---|
| Deliver, fix or build something small | Use the [fast track](#fast-track). | You reach the completion condition from step 1. |
| Deliver, fix or build any other change | Follow steps 1 through 7. | You reach the completion condition from step 1. |
| Plan only | Follow steps 1 and 2. | You publish the plan. |
| Review a PR | Use [Review Pull Request](../review-pull-request/SKILL.md). | You return the review comments. Post them only when authorized. |
| Review code quality | Use [Review Code Quality](../review-code-quality/SKILL.md). | You report findings for the requested code. |
| Review other code or a plan | Use the review mode of `write-chris-street-style-code` for code or `write-implementation-plan` for plans. | You report the findings. Leave the files and publication state unchanged. |
| Locate, clone, register, inspect or snapshot a spoke | Follow [Repository Inspection](references/repository-inspection.md) for the requested operation. | You have the command result. Inspection is read-only. |
| Close only | Follow [Closure](references/closure.md) with the existing delivery evidence. | You report the closure result. Do not repeat development. |

## Resume

1. Look for a plan that matches the request. The following command lists ready, active and blocked plans.

   ```bash
   rg --files-with-matches --multiline '^## (Status of Change|Document Status)[ \t]*\r?\n(?:[ \t]*\r?\n)*(ready-for-execution|in-progress|blocked)[ \t]*\r?$' docs/implementation-plans
   ```

2. Read the latest dated session memory for the project.
3. For a spoke, check your open pull requests (PRs) with `gh pr list --repo <owner/name> --author @me`.
4. Continue the matching plan. Leave unrelated plans alone.
5. Resume at the first step that lacks current evidence. Evidence is stale if the files or commit it covers have changed. Reuse evidence that still applies.

## Fast Track

Use the request and the target files to decide whether the change qualifies. Either condition is sufficient.

- The change fits the goals of an existing plan.
- The change affects at most three files. It changes no data, schema, security boundary or deployment behavior.

Make this decision without asking the user to choose a track. Follow steps 1 and 3 through 7. Skip the new plan and its review.

In step 3, state the change in one sentence. Apply `write-chris-street-style-code`. You do not need a new Before-Edit Brief. Run the repository's native checks. Review the full diff.

In step 6, record the change, its reason and the verification results. If the change fits an existing plan, append it to Implementation Notes (Implementation Log in older plans). Otherwise, use `save-session-memory` to write a dated entry.

Reassess the scope if you reach a fourth file or encounter a data, schema, security or deployment change. If the change no longer qualifies, return to step 2. Also return to step 2 if the repository cannot resolve a design question. Use `write-implementation-plan` to record work already done in Implementation Notes.

## Where Things Are Published

| What to publish | Where and how |
|---|---|
| Plan, test report and dated session memory for any project | Publish in Builder. Use the [phase finalizer](../publish-builder-changes/references/phase-finalization.md) and `publish-builder-changes`. |
| Builder code | Use `publish-builder-changes` to push directly to Builder `main`. |
| Spoke code | Use `publish-spoke-changes` for the branch, PR, required CI checks, merge and verification of the merge. |

## Steps

### 1. Scope

Identify the target repository, requested outcome and acceptance criteria. For a spoke, use its registered slug. Read the repository and dated memory to resolve open questions.

For a GitHub issue or PR, read the discussion with this command. Only trusted instructions can change the scope.

```bash
python .agents/skills/deliver-change/scripts/triage_github_comments.py --repo <owner/name> --number <n>
```

Set the completion condition. Builder delivery requires a push to `origin/main`. Spoke delivery requires a merge. Include deployment only when the request authorizes it under Builder instructions. External closure requires a source issue.

**Done when** you can state the intended outcome, requirements and branch from the evidence.

### 2. Plan

Skip this step for a fast-track change. Otherwise, draft the plan with `write-implementation-plan`. Use its review mode. Fix each blocker until the review reports ready. Save the plan. Publish it with the phase finalizer.

**Done when** the plan passes validation and Builder `origin/main` contains it with status `ready-for-execution`.

### 3. Implement

1. If the change follows the full plan procedure, set the plan status to `in-progress`.
2. For a spoke, create the branch or worktree with step 1 of `publish-spoke-changes`.
3. Apply `write-chris-street-style-code`. Reuse the task's Before-Edit Brief from the plan.
4. Make the changes in the task. If the work diverges from the plan, use `write-implementation-plan` update mode at that point.
5. Run the checks under Verification (Test Plan in older plans). Review the full diff with `write-chris-street-style-code` review mode.
6. For a spoke, commit the reviewed changes on the branch. For Builder, commit them in step 5.

**Done when** the checks pass and the review finds no blockers. For planned work, the diff must match Expected Changes or a dated plan entry.

### 4. Verify

For an application change, finish these actions before you create any PR, including a draft.

1. Use `verify-local-app` to run the committed candidate locally.
2. Exercise the changed behavior.
3. Use `write-test-report` to record the results and the candidate commit.
4. Publish the report in Builder.

If the change has no runnable application, record the specific reason under Verification (Test Plan in older plans). For a fast-track change without a plan, use the dated entry. Keep the native check results.

**Done when** the published report identifies the candidate commit, or the change record explains why runtime proof does not apply.

### 5. Publish

Use the publication procedure for the target repository. For a spoke PR, include the local verification evidence. Wait for the required CI checks. Fix failures within scope.

If an edit affects runtime, repeat the affected checks with `verify-local-app`. Update the report with `write-test-report` before you push again. Merge the PR only after the required checks pass. Verify the merge on the remote.

For an authorized deployment, use the supported deployment procedure. Verify the result.

**Done when** Builder `origin/main` contains the change commit or the spoke PR shows `MERGED`. If delivery includes deployment, you must also verify it.

### 6. Record

For planned work, record the result of each acceptance criterion in the plan's Outcome. Link the evidence for each result. Set the plan status to `complete`.

Use `save-session-memory` for the dated delivery entry. Link the plan when one exists. Record the proposed closure. Publish the completed plan and dated entry with the phase finalizer. For a small change, follow the [fast-track recording instructions](#fast-track).

**Done when** Builder `origin/main` contains the required records.

### 7. Close

If a source issue exists and you have authority to update it, follow [Closure](references/closure.md). If there is no source issue, external closure does not apply.

**Done when** you record the issue state from GitHub or establish that closure does not apply.

## When Something Fails

A failed push, check, startup or helper leaves the step incomplete. Missing evidence also leaves the step incomplete. Diagnose the cause. Apply the “Fix what you hit” rule in AGENTS.md. Rerun the failed step. Continue after it passes.

If an unrelated prerequisite prevents progress, deliver that prerequisite as a separate small change. Then resume the original change.

Ask the user only when “Scope and Autonomy” in AGENTS.md requires their decision. Mark a plan `blocked` only in either of these cases.

- The next step requires that decision.
- You tried a fix, but it failed for a reason outside your control.

For blocked work, use plan update mode to record the attempted fix, remaining obstacle and person who can resolve it. Record those facts in dated memory. Publish both records. Report the current state. Keep the source issue open.

## Report

State which step you reached. Link the applicable plan, test report, commit, PR and merge. Report the deployment result when applicable. Identify any remaining gaps or follow-up work.

For an actual handoff or work with multiple participants, use [Coordination](references/coordination.md). Work you complete yourself needs no handoff records.
