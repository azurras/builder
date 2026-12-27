# Spec: Remove unused tools, legacy content, and command center bloat

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `76bf59fb-a1af-407c-b84d-21ce013e8818` (`052a6fdc74103ec3da0d8dd3be2fd841e358668b1dcb7af508c47cf67b740a0d`)
- **Revision:** `7126823415aea170a2f60bce9ce9057be3baecc0`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\remove-tools-and-relics\implementation-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The website keeps unused tools, legacy content pages, and Windows host control code. These modules increase build size, test surface, and maintenance cost.

- `dev.christopherbell.sitemonitor` adds 17 Java files, routes, UI scripts, and account-deletion coupling for an unused pilot.
- `dev.christopherbell.vehicle` adds 46 Java files, NHTSA/random-VIN config, UI scripts, and styles for an unused decoder.
- The standalone `/zip-coordinates` page and public `GET /api/location/zip/{zipCode}` endpoint duplicate internal lookup support.
- `dev.christopherbell.blog`, `dev.christopherbell.photo`, `/thebell`, `/thebell/tony`, and `/software-handoff-kit` keep dead routes and assets.
- `dev.christopherbell.admin.commandcenter` mixes Windows power controls, OSHI metrics, and LibreHardwareMonitor downloads into Back Office.

## Goals
- Remove Website Monitor code, routes, UI, configuration, and account-deletion hooks (`R-1`).
- Remove VIN Decoder code, routes, UI, configuration, and styles (`R-2`).
- Remove the standalone `/zip-coordinates` UI and public lookup endpoint while preserving `ZipCoordinateLookup` and admin import (`R-3`).
- Remove legacy blog, photo, The Bell, and `/software-handoff-kit` routes, packages, templates, styles, and smoke-check entries (`R-4`).
- Remove Command Center host-control bloat, OSHI dependency, and sensor build tasks while retaining database health probes and Back Office (`R-5`).
- Preserve production MongoDB schema compatibility by leaving `DomainCollectionManifest.java` and migrations `V001`..`V015` unchanged (`R-6`).
- Update navigation, command palette, sitemap, security rules, rate limits, feature maps, docs, and tests to match (`R-7`).

## Non-Goals
- Do not modify `music`, `sharedfolder`, `whatsforlunch`, `federation`, or `post.expiration`.
- Do not drop or mutate any MongoDB collections or production data.
- Do not remove `net.java.dev.jna:jna-platform-jpms`, because `sharedfolder` still uses it.
- Do not push, open a pull request, merge, or modify Builder `main` or `docs/specs/`.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Delete `dev.christopherbell.sitemonitor`, `/site-monitor`, its template, JS, rate-limit rule, additive factory entries, `MonitorAccountAccess`, and account-deletion hooks. |
| R-2 | Delete `dev.christopherbell.vehicle`, `/vin-decoder`, its template, JS, `.vin-decoder-*` CSS, rate-limit rule, and `vehicles.*` YAML properties. |
| R-3 | Delete `/zip-coordinates`, its template, JS, `.zip-coordinate-*` CSS, and `GET /api/location/zip/{zipCode}`, while keeping `ZipCoordinateLookup` and admin `POST /api/location/zip/import/census`. |
| R-4 | Delete `dev.christopherbell.blog`, `dev.christopherbell.photo`, `/blog`, `/photos`, `/photos/usage`, `/thebell`, `/thebell/tony`, `/software-handoff-kit`, templates, JS, `thebell.css`, YAML config, and `/blog` smoke probes. |
| R-5 | Delete Command Center host, action, log, metric, sensor, and UI files, `oshi-core`, and Gradle sensor tasks. Move database health probes to `dev.christopherbell.admin.health`. |
| R-6 | Leave `DomainCollectionManifest.java` byte-identical and keep migrations `V001`..`V015` registered with exact `id()` and `checksum()` values. |
| R-7 | Remove deleted entries from `SecurityConfig`, `PublicSitemapService`, `nav.js`, `command-palette.js`, `api.js`, `back-office.html`, `back-office.js`, `ops/local/features/workflows.py`, docs, and tests. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | No `sitemonitor` package, `/site-monitor` route, `MonitorAccountAccess`, or `site_monitor_*` factory/deletion hook remains, and `GET /site-monitor` returns `404`. |
| AC-2 | R-2 | No `vehicle` package, `/vin-decoder` route, `.vin-decoder-*` CSS, or `vehicles.*` config remains, and `GET /vin-decoder` returns `404`. |
| AC-3 | R-3 | `GET /zip-coordinates` and `GET /api/location/zip/78701` do not serve public content; `ZipCoordinateLookup` stays wired to Canes Box Tracker and `POST /api/location/zip/import/census` stays admin-protected. |
| AC-4 | R-4 | No `blog`, `photo`, `/thebell`, or `/software-handoff-kit` code, route, or template remains; `GET /blog`, `/photos`, `/photos/usage`, `/thebell`, `/thebell/tony`, and `/software-handoff-kit` return `404`. |
| AC-5 | R-5 | No Command Center UI, controller, sensor task, or `oshi-core` dependency remains; `GET /command-center` returns `404`; `/actuator/health/readiness` reports `UP` using `dev.christopherbell.admin.health`. |
| AC-6 | R-6 | `git diff` shows zero changes to `DomainCollectionManifest.java` and `V001`..`V015` migration classes; `DomainCollectionManifestTest` and isolated clean-DB bootstrap pass. |
| AC-7 | R-7 | `:website:check`, `:website:bootBuildInfo`, `:website:bootJar --rerun-tasks`, Node JS tests, and surviving non-Music feature groups pass with zero leftover listeners. |
| AC-8 | R-7 | Playwright renders `/`, `/canes-box-tracker`, `/void`, `/back-office`, and `/survive` in desktop and mobile views with zero unexpected console errors and updated screenshots. |

## Verification
Run targeted checks covering both passing controls and negative counterexamples against the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Grep repository for deleted `sitemonitor` symbols; run `AccountDeletionServiceTest`, `MongoAccountDeletionOperationsTest`, and live `GET /site-monitor` expecting `404`. | PASS | `0` stray `website/src/main/` hits; Gradle tests passed; live `GET /site-monitor` returned `404`; `Tools` feature group passed. |
| AC-2 | Grep repository for deleted `vehicle` symbols and `vehicles:` YAML; run live `GET /vin-decoder` expecting `404`. | PASS | `0` stray `website/src/main/` hits; Gradle tests passed; live `GET /vin-decoder` returned `404`; `Tools` feature group passed. |
| AC-3 | Run `LocationControllerTest`, `LocationControllerSecurityTest`, `CanesBoxZipLookupServiceTest`, and live `GET /zip-coordinates` expecting `404` plus `GET /api/location/zip/78701` expecting non-`200`. | PASS | `ZipCoordinateLookup` wired to Canes Box Tracker; `GET /zip-coordinates` returned `404`; `GET /api/location/zip/78701` returned `403` anon / `404` auth; `POST /api/location/zip/import/census` returned `403` anon; unit tests passed. |
| AC-4 | Grep repository for deleted `blog`, `photo`, `thebell`, and `software-handoff-kit` code; run live HTTP checks expecting `404` on all six removed URLs. | PASS | `0` stray `website/src/main/` hits; all removed URLs (`/blog`, `/photos`, `/photos/usage`, `/thebell`, `/thebell/tony`, `/software-handoff-kit`, `/software-handoff-kit/preview`) returned `404`. |
| AC-5 | Inspect `website/build.gradle.kts` and `git grep oshi`; run `DatabaseHealthConfigurationTest`, `DatabaseHealthHttpSecurityIntegrationTest`, `MongoDatabaseConnectivityProbeTest`, live `GET /command-center` expecting `404`, and `GET /actuator/health/readiness` expecting `UP`. | PASS | `oshi-core` and sensor tasks removed (`jna-platform-jpms` kept); `admin.health` tests passed; `GET /command-center` returned `404`; `GET /actuator/health/readiness` returned `200` `{"status":"UP"}`. |
| AC-6 | Run `git diff -- website/src/main/java/dev/christopherbell/configuration/mongo/domain/DomainCollectionManifest.java website/src/main/java/dev/christopherbell/configuration/mongo/migration/`; verify `DomainCollectionManifestTest` and isolated MongoDB `test` boot. | PASS | `git diff --exit-code origin/main` returned `0`; `DomainCollectionManifestTest` passed; isolated `test` DB boot reached `Started Application` + `TestAdministratorBootstrap` with `0` `ERROR` lines. |
| AC-7 | Run `.\ops\local\Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, `node --test`, surviving non-Music feature groups via `Start-Candidate.ps1`, and `Stop-Candidate.ps1` listener check. | PASS | Full Gradle check, `bootBuildInfo`, `bootJar --rerun-tasks`, `jsTest`, and Pester suites passed; `13/13` cases across `10` non-Music feature groups passed (`Music` excluded locally: no `-MusicMediaToolsRoot`); `0` leftover listeners. |
| AC-8 | Run Playwright verification of `/`, `/canes-box-tracker` (including ZIP lookup UI), `/void`, `/back-office`, and `/survive` at desktop and `390x844` mobile sizes and inspect screenshots via `read_file`. | PASS | All active routes rendered with `0` console/server errors; `Check ZIP` visible and validates invalid ZIP; Back Office has zero Command Center/VIN/Blog controls; screenshots inspected via `read_file`. |

## Architecture

### Current Architecture
- `ToolsViewController` and `ContentViewController` serve unused tools, legacy content pages, `/software-handoff-kit` (`410`), and `/command-center` redirect.
- `admin.commandcenter` bundles database readiness probes with Windows power actions, OSHI host metrics, and LibreHardwareMonitor downloads.
- `DomainMongoOperationsFactory` and `DomainAccountDeletionStore` register additive `site_monitor_*` kinds outside `DomainCollectionManifest`.
- `LocationController` serves both public ZIP lookups and the admin Census ZCTA import used by Canes Box Tracker.

```mermaid
flowchart TD
    Views["View Controllers"] --> Removed["SiteMonitor, VIN, Blog, Photo, TheBell, ZIP UI"]
    Admin["admin.commandcenter"] --> Host["Power Actions, OSHI, Sensors"]
    Admin --> Health["Database Health Probes"]
    Location["LocationController"] --> ZipApi["ZipCoordinateLookup"]
    Canes["CanesBoxTracker"] --> ZipApi
```

### New Architecture
- `ToolsViewController` keeps only `/survive` and `/canes-box-tracker`.
- `ContentViewController` keeps `/`, `/back-office`, `/shared`, `/music`, and `/report`.
- `dev.christopherbell.admin.health` owns the five database connectivity and persistence identity classes with no Command Center dependency.
- `LocationController` exposes only admin-only `POST /api/location/zip/import/census`, while `ZipCoordinateLookup` remains intact for Canes Box Tracker and WFL.
- `DomainCollectionManifest.java` and `V001`..`V015` remain unchanged.

```mermaid
flowchart TD
    Views["View Controllers"] --> Active["Home, Void, WFL, Canes, Survive, Back Office"]
    Health["admin.health"] --> Ready["Actuator Readiness"]
    Location["LocationController (Admin Import)"] --> ZipApi["ZipCoordinateLookup"]
    Canes["CanesBoxTracker"] --> ZipApi
    Wfl["WhatsForLunch"] --> ZipApi
```

#### Impact
- Removes over 100 unused Java source and test files, legacy templates, scripts, CSS rules, `oshi-core`, and LibreHardwareMonitor build tasks.
- Production MongoDB schema digest and migration history stay identical for zero-risk startup.
- Visitors requesting removed routes receive standard `404` responses instead of `200`, `302`, or `410`.
- Production Watch and legacy Windows deploy smoke checks no longer fail on `/blog`.

## Assumptions
- `origin/main` commit `e8cd158f6a379c8a5bc4b22d355c9d7e32477449` is the baseline.
- `Music` local feature verification is excluded because `-MusicMediaToolsRoot` is unavailable on this host.
- Existing `DomainCollectionManifest.java` stores deleted owner types only as string names and does not load them at startup.
- `V001`..`V015` contain zero imports from any deleted package.
- `net.java.dev.jna:jna-platform-jpms` remains required by `sharedfolder/fs/`.

## Risks
- Deleting `PendingActionDocument` breaks `DomainCollectionManifestTest` if it still calls `Class.forName` on that class; update that assertion to test `AdminActivity` instead.
- Deleting `admin.commandcenter` drops readiness health checks unless moved; move the five health classes to `dev.christopherbell.admin.health` and update `LegacyMongoAccessBaselineTest`.
- Removing `site-monitor` without updating `DomainAccountDeletionStore` and `DomainMongoOperationsFactory` crashes account deletion; remove both additive entries together.
- Leaving `/blog` in `.github/scripts/Test-ProductionSite.ps1` or `Production.Deploy.psm1` causes post-merge watch alerts; update those probes and tests.
- Removing `command-center.css`, `thebell.css`, or `/zip-coordinates` breaks `feature-stylesheets.test.js`, `nav-messages-link.test.js`, `a11y-markup.test.js`, `public-content.test.js`, and `void-copy-hygiene.test.js`; update each test in step.
- Deleting `tools.css` selectors too broadly breaks Canes Box Tracker layout; remove only `.vin-decoder-*` and `.zip-coordinate-*` rules and verify visually.

## Definition of Done
- [x] All removed packages, routes, templates, scripts, styles, config keys, and Gradle sensor tasks are deleted.
- [x] `DomainCollectionManifest.java` and `V001`..`V015` are unchanged and `ZipCoordinateLookup` remains intact.
- [x] All acceptance criteria `AC-1` through `AC-8` pass on the committed candidate SHA.
- [x] Durable verification report is validated against this spec and saved under `.git/builder-evidence/`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Changes are committed on branch `work/remove-tools-and-relics` without pushing or merging.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev` (PR 1 of 4 site refocus teardown).
- Step 2 review (`76bf59fb-a1af-407c-b84d-21ce013e8818`): `ready`, `0` blockers, `5` warnings.
- Implementation addresses all five warnings: remove `/software-handoff-kit/preview` and verify 11 removed URLs return `404`.
- Remove site-monitor lease coupling and `hasStarted()` from `AccountDeletionService`.
- Exempt frozen manifest and migration files from grep checks and delete unused legacy image folders.
- Keep `Content` as a negative `404` feature group and check anonymous and authenticated `GET /api/location/zip/78701`.
- Rename MongoDB health probe thread names to `database-health-mongodb-*`.
- Step 5 combined review (`a25f85e5-85a8-43fc-9418-035925f90b4a`): `ready`, `0` blockers, `6` non-blocking warnings.
- Warnings noted: `/survive` mobile shot omitted; `Test-ProductionSite.ps1:6` doc says `blog`; `Production.Deploy.psm1:656` sets sensor env var; no `USER` `403` import test; Case 5 stdout truncated; reviewer lacked shell tool.
- Verified test counts (XML): `jsTest` `555/555`, `automation-pwsh7` `189/189`, `worker-pwsh7` `77/77`, `operations-pwsh7` `209/209` (1 skip), `operations-powershell51` `209/209` (1 skip), `DomainCollectionManifestTest` `5/5`, `LocationControllerTest` `2/2`, `LocationControllerSecurityTest` `2/2`, `CanesBoxZipLookupServiceTest` `3/3`, `DatabaseHealth*` `8/8`.
- Stop boundary: commit verified candidate on `work/remove-tools-and-relics` after Step 5 combined review (`ready`, `0` blockers). Do not push, open a PR, merge, or modify Builder `main` or `docs/specs/`.
- PR #1697 (`https://github.com/azurras/christopherbell.dev/pull/1697`) merged verified head `7126823415aea170a2f60bce9ce9057be3baecc0` as `ee3bc3c44f8489fdce677bab62a3932c95bdd1ce`. Production readback confirmed revision `ee3bc3c`.
