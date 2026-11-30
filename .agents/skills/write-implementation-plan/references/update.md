# Update Mode

Read the latest saved plan before changing it. Use its existing status, task and note headings. Keep the current requirements, design and verification instructions consistent with the work.

## When to Update

- When implementation starts, set Status of Change to `in-progress`.
- When a discovery changes a file, symbol, design, task order, test or risk, update the affected section. Append the reason to Implementation Notes.
- When the user changes scope, record the decision source. Update the affected requirements, tasks and checks together. Follow AGENTS.md for scope outside the request.
- When work stops at a gate or a failed recovery, set `blocked`. Record the attempt, the remaining obstacle and what will let work continue.
- At closure, replace `Pending.` in Outcome. Report the actual result and evidence for every `AC-N`. Include the delivery readback, deviations and remaining work. Set `complete` when the authorized completion conditions hold.

Routine progress belongs in dated session memory. Link to the plan for change-specific decisions.

## Log Entries

Append notes in the order the events occurred. Use a `### YYYY-MM-DD - Title` heading for each entry. The entry body has three fields.

```markdown
- **Change:** Ran the Windows preflight check with Python's default settings.
- **Reason:** A run with UTF-8 mode enabled hid the original decoding error.
- **Impact:** The normal preflight command now supplies the evidence for AC-2.
```

Change identifies what happened. Reason identifies the observation or decision that caused it. Impact names the affected tasks, sections or requirements. Append a correction as a new entry. Preserve earlier entries and changes made by other authors.

## Helper

Set `$planPath` to the saved plan. Set `$notePath` to a UTF-8 file with the three fields above. The helper supplies the dated heading. Include `--status` to update the status with the note.

```powershell
python .agents/skills/write-implementation-plan/scripts/log_plan_change.py --plan $planPath --title 'Check the normal Windows command' --body-file $notePath --status in-progress
```

For v3 the helper appends inside Implementation Notes. For older plans it uses Implementation Log and Document Status. It can add the log to an older plan that lacks one. It validates the result before saving. Edit other sections directly. Validate the plan after those edits.

## Umbrella Ledgers

When a plan tracks child plans in a table, update the row for the child that changed. Use the row's exact first cell. The text to replace must occur once in that row.

```powershell
python .agents/skills/write-implementation-plan/scripts/update_ledger_row.py --plan $planPath --row '2' --replace 'In progress' --with 'Complete'
```

The helper preserves the rest of the plan and rejects an invalid result.

## Publication

Publish updates at the next [phase checkpoint](../../publish-builder-changes/references/phase-finalization.md). Publish the completed plan with the verified delivery memory before external closure. Record the actual closure readback on its work date.
