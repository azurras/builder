---
name: verify-local-app
description: Use when verifying any application change locally before creating a pull request, in any language or framework, or when performing authorized runtime verification or deployment.
---

# Verify Local App

Use [Write Simplified Technical English](../write-simplified-technical-english/SKILL.md) when you describe a verification result, a deployment result, or a limit of the test. Use write-verification-report to save the runtime report.

Run the application on the local machine and exercise the candidate before creating a pull request, including a draft PR. This applies to any change in an application repository, including code, configuration, dependencies, UI and documentation. Use the repository's native tools and executable entrypoint, regardless of language or framework. Passing unit tests, a build, CI, a remote preview or an already-running older revision do not replace local candidate execution.

For standalone documentation, skills or other work with no runnable application, record the concrete reason application execution does not apply and run appropriate native checks before publication. Use the reviewed native reason in the spec Proof Mode and omit --report at preflight. A change that touches application code, configuration or dependencies never qualifies. For a library, exercise the change through a runnable local consumer or integration harness.

Choose verification-only or verification-plus-deployment from existing task authority. Local testing does not authorize production deployment; do not ask again when deployment is already authorized. Planning and review-only requests remain within their scope.

## Preflight Before Tests or Startup

1. Read repository instructions and relevant build, run, test and deployment configuration. Inspect Git state and preserve unrelated work. Identify the candidate revision, required runtime/dependencies, local commands, production processes and resources.
2. Before database-backed tests or startup, verify the effective target, environment overrides and access permissions. Use an isolated test database and an isolated role where the engine supports roles; for embedded databases, verify the owned test-file path and filesystem access. Prevent the candidate from accessing production data. Builder-coordinated MongoDB/PostgreSQL work uses database `test` only, with a PostgreSQL test role isolated from production. Port isolation does not imply data isolation. Never test against live development, staging or production data. Prove isolation twice: before startup, resolve the effective connection settings from the active profile file plus every environment override and confirm the database name and role; after startup, read the connection the candidate actually opened, from its startup log or a read-only query through the same settings (`db.getName()` in MongoDB; `SELECT current_database(), current_user` in PostgreSQL).
3. If isolation cannot be verified, stop dependent execution and resolve configuration. Treat a run as database-free only when inspected code/configuration proves no connection occurs. Record sanitized evidence without credentials.
4. Never modify database data directly, even in the isolated test database: no shell, client, script, migration or ORM writes outside the application. Perform every add, update and delete through the application's endpoints. When no endpoint covers the needed fixture or cleanup, you may add temporary seed and delete endpoints restricted to the test configuration; remove them before creating the PR and record their use. Direct reads to inspect results are allowed.
5. Isolate enabled jobs, queues, external integrations, files and storage from live state. Use a free non-production port only for applications that listen on a port (ask the OS for one: `python -c "import socket; s = socket.socket(); s.bind(('127.0.0.1', 0)); print(s.getsockname()[1])"`), and confirm nothing else listens there; use isolated inputs, directories, queues or device settings for other runtimes. Keep production running. Resolve missing dependencies through the supported setup before running the candidate.
6. When the isolated environment cannot reach readiness (missing schema, migration state, seed data or a state that a startup guard requires), fix the isolated setup yourself. Recreate a fresh test database so the application's own migrations build it, add test-profile configuration or test-only seed endpoints, or deliver the setup fix as its own change. Do not mark the candidate blocked while you wait for someone else to supply a fixture. Never satisfy a guard by writing fake state or by pointing at non-test data.

## Replay user workflows

After preflight, inspect the project's native tests and feature map. A feature map names user actions, prerequisites, inputs and observable results. For repeated checks, store the driver and map with the project's tests. Keep shared tools in Builder. A driver can operate a browser, desktop, service or CLI. It must verify the actual state, return a distinct exit code on failure and clean up its own resources.

Use [verify_features.py](scripts/verify_features.py) with a reviewed map. The [Builder example](references/builder.json) exercises local spoke discovery. From a clean committed Builder checkout, use a fresh scratch path.

```powershell
$runner = '.agents/skills/verify-local-app/scripts/verify_features.py'
$map = '.agents/skills/verify-local-app/references/builder.json'
$evidence = Join-Path ([IO.Path]::GetTempPath()) ([IO.Path]::GetRandomFileName())
python $runner list --map $map
python $runner run --map $map --feature spoke-discovery --checkout . --seed 42 --ac AC-2 --evidence $evidence -- python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py
```

- Use the actual spec IDs for each group of cases. Each supplied ID applies to every selected case. Omit the feature option for all groups with the same coverage. Render the JSONL with [write-verification-report](../write-verification-report/SKILL.md).
- Each key names a feature. Each case has a unique name in that feature, kind (happy, negative, boundary or regression), args (strings appended to the driver), exit (0 to 255) and contains (literal stdout or stderr fragment). State prerequisites next to the driver. Each case has 60 seconds. Use independent cases. Put ordered steps inside a driver. Review maps as executable inputs. Never pass secrets, a shell interpreter for command strings or untrusted arguments. Ensure the driver stops child processes on timeout.
- Exit 0 means all cases matched. Exit 1 means a mismatch. Exit 2 means invalid input or an interrupted check. Inspect recorded failures before retrying. Use the same map, Python version, driver, candidate and seed for replay. Keep each run separate. A seed permutes cases. Use generated inputs or model traces inside the driver to explore additional states.
- When behavior changes, compare the map with the source and a live isolated run. Confirm expected changes against the request before updating the map. Preserve the smallest counterexample as a regression. This check complements the full checklist below.

## Verify Before Creating the PR

1. Run targeted unit tests during iteration. Run normal incremental build and test checks (without `--rerun-tasks`) for the final candidate unless build scripts, plugins, or dependency locks changed. Do not repeat an identical full test suite after an unchanged commit.
   For Python projects across sibling worker worktrees, reuse the `shared_venv_dir` (`<worktrees-root>/.venv`) reported by `manage_spoke_repositories.py create-worktree`. Run `pip install -r ...` only when the venv is missing or when the `requirements.txt` SHA-256 marker differs. Serialize first-time creation or upgrades before worker fan-out.
2. Start or invoke the application locally with explicit test configuration using its documented command. When the repository ships its own candidate start and stop scripts, use them. Otherwise, follow its documented commands. This may be a web server, desktop application, CLI or worker. Keep the process/session handle, command, working directory, candidate revision/artifact and log location. Start background helpers hidden on Windows unless a visible window was requested or is required for the application being tested. Write logs to a temporary or scratch directory outside the repository, never to tracked paths.

   ```powershell
   $candidate = Start-Process -FilePath <executable> -ArgumentList <arguments> -WorkingDirectory <checkout> -WindowStyle Hidden -PassThru -RedirectStandardOutput <log-dir>\candidate.out.log -RedirectStandardError <log-dir>\candidate.err.log
   $candidate.Id
   ```

   ```bash
   setsid <command> > <log-dir>/candidate.log 2>&1 < /dev/null &
   echo $!
   ```
3. For long-running applications, use a bounded startup deadline and verify meaningful readiness: an expected health response, usable window or successful worker fixture. For short-lived commands, inspect the exit status and expected output or artifact. An arbitrary HTTP response, login redirect or error page is not proof of health.
4. **Exercise the changed behavior (Behavioral Verification Checklist).** Complete every applicable item below and record the URL/port, CLI invocation, UI action or worker input; sanitized inputs; expected/actual status, output and side effects; and pass/fail results.
   - **Spec `AC-N` coverage:** Exercise every runtime-applicable acceptance criterion from the reviewed spec and tag each recorded case with its `AC-N` (for example `--ac AC-1` in `record_run.py`). For application documentation-only changes, verify startup, a representative existing flow and changed run instructions where relevant.
   - **Happy path plus negative and error paths:** For each changed behavior, test at least one invalid input, missing permission or authentication boundary, or failure mode rather than only `200 OK` happy paths.
   - **Reproduce before fix (bug fixes):** For bug fixes, capture the failing behavior on the base commit or prove a focused regression test fails before the fix, then confirm the fix on the candidate.
   - **Logs and persisted side effects:** Inspect `candidate.out.log` and `candidate.err.log` for unexpected warnings, exceptions or stack traces during the run. After mutating flows, verify persisted database, file or queue state through read-only inspection.
   - **Real browser UI verification (web changes):** For web UI changes, exercise the rendered application in a real browser—checking interactive user flows, rendered DOM state, browser console errors, failed network requests (`4xx`/`5xx`) and responsive layout—instead of relying only on HTTP status checks.

   When behavior must match production, as in a refactor, compare responses with `python .agents/skills/verify-local-app/scripts/compare_responses.py`:
   - `same --candidate <url> --reference <production url> --expect-status <n>` requires the same status and body. It ignores a top-level `timestamp`, and `--ignore-field` changes which fields are ignored.
   - `shape --url <url> --expected-file <saved json>` compares JSON keys and types, not values.

   Both take `--accept`. Both also send a non-default User-Agent, because some edges refuse Python's own. Send production read-only GETs only. Record each comparison with write-verification-report's `record_run.py run`.
5. **Break It / Edge-Case Pass.** Before stopping the candidate and requesting the applicable independent review, run a dedicated adversarial pass (assigned to an independent verifier agent when available) to challenge the candidate beyond the implementer's happy path:
   - **Boundary and malformed inputs:** Test empty, missing, oversized, unexpected-type, and duplicate or idempotent retry inputs.
   - **Persistence across restart or reload:** Confirm state survives an application restart or browser page reload when persistence is part of the contract.
   - **Adjacent regressions:** Exercise neighboring flows that share the same route, middleware, schema, configuration or script.
   Record every discovered failure or intentional gap in the verification report's `Bugs / Follow-ups` section.
6. Stop only candidate processes and helpers owned by this verification session, including on failure. Launchers such as Gradle, npm or shells start child processes, so stop the recorded process tree: `taskkill /PID <id> /T /F` on Windows, or `kill -- -<id>` for the process group `setsid` created. Then confirm the port is free and no child remains. Clean up session-owned fixtures using verified paths, deleting database fixtures through endpoints. Remove temporary seed and delete endpoints, then rerun affected checks. Save runtime evidence with write-verification-report when working through Builder, validate the local report against the spec and obtain independent review of the implementation and evidence together before creating the PR.
7. **Rerun rule.** Confirm the evidence covers the candidate being proposed. After edits affecting behavior, build, configuration or dependencies, rerun the affected checks and local execution before PR creation or updating an existing PR. Reuse unaffected evidence only when its identity and relevance remain verified.
8. **Before-PR rule.** Create the PR, including a draft, only after required automated checks, local execution, behavioral checks, Break It pass, combined independent review and cleanup pass. Include the preflight evidence summary in the PR. If startup or verification fails or cannot run, resolve the prerequisite and record the blocker; do not open a draft PR to defer proof to CI. If the PR already exists, complete missing local verification before further publication or merge. Verification-only scope ends without production deployment.

## Authorized Deployment

Proceed only when deployment is already authorized and candidate verification passed.

1. Identify the supported deployment pipeline, script or service manager and its protected procedure from the repository's own instructions; for a spoke, its AGENTS.md and README own the deployment commands. Confirm the merged revision/artifact and required CI gates. Do not replace managed deployment with an ad hoc development command or PID kill.
2. Record the current artifact/configuration, tested recovery path, backup prerequisites for data/schema changes and bounded success/failure criteria before mutation. Preserve protected permissions and redact secrets. Resolve unknown deployment or recovery prerequisites first.
3. Let the supported supervisor own process rotation. For a documented unmanaged process, follow its exact stop/start/rollback procedure; port ownership alone is insufficient authority.
4. Verify service/process state, expected listener when applicable, meaningful readiness, deployed identity and changed production behavior through authorized non-destructive checks. Do not write test fixtures into production.
5. On failure, follow the established rollback and verify restoration. Stop repeated restart attempts; report the failed checks and actual recovery state. Request only genuinely missing authority or access.

## Known Environment Fixes

- **Gradle on Java 25 fails before any task runs** in an agent shell with "A new daemon was started but could not be connected to" or a Unix domain socket bind error under `%TEMP%`. The cause is that the JDK cannot create its NIO sockets in the sandboxed temp folder.
  - Use the repository's own Gradle wrapper script when its instructions name one.
  - Otherwise, set `JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir=C:\Temp\jdk-unix-sockets` for that Gradle command only, after creating the folder. The Gradle daemon and the test JVMs it forks inherit it.
  - `GRADLE_OPTS` alone does not work, because it reaches only the Gradle client.
  - A shorter `TEMP` does not help.
  - Avoid setting `JAVA_TOOL_OPTIONS` user-wide, because it changes every Java program.

## Completion Evidence

Record automated results, effective resource isolation, candidate identity, local command/environment, exact runtime inputs and outputs, and cleanup. Identify when local verification passed relative to PR creation. For authorized deployment also record the mechanism/result, production health, deployed identity and any rollback outcome. Never describe missing or failed execution as passing verification.
