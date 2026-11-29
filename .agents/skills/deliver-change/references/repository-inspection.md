# Repository Inspection

Start in the Builder root. Read the history relevant to the request. Before you act, verify the checkout path, origin, branch and applicable safeguards.

## Find a spoke

Builder lists registered spokes in `spokes.json`. Choose the command for the requested operation.

```text
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py list
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate --spoke <slug>
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py inspect --spoke <slug>
```

The `locate` command prints the checkout path and how Builder found it. Builder checks these locations in order.

1. The machine's `spokes.local.json` file
2. The `BUILDER_SPOKES_ROOT` environment variable
3. The folder beside the Builder checkout

If the checkout is missing or its origin differs from the registry, `locate` fails. For an unregistered repository, use `--path <verified-repository>` in place of `--spoke`.

## Clone or register a spoke

If a registered spoke is missing, use `clone --spoke <slug>`. The helper clones the default branch to the resolved path. It refuses to clone into an existing path.

To add a spoke, use `register --spoke <slug> --name <name> --repository <remote> --description <text> [--default-branch <branch>]`. The helper validates the entry before it appends the entry to `spokes.json`. It rejects local paths, duplicate repositories, duplicate checkout folders and duplicate slugs. The slug check includes `builder` and standalone project slugs.

## Inspect a repository

The helper uses `inspect` by default. This operation reads local state. It does not fetch, change source files, write session memory or authorize deployment. Git failures and registry mismatches produce an error message and a nonzero exit status.

## Save a snapshot

Save a snapshot only when the request authorizes a record. Choose the form that identifies the repository.

| Repository | Arguments | Memory project |
|---|---|---|
| Registered spoke | `snapshot --spoke <slug> --root .` | The project defaults to the spoke slug. |
| Verified checkout path | `snapshot --path <verified-repository> --root . --project <project>` | Supply an active project from `spokes.json`. |

The helper rejects an invalid project before inspection. It appends the snapshot to the session memory for that date. It skips a snapshot if the latest one for that repository on that date is identical. A new date gets its own record. Each spoke uses the shared daily file.

If inspection fails, the helper records the error and returns a failure status.

## Remove stale worktrees

Use `prune-worktrees --spoke <slug> [--dry-run] [--min-age-days <n>]` to remove eligible linked worktrees and their local branches.

1. Fetch the spoke's remote refs so `origin/<default>` is current.
2. Run the command with `--dry-run`.
3. Read the list of worktrees and the reasons for keeping each one.
4. Run the command without `--dry-run` to remove eligible worktrees.

The helper removes a worktree only when **all** these conditions hold.

- The worktree is inside `<checkout>-worktrees` or `<checkout>.worktrees`.
- The worktree has no lock.
- The default branch already contains the worktree's changes. The helper accepts a HEAD that is an ancestor of `origin/<default>`. It also accepts a squash-merged branch if merging it again would make no change.
- Tracked files have no changes other than line endings. Git lists no untracked files other than those it ignores.
- Git recorded no activity in the worktree for at least `--min-age-days` days. The default is 7 days.

After a squash merge, a later merge check can report a conflict. With `--pull-requests`, the helper also accepts a worktree HEAD that exactly matches the head of a merged PR. This option requires `gh`.

For each branch the helper keeps, it reports one of four states.

- Never published
- Closed without merging
- Merged with later commits
- Open

Report the worktrees the helper keeps. Leave the decision about those worktrees to the user. To protect a long-lived worktree, use `git worktree lock --reason <why> <path>`.

Builder's `.claude/settings.json` lets Claude Code run this command without a prompt. The worktree checks still apply. The helper excludes the primary checkout and worktrees elsewhere, including ProgramData deployment folders.
