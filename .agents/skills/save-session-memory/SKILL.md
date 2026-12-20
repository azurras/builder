---
name: save-session-memory
description: Record work, decisions, events and outcomes for every project in one session-memory file per date.
---

# Save Session Memory

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) to write each new entry. Keep quotations and evidence links exact when you append a correction.

## When to Write

Use docs/session-memory/YYYY-MM-DD.md for an explicit memory request or a durable discovery that affects future work. Keep change-specific evidence in the spec. Skip routine delivery entries on both tracks. Append under the actual work date and project. Preserve prior entries and record corrections later. Include the decision, reason and a link to the relevant spec where helpful. Bundle with the final publication.

## Helper

Write the entry body to a scratch file and pass `--body-file <file>`, which avoids shell quoting of backticks, quotes and dollar signs; or pass it on stdin:

```powershell
@'
- ...
'@ | python .agents/skills/save-session-memory/scripts/save_session_memory.py --root . --project builder --title 'Clarified deliver-change'
```

- `--body-file`: read the body from this UTF-8 file instead of stdin. The same option exists on save_implementation_plan.py, log_plan_change.py and save_test_report.py.
- `--project` (required): the project the entry is tagged with, not part of the filename. `builder` for hub work; the spoke's `slug` from spokes.json for spoke work; for work with no repository, an active entry under `projects` in spokes.json (add one there first when the work is new). The helper refuses unknown and retired slugs.
- `--title` (required): the entry title; the file is named for the date alone.
- `--date`: `YYYY-MM-DD`, defaulting to today's local date. Pass it only for retrospective entries.
- `--time`: 24-hour `HH:MM` local time, passed only when the work happened at a known time other than now. Without it the helper stamps the current time and time zone. For retrospective entries, distinguish the known work date and time from the recording time; never invent chronology.

The helper creates the file with its header on the first write of a date and otherwise appends, preserving existing bytes.

## Concurrent Writers

The helper appends without locking. Other sessions can write to the same day's file. Run one write at a time. Before publishing, read `git diff -- <memory file>`: it must contain only your entries on top of the published file. When another session's unpublished entry is in the diff, leave it alone and coordinate before selecting the file. When origin/main gained entries, update with publish-builder-changes' divergence procedure first.

## Reading Memory

Read the relevant dates and entries using targeted searches; `docs/session-memory/index.md` names the projects each date holds, and `**Project:** <slug>` finds one project's entries. Do not load an entire history or create a permanent project file. Dates before October 2026 were merged from per-project files: each former file is a block whose entries or `## Merged record - <slug>` heading carry its Project line.

## Publication

Publish through the [phase finalizer](../publish-builder-changes/references/phase-finalization.md). Its refresh regenerates `docs/session-memory/index.md`; select that index with a new dated file. The migration tooling (`consolidate_project_memory.py` and its [migration audit](references/migration-audit.md)) is archival: it only audits the completed July 2026 consolidation and is never used to write memory.
