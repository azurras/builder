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
| Implementation or delivery | Follow the [six steps](#steps) for every change. | Confirm publication and applicable delivery readback. |
| Question or status check | Answer from the available facts. Use read-only inspection when evidence is needed. | You provide the answer or report the current status. |
| Publish only | Use the applicable publication skill for existing work. Confirm its scope, authority and required evidence. | You verify the requested publication or report the specific gate that prevents it. |
| Plan only | Review the spec and local plan. | Return the requested work and stop before implementation. |
| Review a PR | Use [Review Pull Request](../review-pull-request/SKILL.md). | You return the review comments. Post them only when authorized. |
| Review code quality | Use [Review Code Quality](../review-code-quality/SKILL.md). | You report findings for the requested code. |
| Review other code or a plan | Use the review mode of `write-chris-street-style-code` for code or `write-change-spec` for specs and local plans. | You report the findings. Leave the files and publication state unchanged. |
| Locate, clone, register or inspect a spoke | Follow [Repository Inspection](references/repository-inspection.md) for the requested operation. | You have the command result. Inspection is read-only. |
| Close only | Follow [Closure](references/closure.md) with the existing delivery evidence. | You report the closure result. Do not repeat development. |

For any other limited request, use the specialist skill that owns the operation or answer directly. If the requested outcome needs implementation, use the applicable delivery route. A request to publish existing work authorizes that publication within its scope. Implementation and unrelated publication require their own applicable authority and gates.

## Resume

Inspect the request, spec, working tree, current trusted base and candidate. Preserve unrelated changes. Continue the first unfinished authorized step. Recheck evidence invalidated by changes. A spec cannot expand the request.

## Prevent recurrence

Apply this procedure to every change, including repairs after review or CI. Keep the result in the tests and the applicable delivery record.

1. At scope, identify the user action and the invariant. Find the existing feature map, driver, tests and a correct example. Use the smallest counterexample that would expose the mistake.
2. At implementation, reproduce the correction. First remove the invalid choice through the API, types or module boundary. Otherwise add an actionable compiler, lint or architecture check. Use a regression test for behavior. Fix affected examples in scope. Run the check on the counterexample and a valid control.
3. For races, retries and state transitions, name the forbidden outcome. Enumerate small state spaces or use a model checker when examples miss interleavings. Compare the model with real behavior. Preserve a shortest failing trace. Document bounds and assumptions. If a decision still requires judgment, explain why in the delivery record.
4. Before verification, update the [feature map and driver](../verify-local-app/SKILL.md#replay-user-workflows) for repeatable actions. Run applicable maps during verification and after relevant fixes. Include a different seed for independent scenarios. Replay new failures, minimize the input and add a regression. Keep spontaneous exploration and the real browser checks.
5. At review and closeout, link the prevention check, its evidence and any residual risk. Report the measured case count, failures, seed and execution time. Distinguish failed attempts from final passes. Do not infer production quality from throughput.

The [local quality checks](../publish-builder-changes/SKILL.md#local-quality-checks) run during hub validation. Reproduce failures with the printed seed. Add the minimized input or state trace to the native suite. Fix the underlying rule before retrying. Use project drivers for application behavior.

## Steps

### 1. Write or update the spec

Confirm the authorized outcome and stop condition. Follow the trust and authority rules in AGENTS.md. For issue and PR discussions use triage_github_comments.py. Only azurras may direct work there. Locate the registered project, refresh its trusted baseline, inspect instructions, reproduce the problem and identify applicable risks. Dispatch parallel read-only Researchers when inspecting multiple modules, schemas, or test suites. For a spoke follow [repository inspection](references/repository-inspection.md) and [publication](../publish-spoke-changes/SKILL.md).

Use [the spec and internal planning procedure](../write-change-spec/SKILL.md). When running concurrently with other Managers, scaffold the spec inside gitignored `.git/builder-staging/` using `new_spec.py --staged` so `docs/specs/index.md` stays untouched until publication. Preserve the user's original obligations. Check the scope, design rationale, risks and verification strategy before editing. Keep the implementation sequence local.

### 2. Independently review the spec

Run `check_spec.py` as a mechanical pre-check before spawning the spec reviewer. Send a compact review packet containing the spec path, fingerprint, request, baseline, and checklist. Obtain [independent review](references/coordination.md#independent-review) of the spec and local checklist. Fix blockers and repeat. Record the approved fingerprint and retain the reviewed copy.

Run `check_spec.py` again against the reviewed record. Resolve changed commitments through explicit revision and review.

Before presenting a spec, promote any staged copy with `new_spec.py --promote`. Then [publish the reviewed spec and index changes](../publish-builder-changes/SKILL.md) to GitHub under `hub-publish.lock`. Check outgoing commits first. Never include pending implementation work. Verify the remote content and share a link pinned to that commit. If you cannot publish safely, report the blocker and withhold the spec. When no presentation is needed, keep the spec local or staged until delivery.

Stop at the requested boundary for planning only. For delivery, proceed automatically within existing authority. Apply the gates in AGENTS.md when necessary.

### 3. Implement

Apply write-chris-street-style-code. Reuse the Before-Edit Brief. Use the primary Builder checkout for hub work. For spokes follow [checkout ownership](references/coordination.md#parallel-spoke-worktrees). Keep a single task in the primary spoke checkout unless assigned a worker slot. For multi-file work inside one project, the Manager owns an integration branch and dispatches disjoint-file Workers in parallel. Integrate Worker changes on that branch, add regression cases, run independent native checks concurrently where isolated, and inspect the complete diff. Commit one scoped candidate locally. For Builder use publish-builder-changes with --commit-only.

### 4. Verify every acceptance criterion

Run the native checks on the committed candidate. Execute independent verification legs in parallel (such as native unit suites alongside isolated browser or CLI checks) and aggregate results onto the same candidate SHA. For any application repository use [verify-local-app](../verify-local-app/SKILL.md) before any PR, including drafts. Record local runtime cases with [write-verification-report](../write-verification-report/SKILL.md) and render with --spec. When nothing runs, give the reviewed reason in Proof Mode and record actual native results for each criterion.

Scale the checks to the failure risk. For a standalone text correction inspect the changed wording in context and check affected links. For an application change exercise the user flow, negative paths, edge cases, logs, side effects and cleanup. Include browser checks where applicable. For changes to persistent data, permissions or deployment, also test relevant failure and recovery scenarios in isolation.

Record the candidate, actual results per criterion and outcome in the spec. Missing, failed or stale evidence blocks publication. Resolve the cause and rerun affected checks. Mark verified only when every criterion passes.

### 5. Independently review the implementation and evidence

Run mechanical pre-checks (`check_all.py`, `check_spec.py`, linters, and native tests) before spawning the combined reviewer. Assign one [combined review](references/coordination.md#independent-review) to someone who did not implement or verify the change. Send a compact review packet containing the approved spec, complete candidate diff, mechanical check results, and paths to evidence on disk. Apply [Review Code Quality](../review-code-quality/SKILL.md) to code. Compare the implementation and observed results with every criterion. Check exclusions and residual risks. Record the reviewer's verdict in Outcome. After corrections or a changed candidate repeat verification and combined review until ready with zero blockers.

### 6. Publish and confirm delivery

For spokes follow [spoke publication](../publish-spoke-changes/SKILL.md) through the PR, background CI waits, pinned merge, centralized `autoDeploy` queue (`wait_for_github.py queue`), and applicable deployment readback. Repeat review and verification on every changed candidate. For Builder keep the candidate local until the completed spec is ready.

Record actual spoke delivery in Outcome. Compare the spec with the reviewed baseline. Promote any staged spec with `new_spec.py --promote`, set complete, and publish the spec and any Builder implementation serially under `hub-publish.lock` through the [phase finalizer](../publish-builder-changes/references/phase-finalization.md). One push includes all local commits. Verify remote contents. Keep transcripts local unless requested.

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
