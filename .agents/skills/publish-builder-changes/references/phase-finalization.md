# Finish an Authorized Writing Phase

For every change, finalize the change and its records once together. Confirm delivery by remote readback. Avoid an extra commit solely to record the push.

1. Finish intended artifacts and status, preserving prior content unless replacement is authorized.
2. Run `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root .` once. It regenerates the four document indexes, then validates document paths, links, skill frontmatter, the shared `.claude/skills` symlink and spec, plan and report schemas. Use `check` instead of `refresh` for a read-only run. Then inspect validation and the resulting diff, and resolve errors. This includes the check; do not immediately repeat it without changes.
3. Use publish-builder-changes with the exact reviewed file selection. Follow its dry-run, staged-state and outgoing-commit checks.
4. Verify publication against the verified candidate. A failed push retains its commit and remains incomplete until recovered with --push-only and the same applicable --report.

AGENTS.md owns checkpoint timing and dated-memory policy. A phase can include its relevant session entry and indexes. Routine maintenance, review and coordination substeps do not each require another summary or commit cycle. Read-only work does not enter this finalizer without persistence authority.
