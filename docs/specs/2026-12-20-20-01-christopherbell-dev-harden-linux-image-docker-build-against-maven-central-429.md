# Spec: Harden linux-image Docker build against Maven Central 429

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `spoke-ci-resilience-spec-reviewer` (`4fa89ce57e80643e924e4953ff5bed50260411f1514a9b4b3316fed8df3231ae`)
- **Revision:** `acbbfd054611d31a7459e29fcfa1f90b71ad52de`
- **Last Updated:** `2026-12-20`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/harden-linux-image-docker-build-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The `linux-image` job in `christopherbell.dev` runs a single cold Gradle invocation inside `Dockerfile` with no retry logic or dependency layer separation.

- Post-merge `CI Build` run `50707081049` failed in `linux-image` when Maven Central returned HTTP 429 for `commons-compress-1.27.1.pom`.
- Copying source files before resolving Gradle plugins and POMs invalidates the build layer on every code change.

## Goals
- Add a bounded retry wrapper script `ops/production/linux/gradle-with-retry.sh` for Gradle invocations inside the Docker build.
- Separate Gradle build descriptor copying and dependency warming from source file copying in `Dockerfile`.
- Preserve the existing `git archive | docker build -` reproducibility boundary in `ops/production/linux/build-image.sh`.

## Non-Goals
- Changing application runtime code, MongoDB schema, or `ops/production/linux/release.sh` deployment guards.
- Introducing unpinned external GitHub Actions or third-party Docker syntax images.
- Modifying the `build` or `publish` job permissions in `.github/workflows/ci.yml`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Provide POSIX shell script `ops/production/linux/gradle-with-retry.sh` that runs Gradle with HTTP timeout properties and retries transient failures up to 3 attempts with configurable backoff delays. |
| R-2 | Update `Dockerfile` to copy Gradle descriptors and `gradle-with-retry.sh` before `src/` directories, warm Gradle dependencies in a revision-independent layer, and build `:website:bootJar` through `gradle-with-retry.sh`. |
| R-3 | Preserve `SOURCE_REVISION` validation, `/app/release.json` contents, non-root user `10001:10001`, and `music` stage tool verification in `Dockerfile`. |
| R-4 | Verify the retry wrapper behavior with automated shell tests and verify the committed candidate on the isolated local runtime server before opening the PR. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `gradle-with-retry.sh` returns `0` on first-try success or after retry recovery. It returns the final non-zero exit code when attempts are exhausted. |
| AC-2 | R-2 | `Dockerfile` copies build descriptors and runs `gradle-with-retry.sh` for dependency warming before copying `cbell-lib/src/` and `website/src/`, then builds `:website:bootJar` via `gradle-with-retry.sh`. |
| AC-3 | R-3 | `Dockerfile` keeps `SOURCE_REVISION` 40-hex validation, `/app/release.json`, `USER 10001:10001`, and `music` stage SHA-256 checks unchanged, and `linux-image` CI passes on the PR. |
| AC-4 | R-4 | Local verification passes `:website:bootJar`, retry wrapper tests, and isolated local candidate startup, feature probe, and clean shutdown recorded in a validated test report. |

## Verification
Run retry wrapper unit tests, Gradle `:website:bootJar`, and isolated local candidate verification via `Start-Candidate.ps1`, `verify_features.py`, and `Stop-Candidate.ps1`. Confirm `linux-image` passes in PR CI.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run shell tests invoking `gradle-with-retry.sh` with stub `GRADLE_BIN` scripts for immediate pass, retry recovery, and retry exhaustion. | PASS | `sh ops/production/linux/test-gradle-with-retry.sh` passed 4/4 cases on `acbbfd05` (pass, retry recovery, exit 17 exhaustion, exit 2 invalid attempts). |
| AC-2 | Inspect `Dockerfile` stage order and confirm `linux-image` job builds the image cleanly in PR CI. | PASS | Both warm commands (`compileClasspath`, `runtimeClasspath`) and Dockerfile stage-order assertions passed on `acbbfd05`. |
| AC-3 | Verify `Dockerfile` invariants and PR CI `linux-image` inspection checks (`org.opencontainers.image.revision`, UID `10001`, `/app/release.json`). | PASS | Dockerfile preserves 40-hex `SOURCE_REVISION`, `/src/release.json`, `USER 10001:10001`, and `music` stage SHA-256 verification. |
| AC-4 | Run `:website:bootJar`, start isolated local candidate, run `verify_features.py` smoke check, stop candidate, and validate test report. | PASS | `:website:bootJar`, readiness `200 UP`, `/actuator/info` serving `acbbfd05`, `/` `200`, and zero-listener cleanup passed. |

## Architecture

### Current Architecture
- `ops/production/linux/build-image.sh` pipes `git archive HEAD` into `docker build -`.
- `Dockerfile` copies build scripts and all `src/` folders together, then runs `./gradlew --no-daemon :website:bootJar` once with no retry.

```mermaid
flowchart TD
    Archive["git archive HEAD"] --> CopyAll["COPY build files + src/"]
    CopyAll --> SingleGradle["Single ./gradlew :website:bootJar"]
    SingleGradle -- HTTP 429 --> Fail["linux-image fails"]
```

### New Architecture
- `Dockerfile` copies Gradle descriptors and `ops/production/linux/gradle-with-retry.sh` first, warms Gradle wrapper and dependency metadata in a revision-independent layer, then copies `src/` and runs `:website:bootJar` through `gradle-with-retry.sh`.
- `gradle-with-retry.sh` retries failed Gradle runs up to `GRADLE_RETRY_ATTEMPTS` (default `3`) with `GRADLE_RETRY_DELAYS` (default `15 45`), preserving `/root/.gradle` downloads between attempts.

```mermaid
flowchart TD
    Archive["git archive HEAD"] --> CopyBuild["COPY build descriptors + gradle-with-retry.sh"]
    CopyBuild --> Warm["Warm Gradle wrapper and dependencies (with retry)"]
    Warm --> CopySrc["COPY cbell-lib/src/ + website/src/"]
    CopySrc --> BootJar["gradle-with-retry.sh :website:bootJar"]
    BootJar -- Transient 429 --> Retry["Backoff 15s / 45s reusing /root/.gradle"]
    Retry --> BootJar
    BootJar -- Success --> Image["Verified website image"]
```

#### Impact
- Transient Maven Central HTTP 429 responses recover inside `linux-image` without failing post-merge deployment.
- Local and cached Docker rebuilds reuse the Gradle dependency layer when only application source files change.

## Assumptions
- The `eclipse-temurin:25-jdk` build stage includes POSIX `/bin/sh` and `sleep`.
- Gradle preserves already-downloaded artifacts in `/root/.gradle` across consecutive invocations within the same `RUN` step.

## Risks
- Genuine compile errors retry up to 3 times inside Docker before failing. Default delays of `15s` and `45s` cap extra wait at `60s`, while the parallel `build` job fails immediately.
- Using a placeholder `releaseVersion` in the warm step must not leak into `/app/website.jar`; the final `:website:bootJar` step always passes the validated `SOURCE_REVISION`.

## Definition of Done
- [x] All acceptance criteria pass local verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] PR passes required CI (including `linux-image`), merges, and production serves the merge commit.

## Open Questions
- None.

## Implementation Notes
- Initial authority: user request on `2026-12-20` to address `christopherbell.dev` `linux-image` Maven Central HTTP 429 resilience.
- Independent combined review (`spoke-ci-resilience-combined-reviewer`) returned `ready` with zero blockers on `acbbfd054611d31a7459e29fcfa1f90b71ad52de`.
- PR `#1660` passed required CI (`build`, `linux-image`, `CodeQL`, `dependency-review`) and squash-merged as `2963491190fb92cc06d6338c4857f81374d1dc84`. Production `/actuator/info` served `2963491`.
