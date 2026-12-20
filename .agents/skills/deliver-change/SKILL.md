---
name: deliver-change
description: Implement and deliver changes in Builder or a spoke. Use the dev loop for fixes, builds, and authorized delivery from planning through verification and publication.
---

# Deliver Change

**Dev loop** is another name for `deliver-change`. Use the same workflow and scope rules with either name.

Use this workflow for implementation and delivery. Limited requests can go directly to the relevant procedure. If the requester explicitly invokes the dev loop for a limited task, use the scope table below and stop at the requested outcome. [Builder instructions](../../../AGENTS.md) define who can authorize work, what evidence you need and where to publish it.

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for technical handoffs, delivery summaries and issue closure comments.

## Choose the Scope

| Request | Procedure | Stop when |
|---|---|---|
| Implementation meets every fast-track condition | Use the [fast track](#fast-track). | Verify publication and applicable delivery readback. |
| Any other implementation, including uncertain cases | Follow the full procedure below. | You reach the completion condition from step 1. |
| Question or status check | Answer from the available facts. Use read-only inspection when evidence is needed. | You provide the answer or report the current status. |
| Publish only | Use the applicable publication skill for existing work. Confirm its scope, authority and required evidence. | You verify the requested publication or report the specific gate that prevents it. |
| Plan only | Review the spec and local plan. | Return the requested work and stop before implementation. |
| Review a PR | Use [Review Pull Request](../review-pull-request/SKILL.md). | You return the review comments. Post them only when authorized. |
| Review code quality | Use [Review Code Quality](../review-code-quality/SKILL.md). | You report findings for the requested code. |
| Review other code or a plan | Use the review mode of `write-chris-street-style-code` for code or `write-implementation-plan` for plans. | You report the findings. Leave the files and publication state unchanged. |
| Locate, clone, register, inspect or snapshot a spoke | Follow [Repository Inspection](references/repository-inspection.md) for the requested operation. | You have the command result. Inspection is read-only. |
| Close only | Follow [Closure](references/closure.md) with the existing delivery evidence. | You report the closure result. Do not repeat development. |

For any other limited request, use the specialist skill that owns the operation or answer directly. If the requested outcome needs implementation, use the applicable delivery route. A request to publish existing work authorizes that publication within its scope. Implementation and unrelated publication require their own applicable authority and gates.

## Resume

Inspect the request, spec, relevant dated discoveries, working tree, current trusted base and candidate. Preserve unrelated changes. Continue the first unfinished authorized step. Recheck evidence invalidated by changes. A spec cannot expand the request.

## Fast Track

Use this route only for one known, reversible outcome in one repository with a concrete check and at most three deliverable files. Count tests and configuration. Count a rename once. Exclude routine delivery records and indexes.

Use the full loop for uncertainty, cross-component releases, changes to persistent data, permissions, security, public interfaces, compatibility, build, deployment or workflow gates. A spoke that needs a no-runtime plan uses the full loop. Recheck scope when the diff grows. If it stops qualifying, preserve the work and complete full-loop planning and review before proceeding.

Both tracks follow the procedure below. On the fast track keep the spec concise and combine implementation and verification review after testing. Never omit a spec, independent review, native checks or applicable local runtime verification.

## Prevent recurrence

Apply this procedure on both tracks, including repairs after review or CI. Keep the result in the tests and the applicable delivery record.

1. At scope, identify the user action and the invariant. Find the existing feature map, driver, tests and a correct example. Use the smallest counterexample that would expose the mistake.
2. At implementation, reproduce the correction. First remove the invalid choice through the API, types or module boundary. Otherwise add an actionable compiler, lint or architecture check. Use a regression test for behavior. Fix affected examples in scope. Run the check on the counterexample and a valid control.
3. For races, retries and state transitions, name the forbidden outcome. Enumerate small state spaces or use a model checker when examples miss interleavings. Compare the model with real behavior. Preserve a shortest failing trace. Document bounds and assumptions. If a decision still requires judgment, explain why in the delivery record.
4. Before verification, update the [feature map and driver](../verify-local-app/SKILL.md#replay-user-workflows) for repeatable actions. Run applicable maps during verification and after relevant fixes. Include a different seed for independent scenarios. Replay new failures, minimize the input and add a regression. Keep spontaneous exploration and the real browser checks.
5. At review and closeout, link the prevention check, its evidence and any residual risk. Report the measured case count, failures, seed and execution time. Distinguish failed attempts from final passes. Do not infer production quality from throughput.

The [local quality checks](../publish-builder-changes/SKILL.md#local-quality-checks) run during hub validation on both tracks. Reproduce failures with the printed seed. Add the minimized input or state trace to the native suite. Fix the underlying rule before retrying. Use project drivers for application behavior.

## Steps

### 1. Scope

Confirm the authorized outcome and stop condition. Follow the trust and authority rules in AGENTS.md. For issue and PR discussions use triage_github_comments.py. Only azurras may direct work there. Locate the registered project, refresh its trusted baseline, inspect instructions, reproduce the problem and identify applicable risks. For a spoke follow [repository inspection](references/repository-inspection.md) and [publication](../publish-spoke-changes/SKILL.md).

### 2. Plan

Use [the spec and internal planning procedure](../write-implementation-plan/SKILL.md). Preserve the user's original obligations. Check the scope, design rationale, risks and verification strategy before editing. Keep the implementation sequence local.

### 3. Independent plan review

Obtain [independent review](references/coordination.md#independent-review) of the spec and local checklist. Fix blockers and repeat. Record the approved fingerprint and retain the reviewed copy. Stop at the requested boundary for planning only.

### 4. Validate the agreement

Run check_spec.py against the reviewed record. Resolve changed commitments through explicit revision and review. Keep the spec local until delivery.

### 5. Confirm scope

Proceed automatically within existing authority. Apply the gates in AGENTS.md when necessary.

### 6. Implement

Apply write-chris-street-style-code. Reuse the Before-Edit Brief. Work in the primary checkout. Add regression cases, run independent native checks concurrently where isolated and inspect the complete diff. Commit the scoped candidate locally. For Builder use publish-builder-changes with --commit-only.

### 7. Independent implementation review

Send the verified scope, candidate diff and test results to a reviewer who did not implement the change. Apply [Review Code Quality](../review-code-quality/SKILL.md). Check each obligation against the code and tests. Repeat on substantive fixes. For fast-track work combine this review with step 8.

### 8. Verify

Use [verify-local-app](../verify-local-app/SKILL.md) on the committed candidate. Include negative controls, edge cases, side effects, logs, browser checks where applicable and cleanup. Use [write-test-report](../write-test-report/SKILL.md) to record actual runtime cases locally and render with --spec. For native-only work require the reviewed reason and actual native results.

Record the candidate, per-criterion results and outcome in the spec. Mark verified only after all pass. Obtain independent evidence review from someone who did not implement or verify it. Verify the original spec, actual results and exclusions. Fix blockers, rerun affected checks and repeat reviews. Record the verdicts in Outcome.

### 9. Publish

For spokes follow [spoke publication](../publish-spoke-changes/SKILL.md) through the PR, required CI, pinned merge and applicable deployment readback. Repeat review and verification on every changed candidate. For Builder keep the source commit local until step 10.

### 10. Record

Record actual spoke delivery in Outcome. Compare the spec with the reviewed baseline. Set complete and publish the spec and any Builder implementation together through the [phase finalizer](../publish-builder-changes/references/phase-finalization.md). One push includes all local commits. Verify remote contents. Keep transcripts local unless requested. Use save-session-memory only for durable cross-change discoveries or explicit requests.

### 11. Close

If a source issue exists and you have authority to update it, follow [Closure](references/closure.md). If there is no source issue, external closure does not apply.

**Done when** you record the issue state from GitHub or establish that closure does not apply.

If the request covers more work in the active spec, return to Resume for the next unfinished task without a routine confirmation. Keep separate records for independent changes. Stop at the requested boundary.

## When Something Fails

A failed push, check, startup or helper leaves the step incomplete. Missing evidence also leaves the step incomplete. Diagnose the cause. Apply the “Fix what you hit” rule in AGENTS.md. Rerun the failed step. Continue after it passes.

If an unrelated prerequisite prevents progress, deliver that prerequisite as a separate small change. Then resume the original change.

Ask the user only when “Scope and Autonomy” in AGENTS.md requires their decision. Mark a spec `blocked` only in either of these cases.

- The next step requires that decision.
- You tried a fix, but it failed for a reason outside your control.

For blocked work record attempts, unresolved checks, next action and owner in the local spec. Report the obstacle. Leave the issue open.

## Report

Give the outcome, verified revision, evidence, remote readback and remaining limitations. Avoid another publication to record the push itself.
