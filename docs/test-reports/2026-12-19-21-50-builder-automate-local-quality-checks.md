# Automate local quality checks: Test Report

## Story/Issue
Check the shared delivery loop locally without paid services.

## Branch
`main` at candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`

## Pass / Fail

> [!TIP]
> 9 of 9 cases passed on candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Three production diagnostics [AC-1] | ✅ PASS | Expected exit code 1 |
| 2 | Corrected control [AC-1, AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 3 | Repeat local exploration [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 4 | Alternate seed [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 5 | Explicit short Branch revision [AC-4] | ✅ PASS | Expected exit code 0 |
| 6 | Matching log with stale Branch [AC-4] | ✅ PASS | Expected exit code 1 |
| 7 | Real hub with automatic seed [AC-5] | ✅ PASS | Expected exit code 0 |
| 8 | Detect broken decisions and reduce failing input [AC-2, AC-3] | ✅ PASS | Expected exit code 0 |
| 9 | Render nested delimiter and preserve full revision [AC-3, AC-4] | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Three production diagnostics** [AC-1]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --seed 42`
2. **Corrected control** [AC-1, AC-2, AC-3]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42`
3. **Repeat local exploration** [AC-2, AC-3]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42`
4. **Alternate seed** [AC-2, AC-3]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 17`
5. **Explicit short Branch revision** [AC-4]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/good --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md`
6. **Matching log with stale Branch** [AC-4]: command `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/stale --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md`
7. **Real hub with automatic seed** [AC-5]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .`
8. **Detect broken decisions and reduce failing input** [AC-2, AC-3]: command `python -B <scratch>/controls.py`
9. **Render nested delimiter and preserve full revision** [AC-3, AC-4]: command `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/inner.jsonl --title "Delimiter control" --story "Local synthetic output" --branch main --project builder --cleanup "No process remains"`

## App / Environment

| Setting | Value |
|---|---|
| Runtime | Python 3.12.6 on Windows |
| Inputs | Synthetic Python, Markdown and two disposable Git repositories with local refs. No application database. |

## Local Run Details
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --seed 42` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 17` in `<Builder>`
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/good --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md` in `<Builder>`
- **Local command:** `python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/stale --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` in `<Builder>`
- **Local command:** `python -B <scratch>/controls.py` in `<Builder>`
- **Local command:** `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/inner.jsonl --title "Delimiter control" --story "Local synthetic output" --branch main --project builder --cleanup "No process remains"` in `<Builder>`
- **Candidate identity:** `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- **Cleanup:** All CLI processes exited. Restored the control source in scratch. No service, remote fixture push or production change.

## Data Sent

### 1. Three production diagnostics

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py refresh --root <scratch>/hub --seed 42
```

### 2. Corrected control

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42
```

### 3. Repeat local exploration

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 42
```

### 4. Alternate seed

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub --seed 17
```

### 5. Explicit short Branch revision

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/good --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 6. Matching log with stale Branch

```text
python .agents/skills/publish-spoke-changes/scripts/preflight_spoke_pr.py --root <scratch>/stale --spoke site-dev --path <scratch>/site --report docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 7. Real hub with automatic seed

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .
```

### 8. Detect broken decisions and reduce failing input

```text
python -B <scratch>/controls.py
```

### 9. Render nested delimiter and preserve full revision

```text
python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/inner.jsonl --title "Delimiter control" --story "Local synthetic output" --branch main --project builder --cleanup "No process remains"
```

## Response Received

### 1. Three production diagnostics

```text
exit code: 1
--- stdout ---
Local quality checks: {"generated": 128, "seed": 42, "states": 63, "transitions": 630}
Updated indexes:
<scratch>\hub\docs\implementation-plans\index.md
<scratch>\hub\docs\test-reports\index.md
<scratch>\hub\docs\session-memory\index.md
Errors:
- <scratch>\hub\.agents\lib\sample.py:1: mutable default. Construct a fresh collection inside the function.
- <scratch>\hub\.agents\lib\sample.py:2: assert disappears under -O. Raise an explicit error for the failed condition.
- <scratch>\hub\.agents\lib\sample.py:5: discarded exception. Catch the expected error and preserve its cause.
```

### 2. Corrected control

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 42, "states": 63, "transitions": 630}
Hub indexes are current.
Hub state validation passed.
```

### 3. Repeat local exploration

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 42, "states": 63, "transitions": 630}
Hub indexes are current.
Hub state validation passed.
```

### 4. Alternate seed

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 17, "states": 63, "transitions": 630}
Hub indexes are current.
Hub state validation passed.
```

### 5. Explicit short Branch revision

```text
exit code: 0
--- stdout ---
[pass] checkout: <scratch>\site with origin matching https://github.com/example/site.dev.git
[pass] branch: codex/footer-20261004
[pass] committed candidate: no modified or staged tracked files
[pass] commits ahead: 1 commit(s) ahead of origin/main
[pass] report: docs/test-reports/2026-10-04-sample-runtime-verification.md is a complete report
[pass] report project: report predates the Project section
[pass] report published: identical on Builder origin/main
[pass] report names candidate: report names 2a30041

Candidate 2a30041085083ef326d9f9cd8c8349cf440615a2 is ready. Add to the pull request body:

## Local Verification
Runtime report for candidate `2a30041`: https://github.com/example/builder/blob/main/docs/test-reports/2026-10-04-sample-runtime-verification.md
```

### 6. Matching log with stale Branch

```text
exit code: 1
--- stdout ---
[pass] checkout: <scratch>\site with origin matching https://github.com/example/site.dev.git
[pass] branch: codex/footer-20261004
[pass] committed candidate: no modified or staged tracked files
[pass] commits ahead: 1 commit(s) ahead of origin/main
[pass] report: docs/test-reports/2026-10-04-sample-runtime-verification.md is a complete report
[pass] report project: report predates the Project section
[pass] report published: identical on Builder origin/main
[FAIL] report names candidate: report does not name candidate 2a30041 in one Branch section. Use `branch` at `commit`.
Preflight failed; do not push or open the pull request until every check passes.
```

### 7. Real hub with automatic seed

```text
exit code: 0
--- stdout ---
Local quality checks: {"generated": 128, "seed": 2059846332, "states": 63, "transitions": 630}
Hub indexes are current.
Warnings:
- <Builder>\docs\implementation-plans\2026-07-08-complete-christopherbell-dev-issues-1105-1109.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1090-production-jwt-secret-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1091-trusted-client-ip-resolution.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1092-request-body-size-enforcement.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1093-password-reset-token-logging.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1094-generic-controller-exception-fallback.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1095-endpoint-aware-rate-limits.md: historical implementation plan predates the quality schema
- <Builder>\docs\implementation-plans\2026-07-09-issue-1096-bean-validation-request-dto.md: historical implementation plan predates the quality schema
Hub state validation passed.
```

### 8. Detect broken decisions and reduce failing input

`````text
exit code: 0
--- stdout ---
completion expected False after [["abc1234", false], ["abc1234", true]]
seed 42, example 1: evidence fence failed for '````'
`````

### 9. Render nested delimiter and preserve full revision

<details><summary>64 lines</summary>

```````````text
exit code: 0
--- stdout ---
# Delimiter control: Test Report

## Story/Issue
Local synthetic output

## Branch
`main` at candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`

## Pass / Fail

> [!TIP]
> 1 of 1 cases passed on candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Heading in command output [AC-3] | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Heading in command output** [AC-3]: command `python -c "print(chr(96)*9);print('## Branch');print('foreign')"`

## App / Environment

| Setting | Value |
|---|---|
| Environment | Local machine |

## Local Run Details
- **Local command:** `python -c "print(chr(96)*9);print('## Branch');print('foreign')"` in `<Builder>`
- **Candidate identity:** `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- **Cleanup:** No process remains

## Data Sent

### 1. Heading in command output

```text
python -c "print(chr(96)*9);print('## Branch');print('foreign')"
```

## Response Received

### 1. Heading in command output

``````````text
exit code: 0
--- stdout ---
`````````
## Branch
foreign
``````````

## Evidence
- Case 1 started 2026-12-19T21:50:33-06:00, took 15 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
```````````

</details>

## Evidence

- [Plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-19-21-43-builder-automate-local-quality-checks.md). The scratch hub had an empty registry and one source file. The original function had a list default, an assert and a pass under except Exception. The corrected control used a None default and returned a fresh list.
- Seeds 42 and 17 exercised generated fragments. The native replay test compared inputs directly. Each traversal checked 63 reachable implementation and reference state pairs with 630 transitions. The alphabet combines two verdicts with five revision examples. These results cover this model only.
- For cases 5 and 6 the fixture used local Git refs and no fetch. The good report named the candidate prefix in Branch. The stale report used 0000000 in Branch and the correct full ID inside fenced output. Only the good report passed.
- Case 8 used a local probe that reset the prior pass flag and another that selected only three or four backticks. I checked the reported two-step failure and reduced delimiter. Case 9 printed nine backticks followed by a fake Branch heading and foreign. The renderer kept the text within a longer fence and preserved the real full revision.
- I inspected exit codes, stdout, stderr, generated evidence and Git status. Only the fixture refresh wrote indexes. The checkout remained clean. The checks use no browser, server or external service. All 220 native tests across 19 files passed. Historical warnings are unchanged. See the plan for publication readback.
- Case 1 started 2026-12-19T21:50:23-06:00, took 296 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 2 started 2026-12-19T21:50:24-06:00, took 328 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 3 started 2026-12-19T21:50:24-06:00, took 296 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 4 started 2026-12-19T21:50:25-06:00, took 264 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 5 started 2026-12-19T21:50:25-06:00, took 250 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 6 started 2026-12-19T21:50:25-06:00, took 218 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 7 started 2026-12-19T21:50:26-06:00, took 2092 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 8 started 2026-12-19T21:50:33-06:00, took 94 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`
- Case 9 started 2026-12-19T21:50:33-06:00, took 108 ms, candidate `8b3f3f15b56a5dbebb6f83f4545c7afb32388545`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
