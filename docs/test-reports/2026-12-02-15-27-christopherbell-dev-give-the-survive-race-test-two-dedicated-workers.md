# Give the Survive race test two dedicated workers: Test Report

## Story/Issue

[Linux production migration, Task 3](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).

## Branch

`codex/linux-survive-fixture-20261202` at `693f2439e07a5215246a6117d6b1dc54c2305121`.

## Pass / Fail

> [!TIP]
> **2 of 2 passed** on candidate `693f243`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Java suite on two CPUs | ✅ PASS | Both workers reached the fixture latch and the suite completed without a failure. |
| 2 | Committed Linux image smoke | ✅ PASS | The image reported the exact revision and readiness UP. |

## Test Cases

1. Run the library and website Java suites on the two-CPU guest with the default common-pool settings. Verify the race still requires one success, one conflict and one durable write.
2. Build the image from the same Git commit. Start it with disposable MongoDB and check health, release identity, home, Back Office markup and runtime user.

## App / Environment

| Setting | Value |
|---|---|
| Guest | Ubuntu 24.04.5 LTS, two vCPUs |
| Runtime | Docker Engine 29.10.1 and pinned Java 25 images |
| Database | Disposable MongoDB 8.3.2 in an internal test namespace |

## Local Run Details

- **Local command:** `./gradlew --no-daemon --console=plain -PreleaseVersion=0.0.0-dev.693f2439e07a5215246a6117d6b1dc54c2305121 :cbell-lib:test :website:test`
- **Image command:** `bash ops/production/linux/build-image.sh cbelldev-survive-fixture:693f2439e07a5215246a6117d6b1dc54c2305121`
- **Base URL:** http://127.0.0.1:8080 inside the private test namespace.
- **Working directory:** Clean detached guest checkout of candidate 693f243.
- **Logs:** Guest native build log and image smoke command output.
- **Cleanup:** Disposable containers, private network and database state removed.

## Data Sent

```text
Two CPUs, no common-pool override
Git HEAD 693f2439e07a5215246a6117d6b1dc54c2305121
GET /actuator/health/readiness
GET /actuator/info
GET /
GET /back-office
id -u
```

## Response Received

```text
SavedSurviveServiceTest > competingProcessesCannotOverwriteAnAcknowledgedMove() PASSED
BUILD SUCCESSFUL in 2m 27s
{"status":"UP"}
version=0.0.0-dev.693f2439e07a5215246a6117d6b1dc54c2305121
10001
Rehearsal image passed startup, revision, home, Back Office markup and non-root checks
```

## Evidence

- The independent reviewer found zero blockers on fixture blob 4e4e74f266fdf69ac88fc39c6d78fbfe14e5191f. The same blob is in the rebased candidate.
- The earlier two-CPU run failed at the shared-executor latch. This committed candidate passed without a JVM override.

## Bugs / Follow-ups

None for the fixture change. Full workload and feature parity remain part of the migration plan.

## Document Status

complete

## Project

christopherbell-dev
