# Check the Linux image in CI: Test Report

## Story/Issue

[Linux migration plan, Task 3](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).

## Branch

`codex/linux-image-ci-20261202` at `338b07d0461511c2c1be57cbb65ff60c38095ac4`.

## Pass / Fail

> [!TIP]
> **2 of 2 passed** on candidate `338b07d`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Linux workflow command | ✅ PASS | The committed command built the image and verified its metadata and UID. |
| 2 | Candidate runtime | ✅ PASS | Actuator reported the candidate revision and UP. Home and Back Office markup loaded. |

## Test Cases

1. Run the committed CI shell step in the rehearsal guest. Check its image revision and user assertions.
2. Start that image against disposable MongoDB. Probe the home and admin pages and the actuator endpoints.

## App / Environment

| Setting | Value |
|---|---|
| Guest | Ubuntu 24.04.5 LTS |
| Runtime | Docker Engine 29.10.1 and pinned Java 25 images |
| Database | Disposable loopback MongoDB 8.3.2 in a dedicated internal Docker namespace |
| App | Exact test profile in a read-only container with scheduling disabled |

## Local Run Details

- **Local command:** Run the Bash body of the committed Build and verify Linux image step under Bash with errexit and pipefail. Start the resulting image with the guest image verification harness.
- **Working directory:** Guest checkout of commit 338b07d.
- **Logs:** Docker build output and guest verification command output.
- **Cleanup:** Removed the disposable containers, network and database storage. Retained the built image.

## Data Sent

```text
Git HEAD 338b07d0461511c2c1be57cbb65ff60c38095ac4
Image tag cbelldev-ci:338b07d0461511c2c1be57cbb65ff60c38095ac4
GET /actuator/health/readiness
GET /actuator/info
GET /
GET /back-office
id -u
```

## Response Received

```text
CI step metadata checks passed
Image manifest list sha256:6f301288050c8ed28add3f4e382b31f48a689b8116ed2588cbcfc849da40995a
{"status":"UP"}
version=0.0.0-dev.338b07d0461511c2c1be57cbb65ff60c38095ac4
10001
Rehearsal image passed startup, revision, home, Back Office markup and non-root checks
```

## Evidence

- The independent reviewer found zero blockers on workflow blob d0ec43dd7bceb4754363fa0006cc08dc5f1d7326.
- The workflow preserves the existing Windows job. The Linux run in this report used the rehearsal VM. GitHub-hosted runner results follow in the PR.

## Bugs / Follow-ups

The workflow verifies the built image. Full Linux feature parity and production container cutover remain separate.

## Document Status

complete

## Project

christopherbell-dev
