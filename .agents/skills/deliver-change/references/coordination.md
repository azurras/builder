# Coordination

Every change has two independent reviews. Review the spec before edits. Review the complete implementation and evidence together after verification. Use Handoff and Return when transferring work.

## Independent Review

Assign the review to a separate agent or an authorized person who did not write, revise or verify the work under review. Give the reviewer read-only work (unless the reviewer is also performing an adversarial Break It pass against the running candidate). The author makes any corrections. If the first reviewer is unavailable, assign another independent reviewer. Keep the step open until a reviewer returns a verdict.

| Review | What to send |
|---|---|
| Spec | Request, baseline, local spec path and fingerprint, working checklist and [review criteria](../../write-change-spec/SKILL.md#change-spec-spec-v2). |
| Implementation and evidence | Original reviewed spec, base and candidate commits, complete diff including any pending files, native results and local report when applicable. Include the proof for every AC and the reason for any runtime exclusion. |

The combined reviewer must be independent of implementation and verification. Compare the code and actual evidence with the same spec and revision. Check negative paths, logs, side effects, browser behavior when applicable and the depth of the Break It pass. For native-only changes inspect the actual checks and results.

Ask the reviewer to give their name, the revision inspected, each blocker's location and required correction, and any warnings or gaps. Require a final verdict of `ready` or `not ready` and a blocker count. When the author fixes a blocker, send the full revised work and updated checks for another review. Continue only after an independent reviewer reports `ready` with zero blockers for the current work.

Record the reviewer's name, revision, verdict and any remaining warnings in the spec Review and Outcome. After checking the reviewed spec, [confirm scope](../SKILL.md#2-independently-review-the-spec) and proceed with authorized implementation.

For a correction, have the spec reviewer check the invariant and the counterexample. Have the combined reviewer check that the constraint rejects the counterexample and permits valid behavior. Have that reviewer compare feature map expectations, observed actions, seed, failures and revision with the requested behavior. Check the actual outputs even when the summary is green. Flag stale examples or untested assumptions.

## Handoff

Send the handoff in a message to the recipient. Use these labels.

```markdown
- Repository: <Builder or spoke slug>
- Owner: <agent, role, files and resources assigned exclusively to this agent>
- Branch policy: <branch or worktree, base commit, who publishes>
- Objective: <required outcome>
- Scope: <work to include>
- Non-goals: <work to exclude>
- Constraints: <authorization limits, data isolation and deployment limits>
- Inspected targets: <files, symbols and the commit you inspected>
- Dependencies: <work that must finish first>
- Acceptance checks: <spec criterion IDs and the evidence each requires>
- Spec: <link to the reviewed spec>
- Before-Edit Brief: <local checklist items to reuse>
- Return: <commits or PR, verification results, report link, blockers and actionable warnings>
```

For a spoke, locate the checkout with `manage_spoke_repositories.py locate`. For a code change, name `write-chris-street-style-code` and include the applicable Before-Edit Brief. Reuse the plan's brief if it is current. Keep the handoff with the internal checklist.

## Return

1. Compare the result with the assignment. For an investigation, check the cited sources and reconcile conflicting findings. Stop at the requested boundary.
2. For implementation, inspect the actual diff from the assigned base. Match the full local commit in the assigned checkout to the return and the verification report. Check the evidence for each criterion. Reject stale evidence and rerun affected checks on the current candidate.
3. If a Worker fails or stops responding, confirm it has stopped before transferring ownership. Preserve partial work. Inspect the diff, list unfinished checks and reassign only the remaining work. Keep the slot reserved if ownership is uncertain.
4. Before delivery, obtain [independent review](#independent-review) of the complete diff and evidence for the same revision. After publication, verify remote commits with `git ls-remote` or `gh pr view`.
5. Keep the handoff local. Record material decisions and results in the spec.

If work is blocked or parked, it remains incomplete. Keep the issue open unless the user requested cancellation.

## Parallel Spoke Worktrees

Keep Builder publication single-writer on the primary Builder checkout. Use the primary spoke checkout for a single task. Honor explicit checkout restrictions. Use isolated linked worktrees for independent concurrent spoke changes only. Serialize tasks that share mutable resources or depend on each other.

1. The Chief of Staff reads the queue and sends briefs. Only the Manager provisions slots. Confirm the trusted origin, fetch the spoke default branch and inspect existing slots with `list-worktrees --spoke <slug>`. Preserve unrelated work.
2. From Builder the Manager runs `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py create-worktree --spoke <slug> --worker <worker-slug> --base origin/<default>`. Resolve the returned base_ref to a commit. Pass that commit and the returned path, branch, port and scratch_dir to the Worker. Confirm the port is still available before startup. Never share databases, scratch paths or ports between workers.
3. The Worker operates only inside the assigned spoke checkout and scratch space. Verify the branch and base before editing. Commit locally and verify the full candidate there. Return its SHA and evidence to the Manager. Never switch the primary checkout or push Builder changes.
4. The Manager obtains combined independent review. Use [spoke publication](../../publish-spoke-changes/SKILL.md#steps) in the assigned slot, including preflight with its explicit path, pinned merge and deployment readback. Repeat verification and review if the candidate changes.
5. After readback the Manager checks the owned slot for local work and preserves required evidence. Use the [cleanup procedure](../../publish-spoke-changes/SKILL.md#cleanup). Keep any dirty, unmerged, unrelated or uncertain slot intact.
