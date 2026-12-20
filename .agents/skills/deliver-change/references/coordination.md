# Coordination

For fast-track work, follow the dev loop’s single combined review or text-only check. Include the original scope, diff and evidence together. For full-loop work use the independent review procedure for all three review steps in the dev loop (plan, implementation and verification). Use Handoff and Return below when you delegate implementation or transfer delivery to someone else.

## Independent Review

Assign the review to a separate agent or an authorized person who did not write, revise or verify the work under review. Give the reviewer read-only work (unless the reviewer is also performing an adversarial Break It pass against the running candidate). The author makes any corrections. If the first reviewer is unavailable, assign another independent reviewer. Keep the step open until a reviewer returns a verdict.

| Review | What to send |
|---|---|
| Plan | The request, repository baseline, local draft path and draft revision. For an uncommitted plan, use `git hash-object <plan>` to identify the draft. Link the plan readiness criteria. |
| Implementation | The reviewed and published plan, the baseline, the full scoped change and native check results. Include staged, unstaged and new files. Identify the exact content with a base and head commit or a fingerprint of the full change. |
| Verification | The published plan (`Requirements` and `Verification`), the candidate commit, the test report draft (or `git hash-object <report>`), and any native-only `AC-N` explanations or intentional gaps. Ask the reviewer to verify `AC-N` coverage, negative paths, log and side-effect checks, browser UI checks where applicable, and Break It / Edge-Case Pass depth. |

The reviewer can inspect a local draft or change before publication. Supply the evidence available at this step. Runtime verification and its independent review follow implementation review.

Ask the reviewer to give their name, the revision inspected, each blocker's location and required correction, and any warnings or gaps. Require a final verdict of `ready` or `not ready` and a blocker count. When the author fixes a blocker, send the full revised work and updated checks for another review. Continue only after an independent reviewer reports `ready` with zero blockers for the current work.

Record the reviewer's name, revision, verdict and any remaining warnings in the plan's Implementation Notes. After publishing the reviewed plan, [confirm scope](../SKILL.md#5-confirm-scope) and proceed with authorized implementation.

For a correction, have the plan reviewer check the invariant and the counterexample. Have the implementation reviewer check that the constraint rejects the counterexample and permits valid behavior. Have the verification reviewer compare feature map expectations, observed actions, seed, failures and revision with the requested behavior. Check the actual outputs even when the summary is green. Flag stale examples or untested assumptions.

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
- Acceptance checks: <plan criterion IDs and the evidence each requires>
- Plan: <link to the published plan>
- Before-Edit Brief: <plan task numbers to reuse>
- Return: <commits or PR, verification results, report link, blockers and actionable warnings>
```

For a spoke, locate the checkout with `manage_spoke_repositories.py locate`. For a code change, name `write-chris-street-style-code` and include the applicable Before-Edit Brief. Reuse the plan's brief if it is current. Record the recipient, objective and plan link in dated session memory.

## Return

1. Verify the returned commits on the remote with `git ls-remote` or `gh pr view`.
2. Read the test report. Check that it names the returned candidate.
3. Rerun the plan's checks when they take little time or effort.
4. In dated session memory, record who owns the work, the evidence you received, your decisions and the next action.

If work is blocked or parked, it remains incomplete. Keep the issue open unless the user requested cancellation.
