# Coordination

Use this reference for an authorized handoff to another agent, session or person. Work you complete yourself needs no handoff or return record.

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
