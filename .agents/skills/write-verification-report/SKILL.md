---
name: write-verification-report
description: Save supplied runtime evidence or validate an existing application verification report without restarting completed verification.
---

# Write Verification Report

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) for test descriptions, expected and observed results, and follow-ups. Keep sanitized inputs and captured responses exact.

This skill owns the runtime report: its content, its candidate identity and how it is updated. verify-local-app produces the evidence; this skill records it. Create .git/builder-evidence in Builder for local reports. Use docs/verification-reports only when a permanent report is requested.

Read [report content](references/report.md), the [template](references/template.md) and the [complete example](references/example.md) before writing one.

Consume actual candidate, environment, inputs, responses, expected and actual results, and cleanup evidence. Sanitize secrets. Missing proof stays an explicit gap; do not fabricate it or restart an application merely to save a report. Further runtime work needs task authority and goes through verify-local-app.

## Candidate Identity

Use one Branch section with a single line in the form `` `branch` at `commit` `` or `` `branch` at candidate `commit` ``. Record the full lowercase commit ID from the verified checkout. Preflight requires the full SHA. A revision in a log or another section cannot identify the candidate. Keep earlier revisions in Bugs / Follow-ups. Run only a committed candidate.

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

Rerun affected verification after runtime edits. Keep one local report per candidate. For requested durable reports retain historical evidence, link superseded revisions and use the save helper with --overwrite only for authorized same-day corrections.

## Record While You Run

Capture evidence as you exercise the candidate instead of transcribing it afterwards. Each call runs one case and appends it to a JSON-lines evidence file in your scratch folder, masking secret headers and common token shapes:

```powershell
python .agents/skills/write-verification-report/scripts/record_run.py http --evidence $evidence --case 'Health is UP' --ac AC-1 --checkout <candidate checkout> --url http://127.0.0.1:<port>/actuator/health --expect-text '"UP"'
python .agents/skills/write-verification-report/scripts/record_run.py run --evidence $evidence --case 'CLI prints version' --ac AC-2 --cwd <candidate checkout> -- <command> <arguments>
python .agents/skills/write-verification-report/scripts/record_run.py render --evidence $evidence --title '<Change>' --story '<issue or request>' --branch <branch> --project <slug> --env 'Database=test' --cleanup '<observed cleanup>' --spec <spec> > $reportDraftPath
```

`http` passes on a status below 400 unless `--expect-status` is given, plus `--expect-text` when set; `run` passes on exit code 0 unless `--expect-exit` is given. Repeat `--ac AC-N` to tag a case with the spec acceptance criteria it proves. Each prints `[pass]` or `[FAIL]` and exits 0 or 1. `render` writes every report section with fenced Data Sent and Response Received blocks, prints any `--ac` tags in `Pass / Fail` and `Test Cases`, sets `complete` only when every case passed (otherwise `draft`, listing the failures), and names the candidate commit of the checkout. Review and add judgement (test case descriptions, cleanup, follow-ups) before saving.

## Save and validate

Render to .git/builder-evidence/<report>.md. Use --spec for every delivery report to bind the reviewed fingerprint and all AC IDs. Inspect and sanitize the report. Preserve its Spec line in Evidence. Add actual observations to the spec `Verification` table and set `Revision` in the spec header. Validate with `python .agents/skills/write-verification-report/scripts/validate_verification_report.py --spec <spec> <report>`. Pass `-` explicitly to read UTF-8 Markdown from stdin. Omitted, blank, or duplicate `-` arguments exit `2` immediately without reading stdin. A matching numbered PASS row and case must prove each AC. Cover native checks alongside runtime cases. Check actual behavior independently.

For explicitly requested permanent reports, call `save_verification_report.py` with `--body-file <path>` or `--stdin`, the active project, and a descriptive `--title`. Omitting both flags or passing a blank `--body-file` exits `2` immediately without reading stdin. Include the report in the final publication. Use `--criteria-count` only for standalone reports.
