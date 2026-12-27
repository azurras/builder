# Coordination

Every change has two independent reviews. Review the spec before edits. Review the complete implementation and evidence together after verification. Use Handoff, Compact Return, and [roles and parallelism](../../chief-of-staff/references/roles-and-parallelism.md) when transferring work.

## Independent Review

Run mechanical pre-checks (`check_spec.py`, `check_all.py`, linters, and native tests) before spawning an LLM reviewer. Fix mechanical failures before requesting review. Send a compact review packet that links to full evidence files on disk rather than pasting raw logs.

Assign the review to a separate agent or an authorized person who did not write, revise or verify the work under review. Give the reviewer read-only work (unless the reviewer is also performing an adversarial Break It pass against the running candidate). The author makes any corrections. If the first reviewer is unavailable, assign another independent reviewer. Keep the step open until a reviewer returns a verdict.

| Review | What to send (compact review packet) |
|---|---|
| Spec | Request, baseline, staged or tracked spec path, fingerprint, `check_spec.py` result, working checklist, and [review criteria](../../write-change-spec/SKILL.md#change-spec-spec-v2). |
| Implementation and evidence | Original reviewed spec, base and candidate commits, diff stat and complete diff including pending files, mechanical check summary, and disk paths to native results and local reports. Include proof for every AC and any runtime exclusion reason. |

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

Subagents return the [compact return schema](../../chief-of-staff/references/roles-and-parallelism.md#compact-return-schema) (15 lines or fewer) while leaving full transcripts on disk.

1. Compare the result with the assignment. For an investigation, check the cited sources and reconcile conflicting findings. Stop at the requested boundary.
2. For implementation, inspect the actual diff from the assigned base. Match the full local commit in the assigned checkout to the return and the verification report. Check the evidence for each criterion. Reject stale evidence and rerun affected checks on the current candidate.
3. If a Worker fails or stops responding, confirm it has stopped before transferring ownership. Preserve partial work. Inspect the diff, list unfinished checks and reassign only the remaining work. Keep the slot reserved if ownership is uncertain.
4. Before delivery, obtain [independent review](#independent-review) of the complete diff and evidence for the same revision. After publication, verify remote commits with `git ls-remote` or `gh pr view`.
5. Keep the handoff local. Record material decisions and results in the spec.

If work is blocked or parked, it remains incomplete. Keep the issue open unless the user requested cancellation.

## Timeouts and Chaining

- The Chief of Staff must attach a 10-minute watchdog timer (`DurationSeconds=600`, `TimerCondition="any"`) when waiting on active subagents or long tasks.
- When the watchdog fires, inspect subagent transcripts and task logs immediately. Kill or recover hung commands before waiting again.
- Managers and Workers must set `NotificationTimeoutSeconds` on commands. Use `120` for short validation or git helpers. Use `900` for full builds or verification runs.
- In PowerShell, check `$LASTEXITCODE` and non-empty captured paths before chaining the next command. Pass `-` to `validate_verification_report.py` or `--stdin` to `save_verification_report.py` when piping stdin.

## Intra-Project Fan-Out and Pipelining

A Project Manager parallelizes independent steps inside one project while preserving one candidate and one serialized publication path.

1. **Step 1 parallel reconnaissance.** Spawn read-only Researchers concurrently to inspect modules, callers, schemas, and tests. Reconcile findings before drafting the spec. Concurrent Managers write drafts to `.git/builder-staging/` using `new_spec.py --staged` to avoid touching `docs/specs/index.md`.
2. **Step 3 Manager integration branch.** Hold one integration branch in the assigned spoke slot (or primary Builder checkout for hub work). Assign disjoint file ownership to parallel Workers, integrate patches onto the branch, and commit one unified candidate.
3. **Step 4 parallel verification legs.** Run native test suites and isolated browser or CLI verification legs concurrently against the committed candidate. Collect all observed evidence before Step 5.
4. **Background CI and centralized queues.** Watch spoke CI asynchronously with `wait_for_github.py` so unrelated projects keep moving. Hand verified `autoDeploy` PRs to the single `wait_for_github.py queue` owner. Promote staged specs via `new_spec.py --promote` and publish Builder `main` serially under `hub-publish.lock`.

## Parallel Spoke Worktrees

Keep Builder publication single-writer on the primary Builder checkout under `hub-publish.lock`. Use the primary spoke checkout for a single task. Honor explicit checkout restrictions. Use isolated linked worktrees for independent concurrent spoke changes only. Serialize tasks that share mutable resources or depend on each other.

1. The Chief of Staff reads the queue, tracks assignments on `chief_of_staff_board.py`, and sends briefs. Only the Manager provisions slots. Confirm the trusted origin, fetch the spoke default branch and inspect existing slots with `list-worktrees --spoke <slug>`. Preserve unrelated work.
2. From Builder the Manager runs `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py create-worktree --spoke <slug> --worker <worker-slug> --base origin/<default>`. This reserves an exclusive port block in `.slots.json`, writes `.scratch/<worker-slug>/slot.env`, and returns `shared_venv_dir` (`<worktrees-root>/.venv`). Resolve the returned `base_ref` to a commit. Pass that commit and the returned path, branch, port block, env file, `shared_venv_dir`, and `scratch_dir` to the Worker. Never share databases, scratch paths, or ports between workers. Reuse `shared_venv_dir` across sibling Python worktrees; run `pip install -r ...` only when the venv is missing or when the `requirements.txt` SHA-256 marker differs. Serialize first-time creation or upgrades before worker fan-out. `remove-worktree` preserves `shared_venv_dir`.
3. The Worker operates only inside the assigned spoke checkout and scratch space. Verify the branch and base before editing. Run targeted tests during iteration. Run incremental build and test checks (without `--rerun-tasks`) for the final candidate unless build scripts, plugins, or dependency locks changed. Do not repeat an identical full test suite after an unchanged commit. Commit locally and verify the full candidate there. Return its SHA and evidence to the Manager. Never switch the primary checkout or push Builder changes.
4. The Manager obtains combined independent review. Use [spoke publication](../../publish-spoke-changes/SKILL.md#steps) in the assigned slot with its explicit path, pinned merge, centralized `autoDeploy` queueing where applicable, and deployment readback. Preflight accepts `docs/specs/<spec>.md` or `.git/builder-staging/<spec>.md`, deferring promotion to the single post-merge Hub Publisher pass. Repeat verification and review if the candidate changes.
5. After readback the Manager checks the owned slot for local work and preserves required evidence. Use `manage_spoke_repositories.py remove-worktree --spoke <slug> --worker <worker-slug>` under the [cleanup procedure](../../publish-spoke-changes/SKILL.md#cleanup). Keep any dirty, unmerged, unrelated or uncertain slot intact.
