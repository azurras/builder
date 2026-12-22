# Enforce skill import boundaries: Test Report

## Story/Issue
Check the shared library rule and replay compatibility.

## Branch
`main` at candidate `6c06fa7`

## Pass / Fail

> [!TIP]
> 6 of 6 cases passed on candidate `6c06fa7`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Shared module allowed [AC-1] | ✅ PASS | Expected exit code 0 |
| 2 | Cross-skill script import rejected [AC-1] | ✅ PASS | Expected exit code 1 |
| 3 | Hub CLI after repair [AC-1] | ✅ PASS | Expected exit code 0 |
| 4 | Run discovery map [AC-2] | ✅ PASS | Expected exit code 0 |
| 5 | Render real replay observations [AC-2] | ✅ PASS | Expected exit code 0 |
| 6 | Validate committed hub [AC-3] | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Shared module allowed** [AC-1]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture`
2. **Cross-skill script import rejected** [AC-1]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture`
3. **Hub CLI after repair** [AC-1]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture`
4. **Run discovery map** [AC-2]: command `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --checkout . --seed 42 --ac AC-2 --evidence <scratch>/arch-replay.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py`
5. **Render real replay observations** [AC-2]: command `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/arch-replay.jsonl --title Discovery --story "Replay discovery" --project builder --branch main --cleanup "Read-only CLI exited"`
6. **Validate committed hub** [AC-3]: command `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .`

## App / Environment

| Setting | Value |
|---|---|
| Runtime | Python 3.12.6 on Windows |
| Storage | Temporary hub and JSONL. No service or database. |

## Local Run Details
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture` in `<Builder>`
- **Local command:** `python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --checkout . --seed 42 --ac AC-2 --evidence <scratch>/arch-replay.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py` in `<Builder>`
- **Local command:** `python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/arch-replay.jsonl --title Discovery --story "Replay discovery" --project builder --branch main --cleanup "Read-only CLI exited"` in `<Builder>`
- **Local command:** `python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .` in `<Builder>`
- **Candidate identity:** `6c06fa7`
- **Cleanup:** All commands exited. Restored the valid import in scratch. No service or application data changed.

## Data Sent

### 1. Shared module allowed

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture
```

### 2. Cross-skill script import rejected

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture
```

### 3. Hub CLI after repair

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root <scratch>/hub-fixture
```

### 4. Run discovery map

```text
python .agents/skills/verify-local-app/scripts/verify_features.py run --map .agents/skills/verify-local-app/references/builder.json --checkout . --seed 42 --ac AC-2 --evidence <scratch>/arch-replay.jsonl -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

### 5. Render real replay observations

```text
python .agents/skills/write-test-report/scripts/record_run.py render --evidence <scratch>/arch-replay.jsonl --title Discovery --story "Replay discovery" --project builder --branch main --cleanup "Read-only CLI exited"
```

### 6. Validate committed hub

```text
python .agents/skills/publish-builder-changes/scripts/check_hub.py check --root .
```

## Response Received

### 1. Shared module allowed

```text
exit code: 0
--- stdout ---
Hub indexes are current.
Hub state validation passed.
```

### 2. Cross-skill script import rejected

```text
exit code: 1
--- stdout ---
Hub indexes are current.
Errors:
- <scratch>\hub-fixture\.agents\skills\verify-local-app\scripts\verify_features.py:1: import of skill script record_run. Move shared code to .agents/lib or rename the script if its name conflicts with a package.
```

### 3. Hub CLI after repair

```text
exit code: 0
--- stdout ---
Hub indexes are current.
Hub state validation passed.
```

### 4. Run discovery map

```text
exit code: 0
--- stdout ---
[pass] spoke-discovery / missing project (boundary, seed 42)
[pass] spoke-discovery / registered projects (happy, seed 42)
[pass] spoke-discovery / unknown project (negative, seed 42)
{"candidate": "6c06fa70482da1deb0a3db294d0ba23aa346c53d", "cases_by_kind": {"boundary": 1, "happy": 1, "negative": 1}, "elapsed_ms": 217, "failed": 0, "passed": 3, "seed": 42}
```

### 5. Render real replay observations

<details><summary>111 lines</summary>

````text
exit code: 0
--- stdout ---
# Discovery: Test Report

## Story/Issue
Replay discovery

## Branch
`main` at candidate `6c06fa7`

## Pass / Fail

> [!TIP]
> 3 of 3 cases passed on candidate `6c06fa7`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | spoke-discovery / missing project (boundary, seed 42) [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'locate requires --spoke' |
| 2 | spoke-discovery / registered projects (happy, seed 42) [AC-2] | ✅ PASS | Expected exit code 0 and output containing 'christopherbell-dev' |
| 3 | spoke-discovery / unknown project (negative, seed 42) [AC-2] | ✅ PASS | Expected exit code 2 and output containing 'Unknown spoke' |

## Test Cases
1. **spoke-discovery / missing project (boundary, seed 42)** [AC-2]: command `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate`
2. **spoke-discovery / registered projects (happy, seed 42)** [AC-2]: command `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py list`
3. **spoke-discovery / unknown project (negative, seed 42)** [AC-2]: command `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate --spoke invalid-example`

## App / Environment

| Setting | Value |
|---|---|
| Environment | Local machine |

## Local Run Details
- **Local command:** `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate` in `<Builder>`
- **Local command:** `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py list` in `<Builder>`
- **Local command:** `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate --spoke invalid-example` in `<Builder>`
- **Candidate identity:** `6c06fa7`
- **Cleanup:** Read-only CLI exited

## Data Sent

### 1. spoke-discovery / missing project (boundary, seed 42)

```text
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate
```

### 2. spoke-discovery / registered projects (happy, seed 42)

```text
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py list
```

### 3. spoke-discovery / unknown project (negative, seed 42)

```text
python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py locate --spoke invalid-example
```

## Response Received

### 1. spoke-discovery / missing project (boundary, seed 42)

```text
exit code: 2
--- stdout ---

--- stderr ---
usage: manage_spoke_repositories.py [-h] [--spoke SPOKE | --path PATH]
                                    [--root ROOT] [--project PROJECT]
                                    [--name NAME] [--repository REPOSITORY]
                                    [--description DESCRIPTION]
                                    [--default-branch DEFAULT_BRANCH]
                                    [--dry-run] [--min-age-days MIN_AGE_DAYS]
                                    [--pull-requests]
                                    [{inspect,snapshot,list,register,locate,clone,prune-worktrees}]
manage_spoke_repositories.py: error: locate requires --spoke
```

### 2. spoke-discovery / registered projects (happy, seed 42)

```text
exit code: 0
--- stdout ---
christopherbell-dev	christopherbell.dev	https://github.com/azurras/christopherbell.dev.git	<workspace>\christopherbell.dev (sibling of Builder, present)
x-spam-sieve	x-spam-sieve	https://github.com/azurras/x-spam-sieve.git	<workspace>\x-spam-sieve (sibling of Builder, missing)
```

### 3. spoke-discovery / unknown project (negative, seed 42)

```text
exit code: 2
--- stdout ---

--- stderr ---
Unknown spoke 'invalid-example'; registered spokes: christopherbell-dev, x-spam-sieve
```

## Evidence
- Case 1 started 2026-12-19T21:40:06-06:00, took 79 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 2 started 2026-12-19T21:40:06-06:00, took 77 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 3 started 2026-12-19T21:40:06-06:00, took 61 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
````

</details>

### 6. Validate committed hub

```text
exit code: 0
--- stdout ---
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

## Evidence

- [Plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-19-21-37-builder-enforce-skill-import-boundaries.md). The isolated hub contained two script fixtures. The record_run module raises an exception if executed. The validator parsed the source without executing it.
- In cases 1 and 3 the verification script imported record_command from runtime_evidence. In case 2 it imported the same name from record_run. I checked the nonzero exit, file, line and repair instruction. The valid control passed again.
- The committed CLI ran three scenarios with seed 42 in 217 ms of driver time. The recorder rendered all three cases as complete for the same revision. I inspected stdout, stderr, the generated JSONL and Git status. The checkout stayed clean. The commands have no browser interface.
- All 211 native tests across 18 files passed, including redaction and import fixtures. The hub emitted only the historical plan warnings. See the plan for remote readback.
- Case 1 started 2026-12-19T21:40:04-06:00, took 233 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 2 started 2026-12-19T21:40:05-06:00, took 219 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 3 started 2026-12-19T21:40:05-06:00, took 250 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 4 started 2026-12-19T21:40:05-06:00, took 562 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 5 started 2026-12-19T21:40:06-06:00, took 94 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`
- Case 6 started 2026-12-19T21:40:06-06:00, took 2000 ms, candidate `6c06fa70482da1deb0a3db294d0ba23aa346c53d`

## Bugs / Follow-ups
None

## Document Status
complete

## Project
builder
