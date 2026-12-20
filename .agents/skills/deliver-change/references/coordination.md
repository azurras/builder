# Coordination

Every change has two independent reviews. Review the spec before edits. Review the complete implementation and evidence together after verification. Use Handoff and Return when transferring work.

## Independent Review

Assign the review to a separate agent or an authorized person who did not write, revise or verify the work under review. Give the reviewer read-only work (unless the reviewer is also performing an adversarial Break It pass against the running candidate). The author makes any corrections. If the first reviewer is unavailable, assign another independent reviewer. Keep the step open until a reviewer returns a verdict.

| Review | What to send |
|---|---|
| Spec | Request, baseline, local spec path and fingerprint, working checklist and [review criteria](../../write-implementation-plan/SKILL.md#change-spec). |
| Implementation and evidence | Original reviewed spec, base and candidate commits, complete diff including any pending files, native results and local report when applicable. Include the proof for every AC and the reason for any runtime exclusion. |

The combined reviewer must be independent of implementation and verification. Compare the code and actual evidence with the same spec and revision. Check negative paths, logs, side effects, browser behavior when applicable and the depth of the Break It pass. For native-only changes inspect the actual checks and results.

Ask the reviewer to give their name, the revision inspected, each blocker's location and required correction, and any warnings or gaps. Require a final verdict of `ready` or `not ready` and a blocker count. When the author fixes a blocker, send the full revised work and updated checks for another review. Continue only after an independent reviewer reports `ready` with zero blockers for the current work.

Record the reviewer's name, revision, verdict and any remaining warnings in the spec Review and Outcome. After checking the reviewed spec, [confirm scope](../SKILL.md#2-independently-review-the-spec) and proceed with authorized implementation.

For a correction, have the spec reviewer check the invariant and the counterexample. Have the combined reviewer check that the constraint rejects the counterexample and permits valid behavior. Have that reviewer compare feature map expectations, observed actions, seed, failures and revision with the requested behavior. Check the actual outputs even when the summary is green. Flag stale examples or untested assumptions.

## Handoff

Send the handoff in a message to the recipient. Use these labels.

```markdown
- Repository: <Builder or spoke slug>
- Branch policy: <branch or worktree, base commit, who publishes>
- Objective: <required outcome>
- Scope: <work to include>
- Non-goals: <work to exclude>
- Constraints: <authorization limits, data isolation and deployment limits>
- Inspected targets: <files, symbols and the commit you inspected>
- Dependencies: <work that must finish first>
- Acceptance checks: <spec criterion IDs and the evidence each requires>
- Spec: <link to the reviewed spec>
- Before-Edit Brief: <plan task numbers to reuse>
- Return: <commits or PR, verification results, report link, blockers and actionable warnings>
```

For a spoke, locate the checkout with `manage_spoke_repositories.py locate`. For a code change, name `write-chris-street-style-code` and include the applicable Before-Edit Brief. Reuse the plan's brief if it is current. Keep the handoff with the internal checklist.

## Return

1. Verify the returned commits on the remote with `git ls-remote` or `gh pr view`.
2. Read the test report. Check that it names the returned candidate.
3. Rerun the plan's checks when they take little time or effort.
4. Keep the handoff local. Record material decisions and results in the spec.

If work is blocked or parked, it remains incomplete. Keep the issue open unless the user requested cancellation.

## Parallel Spoke Worktrees

Independent spoke changes may run concurrently in isolated linked worktrees while Builder `main` remains single-writer from the primary Builder checkout.

1. Provision one slot per worker from the primary Builder checkout:
   `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py create-worktree --spoke <slug> --worker <worker-slug>`
2. Pass the returned `path`, `branch`, `port`, and `scratch_dir` to the worker in its handoff.
3. Each worker verifies its candidate on its assigned port and scratch folder, keeps its PR pinned to its own branch, and never touches the primary spoke checkout.
4. List active worker slots with `list-worktrees --spoke <slug>` and clean up merged worktrees with `prune-worktrees --spoke <slug>`.
