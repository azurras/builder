---
name: write-test-report
description: Save supplied runtime evidence or validate an existing application test report without restarting completed verification.
---

# Write Test Report

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for test descriptions, expected and observed results, and follow-ups. Keep sanitized inputs and captured responses exact.

This skill owns the runtime report: its content, its candidate identity and how it is updated. verify-local-app produces the evidence; this skill records it. Reports always live in Builder under `docs/test-reports/`, even for spoke changes.

Read [report content](references/report.md), the [template](references/template.md) and the [complete example](references/example.md) before writing one.

Consume actual candidate, environment, inputs, responses, expected and actual results, and cleanup evidence. Sanitize secrets. Missing proof stays an explicit gap; do not fabricate it or restart an application merely to save a report. Further runtime work needs task authority and goes through verify-local-app.

## Candidate Identity

Use one Branch section with a single line in the form `` `branch` at `commit` `` or `` `branch` at candidate `commit` ``. Record the full lowercase commit ID from the verified checkout. Preflight accepts an existing abbreviation of at least seven characters. A revision in a log or another section cannot identify the candidate. Keep earlier revisions in Bugs / Follow-ups. Run only a committed candidate.

The recorder keeps mixed, missing or malformed candidate identities in draft even if each case passed. Rerun on one committed checkout. Preserve the replay seed, observed counts and elapsed time in Evidence. Review output for secrets and machine paths before publication.

## Statuses

| Status | Use when |
|---|---|
| `draft` | Evidence is still being gathered |
| `complete` | Every test case ran on the named candidate and the evidence is recorded |
| `blocked` | Verification could not run or finish; Bugs / Follow-ups says what blocks it |
| `superseded` | A later dated report replaces this one; link it in Bugs / Follow-ups |

Only `complete` reports satisfy the before-PR rule and the spoke preflight.

## Updating a Report

Rerun verification after any edit that affects runtime, as verify-local-app requires. Then:

- **Same date:** read the existing report and replace it with `--overwrite`, naming the new candidate. List the superseded candidate SHAs and why they were rerun in Bugs / Follow-ups. The earlier text stays in Git history.
- **Later date:** save a new dated report for the new candidate. Set the old report's status to `superseded` with a link to the new one, and publish both.

## Record While You Run

Capture evidence as you exercise the candidate instead of transcribing it afterwards. Each call runs one case and appends it to a JSON-lines evidence file in your scratch folder, masking secret headers and common token shapes:

```powershell
python .agents/skills/write-test-report/scripts/record_run.py http --evidence $evidence --case 'Health is UP' --ac AC-1 --checkout <candidate checkout> --url http://127.0.0.1:<port>/actuator/health --expect-text '"UP"'
python .agents/skills/write-test-report/scripts/record_run.py run --evidence $evidence --case 'CLI prints version' --ac AC-2 --cwd <candidate checkout> -- <command> <arguments>
python .agents/skills/write-test-report/scripts/record_run.py render --evidence $evidence --title '<Change>' --story '<issue or request>' --branch <branch> --project <slug> --env 'Database=test' --cleanup '<observed cleanup>' --plan <plan> > $reportDraftPath
```

`http` passes on a status below 400 unless `--expect-status` is given, plus `--expect-text` when set; `run` passes on exit code 0 unless `--expect-exit` is given. Repeat `--ac AC-N` to tag a case with the plan acceptance criteria it proves. Each prints `[pass]` or `[FAIL]` and exits 0 or 1. `render` writes every report section with fenced Data Sent and Response Received blocks, prints any `--ac` tags in `Pass / Fail` and `Test Cases`, sets `complete` only when every case passed (otherwise `draft`, listing the failures), and names the candidate commit of the checkout. Review and add judgement (test case descriptions, cleanup, follow-ups) before saving.

## Save

Save complete Markdown with `--body-file` (no shell quoting) or on stdin:

```powershell
python .agents/skills/write-test-report/scripts/save_test_report.py --root . --title 'Require explicit JWT secret' --body-file $reportDraftPath
```

Or on stdin:

```powershell
Get-Content -Raw -LiteralPath $reportDraftPath | python .agents/skills/write-test-report/scripts/save_test_report.py --root . --title 'Require explicit JWT secret'
```

`--title` names the change and becomes the filename slug, `docs/test-reports/YYYY-MM-DD-HH-MM-<project>-<slug>.md`, where `HH-MM` is the local time the report is first saved; the project comes from the report's Project section and is not repeated when the title already starts with it. A new report must name `builder`, a registered spoke or an active project from spokes.json; the helper refuses anything else. `--date` (`YYYY-MM-DD`) defaults to today's local date and `--time` (`HH:MM`) to the current local time. The helper validates before writing and refuses an existing file unless `--overwrite` intentionally replaces a report you have read; it finds the report with the same date and title whatever time its name carries.

## Validate

```powershell
python .agents/skills/write-test-report/scripts/validate_test_report.py --plan docs/implementation-plans/YYYY-MM-DD-HH-MM-project-title.md docs/test-reports/YYYY-MM-DD-HH-MM-project-title.md
```

For full-loop delivery, pass `--plan <plan>` to render and validate. For fast-track delivery, pass `--criteria-count N` to render and spoke preflight. Only standalone reports outside delivery can omit coverage scope. Record native checks with their own passing cases alongside runtime proof. Each criterion must appear on a numbered case and the matching PASS row. A follow-up records a gap and cannot prove coverage. Check the actual outputs before publication.

Structural validity does not prove the evidence supports the claim. AGENTS.md defines when runtime proof and independent verification review are required. Publish report changes through the [phase finalizer](../publish-builder-changes/references/phase-finalization.md); validation alone does not write, commit or close work.
