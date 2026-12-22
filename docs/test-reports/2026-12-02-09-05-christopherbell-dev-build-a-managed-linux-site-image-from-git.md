# Build a managed Linux site image from Git: Test Report

## Story/Issue

[Linux production migration, Task 3](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-11-30-09-41-christopherbell-dev-move-production-to-linux-containers.md).

## Branch

`codex/linux-production-image-20261202` at `6127aa870726b6e27bb845f8c0a7c8db663ccaa6`.

## Pass / Fail

> [!TIP]
> **4 of 4 passed** on candidate `6127aa8`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Build from the committed tree | ✅ PASS | Linux Gradle built the JAR and Docker labeled the image with the resolved commit. |
| 2 | Build context exclusions | ✅ PASS | Docker included source trees and omitted the generated and environment sentinel files. |
| 3 | Container startup | ✅ PASS | Readiness, exact actuator SHA, home, admin markup and non-root identity passed. |
| 4 | Managed metadata guard | ✅ PASS | Missing and mismatched metadata blocked startup before test collections were written. |

## Test Cases

1. Build from the committed Git object while the guest checkout contains a deliberately invalid local Gradle edit.
2. Probe Docker context rules with harmless module build-output and environment sentinel files.
3. Start the committed image with exact test profile and disposable loopback MongoDB.
4. Run the same image with an empty working directory and a mismatched release file.

## App / Environment

| Setting | Value |
|---|---|
| OS | Ubuntu 24.04.5 LTS Hyper-V rehearsal guest |
| Runtime | Docker Engine 29.10.1 and pinned Java 25 build and runtime images |
| Database | Disposable MongoDB 8.3.2, database test, loopback port 27029 in a dedicated internal Docker namespace |
| App | Read-only container with a temporary filesystem and scheduling disabled |

## Local Run Details

- **Local command:** `bash ops/production/linux/build-image.sh cbelldev-linux-candidate:6127aa870726b6e27bb845f8c0a7c8db663ccaa6`
- **Working directory:** Disposable guest checkout of candidate commit.
- **Logs:** Docker build and guest test command outputs.
- **Cleanup:** Test containers, private networks and temporary database storage removed by the rehearsal harness. Retained the candidate image for inspection.

## Data Sent

```text
Git HEAD 6127aa870726b6e27bb845f8c0a7c8db663ccaa6 with an intentionally invalid unstaged Gradle edit
Docker context sentinels: website/build/ignore-sentinel, cbell-lib/build/ignore-sentinel, website/.env
GET /actuator/health/readiness
GET /actuator/info
GET /
GET /back-office
id -u
Startup with absent release.json and startup with a different release SHA
```

## Response Received

```text
BUILD SUCCESSFUL in 1m 4s
OCI image ID sha256:87ceb18effec98e7a551b068fd196b480029087b44f731df7f1cd14164f5ad58
OCI revision 6127aa870726b6e27bb845f8c0a7c8db663ccaa6
Docker context source and exclusion assertions exited 0
{"status":"UP"}
version=0.0.0-dev.6127aa870726b6e27bb845f8c0a7c8db663ccaa6
Expected home and Back Office markers found
10001
Missing release metadata blocks managed startup
Mismatched release metadata blocks managed startup
No test collections written before rejection
```

## Evidence

- Exact committed image built on December 2, 2026. The negative tests ran against the same image tag.
- The context test used the same Docker ignore rules and non-secret sentinel filenames in a scratch checkout.

## Bugs / Follow-ups

Linux CI, registry publication, full feature parity and deployment are separate work. The runtime test used the test profile and checked Back Office markup. The earlier signed-in browser proof used application commit 8c810a8.

## Document Status

complete

## Project

christopherbell-dev
