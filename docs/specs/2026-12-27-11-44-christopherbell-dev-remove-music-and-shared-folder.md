# Spec: Remove Music and Shared Folder

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`141efea84f99fa26a9c5d3634bbbab5cca7e84b77db48fba93750758cf298ea6`)
- **Revision:** `bad80a15214f5a872a6599e3fbf423fb1e47cb87`
- **Last Updated:** 2026-12-27
- **Source Repo:** https://github.com/azurras/christopherbell.dev.git
- **Implementation Plan:** `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\remove-music-shared\plan.md`
- **Proof Mode:** `runtime`

## Problem / Motivation

The site is refocusing on core public tools, Void social features, and a lean Back Office. Music and Shared Folder are large disk-backed subsystems that add complexity, dead routes, and local verification exclusions.

- `dev.christopherbell.music` and `dev.christopherbell.sharedfolder` span 189 main Java files, 62 test Java files, and 6 `musicTransfer` files.
- Templates, stylesheets, ES modules, service worker assets, and Back Office panels expose retired Music and Shared Folder controls.
- `Start-Candidate.ps1` and the browser feature map still carry `-EnableMusic`, `-EnableSharedFolder`, and `-MusicMediaToolsRoot` flags.
- Removing these packages must not break production MongoDB startup guards (`DomainCollectionManifest.DIGEST`), migration checksums (`V001`..`V015`), or existing user account deserialization.

## Goals

- Remove the `music` and `sharedfolder` backend packages, `musicTransfer` source sets, routes, templates, CSS, JS, configs, and tests (`R-1`, `R-2`, `R-3`).
- Preserve production MongoDB compatibility: `DomainCollectionManifest.java`, all `V001`..`V015` migration IDs and checksums, `AccountPermission` enum constants, and `AccountDeletionStep` enum constants (`R-4`).
- Preserve `ZipCoordinateLookup`, `/survive`, `/canes-box-tracker`, `/wfl`, Void, accounts, messaging, notifications, reports, and lean Back Office (`R-5`).
- Keep `webManifestMimeTypeCustomizer()` working after removing `DiskFeaturesWebConfiguration` (`R-6`).
- Remove Music and Shared Folder cases and switches from `ops/local` so all remaining browser feature groups run locally with zero host exclusions (`R-7`).

## Non-Goals

- Modifying `DomainCollectionManifest.java` (`ALL_COLLECTIONS`, `RAW_KINDS`, `ALL_INDEXES`, or `DIGEST`).
- Deleting or changing `id()` or `checksum()` on any migration `V001`..`V015`.
- Dropping or mutating production MongoDB collections or data.
- Removing or modifying `whatsforlunch`, `federation`, or `post.expiration` (handled in later PRs).
- Removing `ops/production/windows/**` deployment scripts or `jna-platform-jpms` (referenced by `BuildAutomationConfigurationTest` and legacy Windows automation tests).
- Pushing, opening a PR, merging, or modifying Builder `docs/specs/` or `main`.

## Requirements

| ID | Requirement |
| --- | --- |
| R-1 | Delete `dev.christopherbell.music`, `dev.christopherbell.sharedfolder`, their tests, `musicTransfer` source sets, and `musicTransfer` Gradle tasks. |
| R-2 | Delete Music and Shared Folder templates, stylesheets, JS modules, service worker, JS tests, and configuration classes (`SharedFolderConfiguration`, `MediaPersistenceRetentionCleanupJob`, `MediaPersistenceCleanupResult`, `DiskFeaturesApplicationContextInitializer`, `DiskFeaturesController`, `SharedFolderAccountDeletionResourceCleaner`). |
| R-3 | Remove Music and Shared Folder references from `SecurityConfig`, `RateLimitProperties`, `RequestSizeLimitFilter`, `InteractiveBrowserRequest`, `AccountController`, `AccountService`, `ContentViewController`, `application*.yml`, `META-INF/spring.factories`, `nav.js`, `app.js`, `api.js`, `back-office.html`, `back-office.js`, `back-office-users.js`, `profile.html`, `signup.html`, docs, and tests. |
| R-4 | Keep `DomainCollectionManifest.java` unchanged, keep `V012RetainSharedFolderWork` and `V014ConsolidateMusicRuntimeState` registered with exact `id()` and `checksum()` decoupled from deleted packages, and preserve `AccountPermission` and `AccountDeletionStep` enum constants. |
| R-5 | Preserve `ZipCoordinateLookup`, `/survive`, `/canes-box-tracker`, `/wfl`, Void, accounts, messages, notifications, reports, and lean Back Office with WFL contract tests intact. |
| R-6 | Preserve `webManifestMimeTypeCustomizer()` in a focused configuration class so `.webmanifest` MIME mapping remains active. |
| R-7 | Update `ops/local/Start-Candidate.ps1`, `ops/local/features/workflows.py`, `ops/local/features/map.json`, and `ops/local/features/README.md` to remove Music and Shared Folder flags and workflows; confirm all remaining feature groups pass locally. |

## Acceptance Criteria

| ID | Requirement | Acceptance Criterion |
| --- | --- | --- |
| AC-1 | R-1 | Zero files remain under `dev.christopherbell.music`, `dev.christopherbell.sharedfolder`, and `musicTransfer`, and `musicTransfer` tasks are removed. |
| AC-2 | R-2 | All deleted templates, stylesheets, JS modules, service workers, JS tests, and retired configuration classes are absent. |
| AC-3 | R-3 | `SecurityConfig`, filters, account APIs, Back Office, nav, YAML, docs, and tests pass Checkstyle and Java/JS tests with zero Music/Shared Folder routes. |
| AC-4 | R-4 | `DomainCollectionManifest.java` has zero git diff, `DomainCollectionManifestTest` passes with the frozen digest, and `V001`..`V015` retain exact IDs and checksums. |
| AC-5 | R-5 | Full Gradle `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` succeeds, keeping WFL, account, security, and architecture tests green. |
| AC-6 | R-6 | `WebManifestConfiguration` retains `webManifestMimeTypeCustomizer()` and serves `.webmanifest` with `application/manifest+json`. |
| AC-7 | R-7 | Isolated `test` MongoDB candidate boots cleanly with `V001`..`V015` intact, and all remaining feature map groups pass via Playwright without host exclusions. |
| AC-8 | R-3 | Live Playwright checks confirm `/`, `/void`, `/canes-box-tracker`, `/wfl`, `/back-office`, and `/survive` render cleanly. Unauthenticated and authenticated `GET /music` and `GET /shared` return HTTP `404`. Authenticated `GET` to `/api/music/2026-07-28/access`, `/api/shared-folder/2026-07-17/entries`, `/api/disk-features`, and `/shared-folder-auth-sw.js` return HTTP `404`. Unauthenticated `GET` to those four paths return HTTP `403` from `.anyRequest().authenticated()`. |
| AC-9 | R-7 | `Stop-Candidate.ps1` removes disposable state and leaves zero listeners on assigned ports. |

## Verification

Every criterion runs locally against the committed candidate SHA on branch `work/remove-music-shared` with an isolated `test` MongoDB instance.

| Criterion | Strategy | Status | Observed Evidence |
| --- | --- | --- | --- |
| AC-1 | Native file absence check and `git grep` on candidate SHA | PASS | Zero files under `music`, `sharedfolder`, or `musicTransfer`, and no `musicTransfer` tasks in `website/build.gradle.kts` (`exit 0`). |
| AC-2 | Native file absence check for templates, static assets, JS tests, and retired config classes | PASS | All 40 deleted templates, stylesheets, JS modules, service worker, JS tests, and retired config classes confirmed absent (`exit 0`). |
| AC-3 | Node tests (`:website:jsTest`), Checkstyle, and targeted Java unit tests | PASS | `:website:checkstyleMain`, `:website:checkstyleTest`, `:website:jsTest` (`434` cases, `0` fail), `nav-messages-link.test.js` (`14/14` pass), and `ops/local/features` (`6` tests, `0` fail) passed. |
| AC-4 | `git diff` check on `DomainCollectionManifest.java` plus `DomainCollectionManifestTest` and migration tests | PASS | Zero diff on `DomainCollectionManifest.java`, `AccountPermission.java`, and `AccountDeletionStep.java`; `V001`..`V015` intact with exact `V012`/`V014` checksums in code and live test DB ledger. |
| AC-5 | Full `.\ops\local\Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` via `record_run.py` | PASS | Exited `0` in `3m45s`: Java `1369` tests (`0` fail, `91` skipped), JS `434` cases (`0` fail), Pester `684` tests (`0` fail), `bootJar` built `0.0.0-dev.bad80a15214f5a872a6599e3fbf423fb1e47cb87`. |
| AC-6 | Unit/config check and HTTP Content-Type check on `/manifest.webmanifest` against live candidate | PASS | `GET /manifest.webmanifest` returned HTTP `200` with `Content-Type: application/manifest+json`. |
| AC-7 | Isolated `Start-Candidate.ps1 -WithTestAdministrator` boot and `verify_features.py` per-feature loop across all remaining feature groups | PASS | Live `db=test` with `migrationCount=15` (`001`..`015` applied) and `build.version=0.0.0-dev.bad80a15214f5a872a6599e3fbf423fb1e47cb87`. All 9 feature groups (`Tools`, `Content`, `Lunch`, `Account`, `Void`, `Messages`, `Notifications`, `Administration`, `Survive`) passed with seed `42`. |
| AC-8 | Playwright route checks, authenticated `404` and unauthenticated `403`/`404` assertions, and screenshot inspection via `read_file` | PASS | Guest `/music` and `/shared` returned `404`; guest API/SW paths returned `403`; auth returned `404` for all 6 paths. Active routes rendered cleanly in dark/light desktop and `390x844` mobile with zero console/page/request errors; screenshots inspected via `read_file`. |
| AC-9 | `Stop-Candidate.ps1` teardown and listener check confirming zero listeners on assigned ports | PASS | `port 59555 listeners: 0`, `port 59554 listeners: 0`, disposable MongoDB and JDK socket directories removed. |

## Architecture

### Current Architecture

- `ContentViewController`, `SecurityConfig`, `DiskFeaturesWebConfiguration`, and `DiskFeaturesController` serve and gate `/music`, `/shared`, and `/api/disk-features`.
- `AccountService` and `AccountController` inject `SharedFolderAuditRecorder`, `SharedFolderAccessService`, and `SharedFolderAccountDeletionResourceCleaner`.
- `V012RetainSharedFolderWork` imports `sharedfolder` types and `V014ConsolidateMusicRuntimeState` imports `music` types.
- `website/build.gradle.kts` compiles `musicTransfer` and `musicTransferTest` against deleted packages.

```mermaid
flowchart LR
  Web["SecurityConfig & Views"] --> Music["dev.christopherbell.music"]
  Web --> Shared["dev.christopherbell.sharedfolder"]
  Account["AccountService & Deletion"] --> Shared
  V012["V012 Migration"] --> Shared
  V014["V014 Migration"] --> Music
  Manifest["DomainCollectionManifest (digest frozen)"]
```

### New Architecture

- `music`, `sharedfolder`, `musicTransfer`, and disk-feature switches are removed across Java, templates, static assets, YAML, and `ops/local`.
- `WebManifestConfiguration` retains `.webmanifest` MIME mapping without disk-feature interceptors.
- `V012RetainSharedFolderWork` uses literal retention defaults and `Clock`; `V014ConsolidateMusicRuntimeState` is a self-contained no-op bean preserving exact `id()` and `checksum()`.
- `MongoAccountDeletionOperations.cleanSharedFolderState` is a no-op preserving `AccountDeletionStep` enum compatibility; `AccountPermission` enum constants remain intact for existing MongoDB documents.

```mermaid
flowchart LR
  Web["SecurityConfig & Views"] --> Core["Core Tools, Void, WFL, Survive, Back Office"]
  Web --> ManifestCfg["WebManifestConfiguration"]
  Account["AccountService & Deletion"] --> Core
  V012["V012 (literal defaults)"] --> Mongo["MongoDB (test / prod)"]
  V014["V014 (no-op bean)"] --> Mongo
  Manifest["DomainCollectionManifest (unchanged)"] --> Mongo
```

#### Impact

- Reduces codebase size by ~250+ source/test files and removes Music and Shared Folder runtime overhead.
- Keeps production MongoDB manifest digest, migration records `V001`..`V015`, account permission deserialization, and deletion job enum compatibility intact.
- Eliminates the local `-MusicMediaToolsRoot` exclusion so every feature group runs on this host.

## Assumptions

- Production already ran `V012` and `V014`, so their stored records in `application_migrations` prevent `apply()` from re-running when `id()` and `checksum()` match.
- Existing production `accounts` documents may still store `SHARED_FOLDER_*` or `MUSIC_*` permission strings and require enum retention.
- `ops/production/windows/**` and `jna-platform-jpms` remain untouched in this PR to avoid unrelated churn outside PR 2 scope.

## Risks

- Changing `DomainCollectionManifest.java` or any migration `id()`/`checksum()` would crash production startup; mitigated by zero edits to manifest and explicit tests on `DIGEST`, `id()`, and `checksum()`.
- Deleting `DiskFeaturesWebConfiguration` directly would drop `.webmanifest` MIME mapping; mitigated by moving `webManifestMimeTypeCustomizer()` to `WebManifestConfiguration`.
- Deleting `MusicAndLunch*` test files wholesale would lose WFL contract coverage; mitigated by removing only Music assertions and keeping all WFL tests.
- Removed `/api/music/**`, `/api/shared-folder/**`, `/api/disk-features`, and `/shared-folder-auth-sw.js` hit `.anyRequest().authenticated()` without a custom entry point; unauthenticated callers receive HTTP `403`, and authenticated callers receive HTTP `404`.

## Definition of Done

- [x] Step 2 independent spec review verdict is `ready` with `0` blockers and reviewed copy saved.
- [x] All Music, Shared Folder, and `musicTransfer` code, templates, CSS, JS, YAML, `ops/local` switches, and tests are removed.
- [x] `DomainCollectionManifest.java`, `V001`..`V015` IDs/checksums, `AccountPermission`, and `AccountDeletionStep` are preserved.
- [x] `WebManifestConfiguration` preserves `.webmanifest` MIME mapping.
- [x] Full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passes on committed candidate SHA.
- [x] Isolated MongoDB `test` candidate boots and all remaining feature map groups pass locally.
- [x] Live Playwright checks confirm active routes work, removed HTML routes return `404`, and removed API/worker routes return `403` unauthenticated and `404` authenticated.
- [x] Screenshots visually inspected via `read_file` and candidate teardown leaves zero listeners.
- [x] Step 5 independent combined review returns `ready` with `0` blockers.

## Open Questions

- None.

## Implementation Notes

- Worktree provisioned at `C:\Users\Christopher\Developer\christopherbell.dev-worktrees\remove-music-shared` on branch `work/remove-music-shared` from `origin/main` (`ee3bc3c44f8489fdce677bab62a3932c95bdd1ce`).
- Assigned port `18000` (aux `18001..18003`).
- `AccountDeletionResourceCleaner` is deleted along with `SharedFolderAccountDeletionResourceCleaner`; `MongoAccountDeletionOperations.cleanSharedFolderState` becomes a documented no-op.
- Fixed runtime bug caught by tests: removed `sharedAudit` (`audit_event`) and `recycleItems` (`recycle_item`) `forExactKind(...)` lookups from `DomainAccountDeletionStore` because those deleted owner classes caused `IllegalStateException: Mongo domain owner type is unavailable.` during account deletion.
- Observed non-blocking SSE teardown stack traces (`AsyncRequestNotUsableException` / `AuthorizationDeniedException` on `/error` async dispatch) in `candidate.out.log` after browser contexts closed open streaming tabs; pre-existing and unrelated to Music/Shared Folder removal.
- Step 2 independent spec review (`d09ce0d3-635f-4568-b459-39fbe696f5a1`): `ready`, `0` blockers (fingerprint `141efea84f99fa26a9c5d3634bbbab5cca7e84b77db48fba93750758cf298ea6`).
- Step 5 independent combined review (`604d91f7-d818-4e16-9f23-2ff8c53c25aa`): `ready`, `0` blockers (candidate `56611a37466c41057ec80359c8b5450803347f20`).
- Non-blocking doc follow-ups noted by Step 5 reviewer: remove orphaned line 14 in `website/src/main/java/dev/christopherbell/admin/README.md` and line 11 in `website/src/main/java/dev/christopherbell/view/README.md`.
- CodeQL `js/xss-through-dom` fix (`bad80a15214f5a872a6599e3fbf423fb1e47cb87`): hardened `safeRedirectTarget` (`lib/util.js`) and added `safeNotificationTarget` (`components/nav.js`) to resolve targets from in-memory `this.notifications` instead of raw `data-target-url` DOM attributes, with unit tests in `nav-messages-link.test.js`.
- PR #1698 (`https://github.com/azurras/christopherbell.dev/pull/1698`) merged verified head `bad80a15214f5a872a6599e3fbf423fb1e47cb87` (with CodeQL `nav.js:585` fix) as `f57863acf7ed378bf86afb3f8e601e62baabeae9`. Production readback confirmed revision `f57863a`.
