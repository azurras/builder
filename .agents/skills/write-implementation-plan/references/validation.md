# Validate Mode

Run the validator from the Builder root. Set `$planPath` to the UTF-8 Markdown file under review.

```powershell
python .agents/skills/write-implementation-plan/scripts/validate_implementation_plan.py $planPath
```

You can also supply several filenames. With no filename, the validator reads standard input. The save and note helpers validate the proposed document before writing it.

For a new plan, check these properties of `task-contract-v3`:

- One descriptive H1 identifies the change. Every H2 in the [section guide](../SKILL.md#write-a-new-plan) has content. Status of Change contains a supported status value.
- Requirements define `AC-1` and consecutive IDs. Verification covers every ID. A complete plan's Outcome reports each ID and its result.
- Tasks Instructions contains sequential task headings. Each task contains the required fields or a valid literal Code Edit block. A ready-for-execution, in-progress or complete task has no unresolved drafting prompts.
- Implementation Notes starts with `No entries yet.` or contains dated entries. Each entry includes Change, Reason and Impact.
- The save helper accepts a new plan only in the current format and with a valid, active project.

Use the applicable contract for an existing record.

| Format | How to check it |
|---|---|
| `task-contract-v2` | Keep Document Status, Acceptance Criteria, Test Plan, Implementation Log and the other original headings. Apply v2 checks. |
| `task-contract-v1` | Check its original sections and task contracts. |
| Unversioned literal-patch plan | Apply its original whole-plan checks and verify its Code Edit blocks. |
| Named pre-schema plan | The hub reports its historical status as a warning. Preserve the record. |

An unknown format fails validation. Preserve the filename and original format on historical updates. Run the [readiness review](review.md) when the request calls for a judgment about scope, evidence or execution.
