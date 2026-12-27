# Finish an Authorized Writing Phase

For every change, finalize the change and its records once together. Confirm delivery by remote readback. Avoid an extra commit solely to record the push.

1. Finish intended artifacts and status, preserving prior content unless replacement is authorized.
2. Run `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root .` once. It regenerates both document indexes, then validates document paths, links, skill frontmatter, the shared `.claude/skills` symlink and spec and report schemas. Use `check` instead of `refresh` for a read-only run. For record-only updates (`docs/specs/*`, `docs/verification-reports/*`, and `index.md`) with zero changes to `.agents/`, `AGENTS.md`, or `spokes.json`, run `python -B .agents/check_all.py --skip-tests`. Whenever `.agents/`, `AGENTS.md`, or `spokes.json` changes, run the full `python -B .agents/check_all.py`. Then inspect validation and the resulting diff, and resolve errors. Do not immediately repeat an identical passing check without changes.
3. Use publish-builder-changes with the exact reviewed file selection. Follow its dry-run, staged-state and outgoing-commit checks.
4. Verify publication against the verified candidate. A failed push retains its commit and remains incomplete until recovered with --push-only and the same applicable --report.

AGENTS.md defines when to publish. Routine maintenance, review and coordination substeps do not each require another summary or commit cycle. Read-only work does not enter this finalizer without persistence authority.
