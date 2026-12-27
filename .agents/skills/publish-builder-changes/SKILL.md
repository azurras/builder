---
name: publish-builder-changes
description: Validate the Builder hub and publish selected Builder files to main, or retry pushing an existing Builder commit. Use for authorized Builder publication, completed hub changes, and hub index refresh or document validation.
---

# Publish Builder Changes

Use only in the primary Builder checkout on `main`, never in a spoke or linked worktree. The helper refuses any other root, branch, origin or worktree.

## Concurrency Lock and Staged Specs

Non-dry-run publication acquires `.git/builder-locks/hub-publish.lock` atomically and fails fast with the active owner diagnostic if another publisher holds it. Concurrent Managers never commit to Builder `main` or modify `docs/specs/index.md` at the same time.

1. Concurrent Managers draft and review in-progress specs inside gitignored `.git/builder-staging/` using `python .agents/skills/write-change-spec/scripts/new_spec.py --staged --project <slug> --title "<title>" ...`. Staged specs stay out of `docs/specs/index.md` while parallel projects run.
2. When ready to present or deliver, the active Hub Publisher promotes the validated staged spec into `docs/specs/` using `python .agents/skills/write-change-spec/scripts/new_spec.py --promote <staged-path>`. Promotion acquires `.git/builder-locks/hub-publish.lock`, validates the spec, and moves it safely into `docs/specs/`.
3. Immediately after promotion, run `check_hub.py refresh`, dry-run `publish_builder_changes.py` with explicit `--path` selections, and publish once under `.git/builder-locks/hub-publish.lock`.

## Choose the Operation

- **Local candidate.** Add --commit-only to commit selected source files for testing without pushing.
- **Commit selected files:** a nonblank `--message` and one `--path` per repository-relative file. Paths are literal files; name both sides of a rename. Tracked deletions work.
- **Retry a push:** `--push-only` pushes existing main commits without staging or committing, even when the working tree is clean.

## What You Own

The helper validates paths, refuses to commit when files outside the selection are staged, and makes no changes in `--dry-run`. These decisions are yours:

1. **Selection.** Name exactly the task's files, plus the index of each document folder where you added, renamed or removed a document: `docs/specs/index.md` or `docs/verification-reports/index.md`. `check_hub.py refresh` regenerates them; select only those it changed for your documents. Other people's staged or working changes stay as they are; resolve who owns them before touching the index.
2. **Message.** Give the local candidate and final spec commits descriptive imperative subjects. Use --report <local-file> for runtime specs on publication and retry. A dry run checks selection only. The actual push checks the committed spec and candidate. A failed guard may leave a local commit. Correct it without discarding work.
3. **Outgoing commits.** A push publishes every commit in `git log --oneline origin/main..HEAD`. Fetch and inspect them first; every one must be yours or explicitly approved. When `origin/main` has commits you lack, run `git pull --rebase origin main`, resolve conflicts by keeping both sides' intent, rerun `check_hub.py check`, then refresh the candidate, evidence and reviews after any revision change before retrying. If Git refuses because of uncommitted changes, commit your own task files first; never stash, reset or discard files you do not own. Never force push.
4. **Dry run first.** Review the dry-run output, then run the same command without `--dry-run`.
5. **Failure.** If the commit succeeds and the push fails, keep the commit, find the cause, and use `--push-only`. A clean tree does not prove publication, and an empty recovery commit is never correct.

Report the commit hash and push result.

Use one --path per selected file. For delivery select the completed spec, changed index and any authorized records after committing the candidate locally. The helper compares outgoing source with Candidate and checks the reviewed contract and runtime report before pushing the exact validated head.

## Hub Check

`python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` runs a read-only check of the indexes, document conventions, local links (in `docs/`, root docs and skill docs), portable paths (no hard-coded user home paths), skill frontmatter and `agents/openai.yaml` alignment, and the `.claude/skills` symlink. `refresh` also regenerates both indexes.

The hub parses imports in Python skill scripts and shared modules. Keep shared code in `.agents/lib`. A skill can import its own helpers. If another skill or the library imports a script by its module name, move the shared function into the library. Rename scripts that conflict with package names. This check covers direct absolute imports.

Refresh reuses successful spec and report schema checks under the local Git directory. Content or validator changes invalidate reuse. Links, registry membership and indexes are always checked. Use `refresh --full` to bypass reuse. Read-only `check` always validates everything.

## Local quality checks

For skill changes run the grader controls with python .agents/check_all.py. Supply --responses with a complete local transcript to measure responses. Report missing responses separately from passing controls. Check pattern screens against the rubric.

When publishing only spoke spec or verification-report records (`docs/specs/*`, `docs/verification-reports/*`, and `index.md`) with zero changes to `.agents/`, `AGENTS.md`, or `spokes.json`, validate with `python -B .agents/check_all.py --skip-tests`. That command runs hub checks, eval catalog validation, and grader controls without running all Builder unit tests. Whenever `.agents/`, `AGENTS.md`, or `spokes.json` changes, run the full `python -B .agents/check_all.py`.

Both hub modes check production Python in skill scripts and the shared library. The checks flag mutable collection literals used as defaults, assertions that disappear under optimization, broad exception handlers that only pass, skip, break or return a constant, and unsafe shell execution (`shell=True`, `os.system` or `os.popen`). Use a fresh collection, an explicit error, a specific handler, or `subprocess.run` with an argument list. Tests remain outside these rules.

Each run also checks the report completion decision against a separate model. The search visits each reachable pair of states once. It tries both verdicts with a short ID, two full IDs that share a prefix, a missing ID and an invalid ID. A mismatch prints a shortest trace. This proves agreement for sequences over those inputs. It does not establish the identity of a running process.

The hub generates 128 evidence fragments locally. These vary delimiter type and length, indentation, headings, line endings and output length. On failure retain the seed and reduced input. Replay with the same checkout and Python version. For seed 42 run the following command.

```powershell
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root . --seed 42
```

For another project, define its forbidden outcome and a small input alphabet. Compare actual transitions with an independent model. Generate domain inputs only through an isolated project driver. Keep a failing input as a regression and verify a valid control.

## Publication

Run the [phase finalizer](references/phase-finalization.md) once for the completed change. Read back the remote spec and source. A failed push leaves delivery incomplete.
