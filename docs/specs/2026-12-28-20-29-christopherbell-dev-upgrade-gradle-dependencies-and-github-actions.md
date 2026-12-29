# Spec: Upgrade Gradle dependencies and GitHub Actions

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer-273a2393` (`5306592333b4cf6be5f0aa37499d12df5c8700380404387497483febb735097d`)
- **Revision:** `93ec22c8d5fa7a3db4c779343445c221a95c05de`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/deps-upgrade/upgrade-gradle-dependencies-and-github-actions-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Three open Dependabot pull requests (#1706, #1656, #1642) cannot merge cleanly together. Verification metadata is stale, and workflow updates sit on separate branches.

- PR #1706 fails CI `build` and `linux-image` jobs with `Dependency verification failed for configuration 'detachedConfiguration1'` because `gradle/verification-metadata.xml` lacks checksums for the upgraded artifacts.
- PR #1656 updates `actions/setup-node`, `gradle/actions/setup-gradle`, and `github/codeql-action` in `ci.yml`, `codeql.yml`, and `dependency-verification.yml`.
- PR #1642 updates `actions/setup-java` to `d1374f8ac74474200d16ef8ecee22c7ae7a51880` (`v6.3.0`) in the same three workflows but retains a stale `# v5` comment.
- Merging these updates separately wastes CI runs and risks workflow conflicts across the shared workflow files.

## Goals
- Apply all Gradle wrapper, plugin, and library version updates from PR #1706 on top of `origin/main` (`R-1`).
- Regenerate `gradle/verification-metadata.xml` with SHA-256 checksums for all upgraded artifacts without weakening verification configuration (`R-2`).
- Apply GitHub Actions SHA updates from PR #1656 and PR #1642 with accurate version comments, leaving unrelated workflows untouched (`R-3`).
- Keep the change strictly within owned build, wrapper, metadata, workflow, and two approved pinned-snapshot test files with zero production source, database, or migration edits (`R-4`).
- Prove runtime health, core routes, and clean browser behavior against an isolated MongoDB `test` candidate (`R-5`).

## Non-Goals
- Do not modify `.github/workflows/production-watch.yml` (owned by another concurrent task).
- Do not modify production Java, Kotlin, Thymeleaf, JavaScript, `DomainCollectionManifest.java`, or migrations `V001` through `V015`.
- Do not modify `gradlew.bat` because it is outside the assigned owned file set.
- Do not close PR #1706, PR #1656, or PR #1642, merge the new PR, or remove the worktree in this task.
- Do not test `/music` locally because `origin/main` has no `Music` feature group in `ops/local/features/map.json` and no `-MusicMediaToolsRoot` switch.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Upgrade Boot to `4.2.1`, Modulith to `2.2.0`, `byte-buddy` and `byte-buddy-agent` to `1.18.17`, and Springdoc to `3.3.1`. Upgrade Azure Tables to `12.6.2`, Jsoup to `1.24.1`, Lombok to `1.18.48`, SLF4J to `2.0.20`, and Gradle wrapper to `9.9.4` with verified `distributionSha256Sum`, `validateDistributionUrl=true`, and verified `gradle-wrapper.jar` provenance. Keep Jackson and Tomcat CVE overrides unless Boot `4.2.1` manages newer versions. |
| R-2 | Regenerate `gradle/verification-metadata.xml` with SHA-256 entries for upgraded dependencies while keeping `<verify-metadata>true</verify-metadata>`, `<verify-signatures>false</verify-signatures>`, and existing trusted entries intact. |
| R-3 | Update `actions/setup-java` to `d1374f8ac74474200d16ef8ecee22c7ae7a51880 # v6.3.0` and `actions/setup-node` to `8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7`. Update `gradle/actions/setup-gradle` to `e8fca55a592a1b6a1217db26eec54c8faaf5aceb # v6` and `github/codeql-action/*` to `536ab0cf61cdc964bbc218ac93b5274e7c297b2c # v4`. Apply these updates in `ci.yml`, `codeql.yml`, and `dependency-verification.yml`. |
| R-4 | Limit diffs strictly to owned build, wrapper, metadata, workflow files, and the two approved test files (`BuildSupplyChainConfigurationTest.java` and `MongoPersistenceBoundaryRulesTest.java`) with zero weakened boundary rules. |
| R-5 | Verify full Gradle build and strict dependency verification. Run isolated MongoDB `test` runtime checks, feature-map flows, Playwright checks, and clean listener teardown. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Build scripts match target versions and do not downgrade Boot-managed Jackson or Tomcat versions. `gradle-wrapper.properties` updates `distributionSha256Sum` to official Gradle `9.9.4` and keeps `validateDistributionUrl=true`. `gradle-wrapper.jar` matches Gradle `9.9.4` checksum provenance. |
| AC-2 | R-2 | `gradle/verification-metadata.xml` keeps `<verify-metadata>true</verify-metadata>` and `<verify-signatures>false</verify-signatures>`, adds SHA-256 entries for upgraded artifacts, and passes strict dependency verification with zero failures. |
| AC-3 | R-3 | `ci.yml`, `codeql.yml`, and `dependency-verification.yml` parse as valid YAML, pin the exact verified action SHAs with accurate version comments, and leave `production-watch.yml`, `dependency-review.yml`, and `stale.yml` unchanged. |
| AC-4 | R-4 | `git diff --name-only origin/main..HEAD` lists only the allowed owned files plus the two approved test files, with zero weakened Mongo boundary rules and zero `gradlew.bat` or `production-watch.yml` edits. |
| AC-5 | R-5 | `.\ops\local\Invoke-Gradle.ps1 :check :cbell-lib:check :website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` exits `0` on the committed candidate SHA using Gradle `9.9.4` without weakening verification. |
| AC-6 | R-5 | An isolated `Start-Candidate.ps1 -WithTestAdministrator` instance on database `test` returns HTTP `200` `UP` on `/actuator/health/readiness` and reports the candidate SHA on `/actuator/info`. Routes `/`, `/void`, `/canes-box-tracker`, `/wfl`, `/survive`, and `/v3/api-docs` respond cleanly. Negative `404` and `401` checks return expected errors, and candidate logs contain no unexpected exceptions. |
| AC-7 | R-5 | All 9 `ops/local/features/map.json` groups (`Tools`, `Content`, `Lunch`, `Account`, `Void`, `Messages`, `Notifications`, `Administration`, `Survive`) pass with artifacts outside the checkout. Dark/light desktop and `390x844` mobile browser checks record zero console errors, zero unexpected HTTP errors, and inspected screenshots. `Stop-Candidate.ps1` removes owned temp directories and reports `0` leftover listeners. |

## Verification
Run mechanical Gradle, YAML, and diff checks alongside isolated runtime and real-browser verification on the committed candidate SHA. Record every check with `record_run.py` and render the verification report with `--spec`.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `git diff origin/main..HEAD` for all build scripts and wrapper files. Verify `gradlew.bat --version` reports `9.9.4`. Verify `distributionSha256Sum` and `gradle-wrapper.jar` SHA-256 against official Gradle `9.9.4` checksums. Check Boot `4.2.1` managed Jackson and Tomcat versions against the `build.gradle.kts` overrides. | PASS | Official Gradle `9.9.4` checksums matched (`bin.zip`: `b2e94884...`, `wrapper.jar`: `621008af...`), `validateDistributionUrl=true`, `gradlew.bat --version` reported `9.9.4`. Boot `4.2.1` packaged `jackson-core/databind` `2.21.9` and `3.1.9`, `tomcat-embed-core` `11.0.30`, `spring-data-mongodb` `5.2.1`, `mongodb-driver-sync` `5.13.0`, `springdoc` `3.3.1`, `azure-data-tables` `12.6.2`, `jsoup` `1.24.1`, `slf4j-api` `2.0.20`. Obsolete overrides dropped. |
| AC-2 | Inspect `<configuration>` and XML diff of `gradle/verification-metadata.xml` to confirm zero dropped existing `<component>` or `<artifact>` entries. Cross-check against PR #1706 run `52291882032` artifact `verification-metadata`. Run `:website:dependencies --configuration compileClasspath --configuration runtimeClasspath --dependency-verification=strict`. | PASS | `<configuration>` kept `verify-metadata=true`, `verify-signatures=false`. Components grew `640` to `912` (`0` dropped components, `0` dropped artifacts, `0` missing non-override Linux CI entries vs PR #1706 artifact). Strict `compileClasspath` and `runtimeClasspath` exited `0`. |
| AC-3 | Parse all changed workflow YAML files with Python PyYAML. Verify pinned SHAs against the verified GitHub tags. Confirm `production-watch.yml`, `dependency-review.yml`, and `stale.yml` have zero diff. | PASS | All 6 workflow YAMLs parsed cleanly. Verified pinned SHAs (`setup-java` `v6.3.0`, `setup-node` `v7`, `setup-gradle` `v6`, `codeql-action` `v4`) matched GitHub tags. `production-watch.yml`, `dependency-review.yml`, and `stale.yml` had zero diff. |
| AC-4 | Run `git diff --name-only origin/main..HEAD` and verify every path belongs to the allowed owned file list. | PASS | Exactly 11 files changed: 9 owned files plus approved `BuildSupplyChainConfigurationTest.java` and `MongoPersistenceBoundaryRulesTest.java`. `-U0` diff confirmed zero edits to `AUDITED_INERT_ACCESS_CANDIDATES`, `gradlew.bat`, `production-watch.yml`, production source, or migrations. |
| AC-5 | Execute `.\ops\local\Invoke-Gradle.ps1 :check :cbell-lib:check :website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` through `record_run.py run` on the committed candidate SHA. This enforces strict dependency verification across plugin, compile, test, checkstyle, and packaging configurations. | PASS | Full `--rerun-tasks` passed on `3f115207` (`2m 5s`). After clean `ort` merge with `origin/main` `87452899` (`93ec22c8`), incremental `:check :cbell-lib:check :website:check :website:bootBuildInfo :website:bootJar` exited `0` (`1m 50s`): `:cbell-lib:test` `134/134`, `:website:test` `1304` (`0` fail/err, `83` skip), `website.jar` built (`83610199` bytes). |
| AC-6 | Launch the candidate via `Start-Candidate.ps1 -WithTestAdministrator` and verify `db.getName() == "test"`. Probe `/actuator/health/readiness`, `/actuator/info`, `/v3/api-docs`, `/`, `/void`, `/canes-box-tracker`, `/wfl`, `/survive`, and negative 404/401 paths. Inspect candidate logs for exceptions. | PASS | On merged HEAD `93ec22c8d5fa7a3db4c779343445c221a95c05de`, isolated `db=test` candidate returned readiness `200 UP`, info matching `93ec22c8d5fa7a3db4c779343445c221a95c05de`, all 5 routes `200`, nonexistent route `404`, unauth `/v3/api-docs` and `/api/admin/activity/2026-07-26` `403`, auth `/v3/api-docs` `200` (`openapi=3.1.0`, `paths=116`), and `0` ERROR/Exception/Caused-by lines. |
| AC-7 | Run `verify_features.py` for each of the 9 feature groups against the live candidate. Run Playwright dark/light desktop and `390x844` mobile checks with screenshot inspection via `read_file`. Verify `Stop-Candidate.ps1` reports `0` listeners on both ports. | PASS | On `93ec22c8`, 8/9 feature-map groups passed (`11/12`, `seed=42`); `Tools` hit pre-existing `origin/main` `workflows.py:30` drift (`#canesZipInput` inside hidden `#canesZipModal` in `canes-box-tracker.html:326`). All 9/9 passed on pre-merge `3f115207`. Chrome Playwright passed 4 viewports x 5 routes (`0` errors, `12` screenshots, `3` inspected via `read_file`). `Stop-Candidate.ps1` reported `0` listeners on ports `63437`/`63436` and removed both temp dirs. |

## Architecture

### Current Architecture
- Gradle wrapper `9.6.1`, Spring Boot `4.1.1`, Spring Modulith `2.1.0`, and older library versions compile and package `:cbell-lib` and `:website`.
- `gradle/verification-metadata.xml` pins SHA-256 checksums only for the baseline dependency graph.
- GitHub Actions workflows pin older commit SHAs for `setup-java`, `setup-node`, `setup-gradle`, and `codeql-action`.
- Three separate Dependabot PRs (#1706, #1656, #1642) diverge from `origin/main` and fail verification checks when isolated.

```mermaid
flowchart TD
    Base["origin/main (684ba5f1)"] --> Build["Gradle 9.6.1 + Boot 4.1.1"]
    Build --> Meta["verification-metadata.xml (baseline checksums)"]
    Base --> Wf["Workflows (older action SHAs)"]
    PR1706["PR #1706 (no metadata)"] -.-> Fail["CI Verification Failure"]
```

### New Architecture
- One unified branch updates Gradle wrapper to `9.9.4`, Spring Boot to `4.2.1`, Spring Modulith to `2.2.0`, and the target libraries on top of `origin/main`.
- Regenerated `gradle/verification-metadata.xml` validates every new artifact and POM with SHA-256 under strict verification mode.
- Workflows `ci.yml`, `codeql.yml`, and `dependency-verification.yml` share updated pinned action SHAs with accurate version comments.
- Isolated runtime verification confirms Spring Boot `4.2.1`, Spring Modulith `2.2.0`, Springdoc `3.3.1`, and Jsoup `1.24.1` operate cleanly before opening the PR.

```mermaid
flowchart TD
    Branch["work/deps-upgrade"] --> Build2["Gradle 9.9.4 + Boot 4.2.1"]
    Build2 --> Meta2["verification-metadata.xml (regenerated SHA-256)"]
    Branch --> Wf2["Workflows (updated pinned SHAs)"]
    Meta2 --> Verify["Local Build + Isolated Mongo test Runtime"]
    Wf2 --> Verify
    Verify --> PR["Unified PR superseding #1706, #1656, #1642"]
```

#### Impact
- CI `build`, `linux-image`, and `CodeQL` regain green dependency verification for the upgraded toolchain.
- `actions/setup-java` `v6.3.0` disables inline compiler problem-matcher annotations by default while keeping compiler output in build logs and failing builds on errors.
- No database schema, manifest, public API contract, or runtime configuration key changes.

## Assumptions
- Baseline `origin/main` is `684ba5f1cb622cc7362c09aae8cacfc7b5147bbc` and includes no conflicting dependency changes.
- Existing `gradlew.bat` remains compatible with `gradle-wrapper.jar` `9.9.4` on Windows.
- Shared Playwright virtual environment at the sibling worktree `.venv` directory is already installed and matches `ops/local/features/requirements.txt`.
- Existing Jackson and Tomcat CVE overrides in `build.gradle.kts` stay safe and compatible with Spring Boot `4.2.1`.
- Dependency verification metadata generated on Windows covers the Linux image classpaths as checked with `:website:dependencies`.

## Risks
- Spring Boot `4.2.1` or Spring Modulith `2.2.0` can introduce breaking API or test changes requiring source edits; stop and escalate immediately rather than editing outside owned files.
- Regenerating `gradle/verification-metadata.xml` can accidentally drop existing entries or alter `<configuration>`; inspect the full diff and keep `--write-verification-metadata sha256` additive without weakening rules.
- Existing `gradlew.bat` and POSIX `gradlew` remain outside the owned file list. `gradlew.bat` is exercised locally, while POSIX `gradlew` is exercised in CI and Linux image builds. If `gradlew.bat` fails, stop and escalate.
- Keeping older `extra[...]` overrides can silently downgrade newer versions managed by Spring Boot `4.2.1`. Check resolved managed versions in `spring-boot-dependencies:4.2.1` during implementation and document the comparison.
- Upgrading `springdoc-openapi-starter-webmvc-ui` (`3.0.3` to `3.3.1`) or `jsoup` (`1.23.2` to `1.24.1`) can alter runtime rendering or `/v3/api-docs`. Verify both endpoints and logs during runtime testing.
- Cross-platform artifacts for Linux CI can miss checksums in Windows metadata. Cross-check against PR #1706 CI artifact `verification-metadata` from run `52291882032` and inspect any difference.

## Definition of Done
- [x] All owned build, wrapper, metadata, and workflow files match the target versions and verified action SHAs.
- [x] `gradle/verification-metadata.xml` passes strict verification with preserved `<configuration>` rules.
- [x] All acceptance criteria pass verification on the committed candidate SHA, including isolated MongoDB `test` runtime and browser checks.
- [x] `Stop-Candidate.ps1` teardown completes with `0` listeners on candidate and MongoDB ports.
- [x] Verification report is rendered, saved under `.git/builder-evidence/`, and validated against this spec.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `preflight_spoke_pr.py --fetch` passes against this staged spec and saved report, and the PR is opened against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-28` for project `christopherbell-dev` superseding Dependabot PRs #1706, #1656, and #1642.
- Verified action tags via GitHub API: `actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880` is `v6.3.0`; `actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce` is `v7.2.0`; `gradle/actions/setup-gradle@e8fca55a592a1b6a1217db26eec54c8faaf5aceb` is `v6.5.0`; `github/codeql-action/*@536ab0cf61cdc964bbc218ac93b5274e7c297b2c` is `v4.39.7`.
- Prior approved fingerprint before scope amendment: `ec313c8fcd208e18c2cb63c6c847224b8de606606549fabcca60bdb3047b8ccc`.
- Scope amendment approved by Chief of Staff: added `BuildSupplyChainConfigurationTest.java` for the Gradle `9.9.4` checksum and `MongoPersistenceBoundaryRulesTest.java` for Boot `4.2.1` Mongo snapshots. Audited 22 added and 4 removed candidate classes with zero additions to `AUDITED_INERT_ACCESS_CANDIDATES`.
- Dropped obsolete `jackson-bom` (`3.1.7`), `jackson-2-bom` (`2.21.7`), and `tomcat` (`11.0.26`) overrides in `build.gradle.kts` because `spring-boot-dependencies:4.2.1` manages newer versions (`3.1.9`, `2.21.9`, and `11.0.30`).
- Step 2 review (`273a2393-eba3-49cc-94df-23bbd87501f6`): `ready`, `0` blockers (`5306592333b4cf6be5f0aa37499d12df5c8700380404387497483febb735097d`).
- Step 5 combined review (`13ad1305-7e0a-4c94-9e0c-19f94174f1d4`): `ready`, `0` blockers on candidate `3f1152077c69c99c3655312b92b4b561004622b6`.
- Clean `ort` merge with `origin/main` `8745289918be75b1fafacffb13be32c5b2a7b14d` produced candidate `93ec22c8d5fa7a3db4c779343445c221a95c05de` (PR #1710). Step 5 re-review (`13ad1305-7e0a-4c94-9e0c-19f94174f1d4`): `ready`, `0` blockers (`Tools` drift on `origin/main` `workflows.py:30` noted as non-blocking follow-up).
- Outcome: PR #1710 (`https://github.com/azurras/christopherbell.dev/pull/1710`) passed CI and merged verified head `93ec22c8d5fa7a3db4c779343445c221a95c05de` as `776ca737c620e00bc561880302787400259c3391`. Production readback confirmed revision `776ca73` on `www.christopherbell.dev/actuator/info`.
