# Spec: Remove legacy Windows, Music, and Shared Folder ops

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `82c118ff-b2dc-48a3-8299-cfc57de00197` (`dc54d2f0db897b130d5529179d01dabcd830545a7cb23f4c625b8d64b5e71ddb`)
- **Revision:** `9e0cbbe9505c9b83fd8b3f1c055644c757f54c55`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/remove-legacy-windows-music-and-shared-folder-ops-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Production runs on Linux Docker via `ops/production/linux/release.sh`. Dead Windows, Music, and Shared Folder operations remain in the repository and mislead contributors.

- `Dockerfile` still keeps a dead `FROM website AS music` stage and writes `"musicSchema":"TARGET"` into `release.json`.
- `website/src/main/resources/application-prod.yml` still sets `logging.file.name` to `C:/ProgramData/christopherbell.dev/logs/application.json.log`.
- `ops/production/windows/**`, `prod.cmd`, `ops/production/linux/media/**`, `ops/production/linux/music-transfer.md`, `ops/requests/**`, `docs/operations/windows-production.md`, `.superpowers/**`, and `docs/superpowers/**` are retired.
- `website/build.gradle.kts` and `BuildAutomationConfigurationTest.java` still depend on deleted Windows Pester suites and `CHRISTOPHERBELL_PRODUCTION_DEPLOYMENT`.
- `DomainCollectionManifestResourceTest.java` reads `ops/production/windows/scripts/DomainCollectionManifest.js`, which must survive deletion.
- `Makefile`, `.github/scripts/Test-ProductionSite.ps1`, `README.md`, and `docs/operations/mongodb-*.md` still reference `prod.cmd` and retired Windows docs.
- `website/src/main/resources/static/dev/feed-harness.html` and `website/src/main/resources/static/images/podcast.png` have zero references across the repository.

## Goals
- Remove the dead `music` Docker stage and `musicSchema` metadata field atomically (`R-1`).
- Point production logs in `application-prod.yml` at `${APP_LOG_FILE:/state/logs/application.json.log}` (`R-2`).
- Relocate `DomainCollectionManifest.js` to `ops/production/linux/scripts/` before deleting Windows scripts (`R-3`).
- Delete retired Windows, Music media, ops request, and historical artifact files (`R-4`).
- Update `Makefile`, CI scripts, Gradle Pester config, tests, and docs to match Linux production (`R-5`).
- Preserve active Linux release files, `paper.png`, `ridges.png`, and `static/podcast/*` (`R-6`).
- Verify full checks and local candidate runtime without breaking static assets (`R-7`).

## Non-Goals
- Do not edit `ops/production/linux/release.sh` or `ops/production/linux/live.yaml`.
- Do not edit the `mapstruct` dependency lines in `website/build.gradle.kts`.
- Do not delete `paper.png`, `ridges.png`, or `website/src/main/resources/static/podcast/*`.
- Do not remove `Test-OpsRequestOnlyDifference` from `.github/scripts/Test-ProductionSite.ps1`.
- Do not modify live production directories, containers, or databases.
- Do not change unrelated Java, JavaScript, CSS, or `/music` runtime code.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `FROM website AS music` and `APP_MUSIC_VERIFY_IMAGE_TOOLS` from `Dockerfile`, and remove `musicSchema` atomically from `Dockerfile`, `DomainCollectionReleaseMetadata.java`, and `DomainCollectionReleaseMetadataTest.java`. |
| R-2 | Replace `C:/ProgramData/christopherbell.dev/logs/application.json.log` in `website/src/main/resources/application-prod.yml` with `${APP_LOG_FILE:/state/logs/application.json.log}` after confirming UID `10001:10001` ownership of `/state/logs` in `ops/production/portable/compose.yaml`, and update `PublicDeliveryConfigurationTest.java`. |
| R-3 | Move `ops/production/windows/scripts/DomainCollectionManifest.js` to `ops/production/linux/scripts/DomainCollectionManifest.js` and update `DomainCollectionManifestResourceTest.java` before deleting `ops/production/windows/`. Remove unreferenced `Invoke-DomainCollectionMigration.js`. |
| R-4 | Delete `ops/production/windows/**`, `prod.cmd`, `ops/production/linux/media/**`, `ops/production/linux/music-transfer.md`, `ops/requests/**`, `docs/operations/windows-production.md`, `.superpowers/**`, `docs/superpowers/**`, `website/src/main/resources/static/dev/feed-harness.html`, and `website/src/main/resources/static/images/podcast.png`. |
| R-5 | Remove dead Windows rules from `Makefile`, update `Test-ProductionSite.ps1` and its test, remove Windows Pester tasks and `CHRISTOPHERBELL_PRODUCTION_DEPLOYMENT` from `website/build.gradle.kts`, update `BuildAutomationConfigurationTest.java`, and clean `README.md` and `docs/operations/mongodb-*.md` references. Keep `ops/local/tests` and `.github/scripts/tests`. |
| R-6 | Leave `ops/production/linux/release.sh`, `ops/production/linux/live.yaml`, `mapstruct` lines in `website/build.gradle.kts`, `website/src/main/resources/static/images/paper.png`, `website/src/main/resources/static/images/ridges.png`, and `website/src/main/resources/static/podcast/*` intact. |
| R-7 | Pass `./gradlew --no-daemon check`, verify the Dockerfile structure (noting host Docker availability), run the local isolated candidate via `ops/local/Start-Candidate.ps1` checking `/actuator/health/readiness`, `/actuator/info`, `/`, and `quiet.css` assets `paper.png` and `ridges.png`, and clean up with `ops/local/Stop-Candidate.ps1`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `Dockerfile` contains no `FROM website AS music`, `/opt/music-tools`, `APP_MUSIC_VERIFY_IMAGE_TOOLS`, or `musicSchema`. `DomainCollectionReleaseMetadata` accepts release metadata without `musicSchema` and rejects unexpected `musicSchema`. |
| AC-2 | R-2 | `application-prod.yml` sets `logging.file.name` to `${APP_LOG_FILE:/state/logs/application.json.log}`. `compose.yaml` creates `/state/logs` owned by `10001:10001`. `PublicDeliveryConfigurationTest` passes against the updated path. |
| AC-3 | R-3 | `ops/production/linux/scripts/DomainCollectionManifest.js` exists and matches `DomainCollectionManifest.canonicalManifestText()` and `DIGEST`. `DomainCollectionManifestResourceTest` passes. No live reference to `ops/production/windows/scripts/` or `Invoke-DomainCollectionMigration.js` remains. |
| AC-4 | R-4 | All listed retired files and directories are absent from `git ls-files`. Zero remaining references to `prod.cmd`, `windows-production.md`, or `ops/production/windows` exist in live build, test, or doc files. |
| AC-5 | R-5 | `Makefile` removes `prod-%` and `prod-cloudflare-upgrade`. `Test-ProductionSite.ps1` gives Linux guidance without `prod.cmd`. `website/build.gradle.kts` keeps `ops/local/tests` and `.github/scripts/tests` Pester coverage and removes Windows Pester tasks and `CHRISTOPHERBELL_PRODUCTION_DEPLOYMENT`. `BuildAutomationConfigurationTest` verifies the removal. |
| AC-6 | R-6 | `git diff` shows zero edits to `ops/production/linux/release.sh`, `ops/production/linux/live.yaml`, `mapstruct` lines, `paper.png`, `ridges.png`, or `static/podcast/*`. |
| AC-7 | R-7 | `./gradlew --no-daemon check` exits 0 with Java, JS, and remaining Pester tests passing. Local isolated candidate starts on database `test`, serves HTTP 200 for readiness, info, `/`, `paper.png`, and `ridges.png`, and stops with zero leftover listeners. |

## Verification
Run full Gradle checks, targeted shell checks, and local isolated candidate runtime checks on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `git grep` for `musicSchema`, `music-tools`, and `FROM website AS music`. Run `DomainCollectionReleaseMetadataTest` in `./gradlew --no-daemon check`. Validate `Dockerfile` syntax and note Docker availability. | PASS | `STATIC_INVARIANTS_OK` (exit 0); `DomainCollectionReleaseMetadataTest` 4/4 passed including `musicSchema` rejection. Docker CLI absent on host; CI `linux-image` builds image. |
| AC-2 | Inspect `compose.yaml` (`prepare-storage` UID `10001:10001`) and `live.yaml` (`./logs:/state/logs`). Run `PublicDeliveryConfigurationTest` in `./gradlew --no-daemon check`. | PASS | `compose.yaml` creates `/state/logs` owned by `10001:10001`; `live.yaml` mounts `./logs:/state/logs`. `PublicDeliveryConfigurationTest` 12/12 passed. `LOG_HYGIENE_OK programdata_refs=0`. |
| AC-3 | Verify `ops/production/linux/scripts/DomainCollectionManifest.js` exists and `DomainCollectionManifestResourceTest` passes. Check `git grep` for `Invoke-DomainCollectionMigration.js` and `ops/production/windows/scripts`. | PASS | File relocated (`100%` rename); `DomainCollectionManifestResourceTest` 1/1 passed. `git grep` returned zero references to `Invoke-DomainCollectionMigration.js` or `ops/production/windows/scripts`. |
| AC-4 | Run `git ls-files` against deleted paths and `git grep` for `prod.cmd`, `windows-production.md`, `ops/production/windows`, `feed-harness`, and `podcast.png`. | PASS | `git ls-files` returned 0 tracked deleted paths; `git grep` returned 0 live references. Runtime `GET /images/podcast.png` returned 404; `GET /dev/feed-harness.html` returned 403. |
| AC-5 | Run `./gradlew --no-daemon check` (including `automationPester` for `ops/local/tests` and `.github/scripts/tests` plus `BuildAutomationConfigurationTest`). Inspect `Makefile`, `README.md`, and `docs/operations/mongodb-*.md` diffs. | PASS | `automationPester` 36/36 passed (0 failures); `BuildAutomationConfigurationTest` 4/4 passed. `Makefile`, `Test-ProductionSite.ps1`, `README.md`, and `docs/operations/mongodb-*.md` updated cleanly. |
| AC-6 | Inspect `git diff --stat` and `git diff` on protected paths and `website/build.gradle.kts` `mapstruct` lines. Confirm `paper.png`, `ridges.png`, and `static/podcast/*` exist. | PASS | Zero diff on `release.sh`, `live.yaml`, `static/podcast/*`, `paper.png`, `ridges.png`, and `mapstruct`. Linux helper tests passed (15 prune, 4 retry, 1 Deploy.ps1). `JAR_STATIC_ASSETS_OK`. |
| AC-7 | Run `./gradlew --no-daemon :website:bootJar` and `ops/local/Start-Candidate.ps1 -WithTestAdministrator`. Probe `/actuator/health/readiness`, `/actuator/info`, `/`, `/images/paper.png`, and `/images/ridges.png`. Run `ops/local/Stop-Candidate.ps1` and verify zero listeners. | PASS | Full Gradle check passed (`website`: 1327 tests/0 fail/83 skip, `cbell-lib`: 134/0 fail, `jsTest`: 471/0 fail, `automationPester`: 36/0 fail). Isolated DB `test`: readiness 200 UP, info 200 with SHA, `/` 200, `paper.png` 200, `ridges.png` 200, 0 listeners after stop. |

## Architecture

### Current Architecture
- `Dockerfile` defines `build`, `website`, dead `music`, and `default` stages, and writes `musicSchema` into `release.json`.
- `DomainCollectionReleaseMetadata` validates `release.json` with a required `musicSchema` field.
- `application-prod.yml` hardcodes a Windows log path even though `compose.yaml` sets `LOGGING_FILE_NAME: /state/logs/application.json.log`.
- `DomainCollectionManifestResourceTest` reads `DomainCollectionManifest.js` from `ops/production/windows/scripts/`.
- `website/build.gradle.kts` registers Windows-only Pester tasks alongside `ops/local/tests` and `.github/scripts/tests`.

```mermaid
flowchart TD
    Dockerfile["Dockerfile (build, website, dead music)"] --> ReleaseJson["release.json (with musicSchema)"]
    ReleaseJson --> Metadata["DomainCollectionReleaseMetadata"]
    AppProd["application-prod.yml (Windows log path)"] --> ProdLogs["C:/ProgramData/..."]
    WinOps["ops/production/windows/ + prod.cmd"] --> Manifest["DomainCollectionManifest.js"]
    WinOps --> GradlePester["website/build.gradle.kts (Windows + CI Pester)"]
    Manifest --> ManifestTest["DomainCollectionManifestResourceTest"]
```

### New Architecture
- `Dockerfile` builds only `build`, `website`, and `default` stages and writes `release.json` with `sha`, `source`, `builtAt`, and `domainSchema`.
- `DomainCollectionReleaseMetadata` validates those four fields only.
- `application-prod.yml` defaults `logging.file.name` to `${APP_LOG_FILE:/state/logs/application.json.log}`, matching `compose.yaml` and UID `10001:10001`.
- `DomainCollectionManifest.js` lives under `ops/production/linux/scripts/` and remains verified by `DomainCollectionManifestResourceTest`.
- `website/build.gradle.kts` runs only live `automationPester` (`ops/local/tests` and `.github/scripts/tests`) on Windows hosts.

```mermaid
flowchart TD
    Dockerfile["Dockerfile (build, website, default)"] --> ReleaseJson["release.json (4 fields)"]
    ReleaseJson --> Metadata["DomainCollectionReleaseMetadata"]
    AppProd["application-prod.yml (${APP_LOG_FILE:/state/logs/...})"] --> StateLogs["/state/logs (UID 10001:10001)"]
    LinuxScripts["ops/production/linux/scripts/DomainCollectionManifest.js"] --> ManifestTest["DomainCollectionManifestResourceTest"]
    GradlePester["website/build.gradle.kts (automationPester only)"] --> LivePester["ops/local/tests + .github/scripts/tests"]
```

#### Impact
- Removes retired Windows, Music media, and ops-request surfaces without changing Linux runtime behavior or live host directories.
- Keeps `DomainCollectionManifest.js` parity tests and active CI/local Pester tests intact.
- Aligns production log configuration in Spring YAML with Docker Compose.

## Assumptions
- Baseline `origin/main` is `f1adb67e3cf1206ec4620918bedab4d257b32bcd`.
- Linux production mounts `./logs:/state/logs` via `ops/production/linux/live.yaml` and sets owner `10001:10001` via `prepare-storage` in `ops/production/portable/compose.yaml`.
- Removing `musicSchema` from `release.json` and `DomainCollectionReleaseMetadata` happens atomically in the same container image commit.
- Docker CLI is absent on this Windows host, so Dockerfile validation is structural plus CI `linux-image` builds the real image.
- `ops/local/Start-Candidate.ps1` does not take `-EnableSharedFolder`; local runtime verification uses the script's actual supported flags.

## Risks
- Deleting `ops/production/windows/` before relocating `DomainCollectionManifest.js` would break `DomainCollectionManifestResourceTest`. Mitigation: move and update test first.
- Removing `musicSchema` from only one side would fail startup in `DomainCollectionReleaseMetadata`. Mitigation: edit `Dockerfile`, Java class, and test atomically.
- Over-pruning `website/build.gradle.kts` can drop `ops/local/tests` or `.github/scripts/tests`, or touch `mapstruct` lines. Mitigation: keep `automationPester` focused on those two directories and verify `git diff`.
- Accidental deletion of `paper.png`, `ridges.png`, or `static/podcast/*` would break live CSS/feeds. Mitigation: explicit `git diff` and live HTTP checks on `/images/paper.png` and `/images/ridges.png`.
- Existing live Linux container runs old `release.json` until replaced; `release.sh` starts the new container with its own bundled `release.json`, so no mismatch occurs at cutover.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Durable verification report passes `validate_verification_report.py --spec`.
- [x] `preflight_spoke_pr.py` passes and pull request is opened against `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-29` for project `christopherbell-dev`, base commit `f1adb67e3cf1206ec4620918bedab4d257b32bcd`.
- Outcome: PR #1721 merged verified head `9e0cbbe9505c9b83fd8b3f1c055644c757f54c55` (prior `a5c2b295e67ae14df03319896cebc4be2bbfa060`) as `c4aaa44d0f934da69a9dd150125254c69de10387` (`c4aaa44`). Production readback confirmed live revision `c4aaa44`.
- Reviews: spec `82c118ff-b2dc-48a3-8299-cfc57de00197` (`ready`, 0 blockers); combined `662d4a49-d880-4b5d-9868-f2fe440fa44b` (`ready`, 0 blockers); delta `1277a993-2e7b-47a0-a883-c595ef91aa81` (`ready`, 0 blockers).
- Durable local report: `.git/builder-evidence/2026-12-29-20-03-christopherbell-dev-remove-legacy-windows-music-and-shared-folder-ops-9e0cbbe9.md`.
