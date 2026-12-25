# Spec: Burn down frozen Spring Modulith and ArchUnit debt

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `delivery-8-spec-reviewer` (`87d5186141eb7d316e193145352f0570c147c8c111c5bc861e4556c0ae3bba3c`)
- **Revision:** `c69ec1e1c269d9c2f146f8c20aa8c2860095d699`
- **Last Updated:** `2026-12-25`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/delivery8-archunit-burndown-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The frozen ArchUnit baselines hold `201` cross-area internal violations and `33` orchestration-direction violations that hide real module boundaries.

- `SharedFolderProperties`, `SharedFolderMediaProperties`, and `SharedFolderCatalogProperties` live under `dev.christopherbell.configuration`, causing `17` orchestration-direction and `17` cross-area entries from `sharedfolder`.
- `SharedFolderMediaProperties` also pulls `sharedfolder.media.MediaJobStatus` back into `configuration`.
- Nineteen non-controller classes depend directly on `dev.christopherbell.permission.PermissionService` instead of `dev.christopherbell.account.api.CurrentAccountPort` (sixteen migrated in this slice).
- `PermissionService.currentAccountIdOptional()` does not yet exclude Spring Security `AnonymousAuthenticationToken`.

## Goals
- Move `SharedFolderProperties`, `SharedFolderMediaProperties`, and `SharedFolderCatalogProperties` to `dev.christopherbell.sharedfolder.api` (`R-1`).
- Harden `CurrentAccountPort` and migrate cross-area `PermissionService` service callers to it (`R-2`).
- Shrink both frozen ArchUnit baseline files with zero new violations (`R-3`).
- Preserve all external APIs, configuration property prefixes, and runtime behavior (`R-4`).

## Non-Goals
- Do not add dependencies to `cbell-lib` or change `DomainCollectionManifest.DIGEST`.
- Do not modify `survive.css`, `thebell.css`, `/survive`, CSP directives, or frontend JavaScript.
- Do not weaken `LegacyModuleDependencyRules` or `ModularMonolithArchitectureTest`.
- Do not rewrite `@PreAuthorize("@permissionService.hasAuthority(...)")` SpEL expressions on controllers.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Move `SharedFolderProperties`, `SharedFolderMediaProperties`, and `SharedFolderCatalogProperties` from `dev.christopherbell.configuration` into `dev.christopherbell.sharedfolder.api`. Keep exact `@ConfigurationProperties` prefixes (`app.shared-folder`, `app.shared-folder.media`, `app.shared-folder.catalog`) and constructor signatures. Update `SharedFolderConfiguration`, `SecurityConfig`, `V012RetainSharedFolderWork`, all `sharedfolder` callers, and affected tests. |
| R-2 | Update `PermissionService.currentAccountIdOptional()` to exclude `AnonymousAuthenticationToken`. Add `boolean hasAuthority(String requiredRoleName)` to `dev.christopherbell.account.api.CurrentAccountPort` and implement it on `PermissionService`. Migrate cross-area non-controller service callers (`AdminActivityService`, `CommandCenterAccessService`, `CommandCenterActionService`, `ConversationService`, `MessageDeliveryService`, `MusicAccessService`, `NotificationInboxService`, `NotificationPreferenceService`, `PostService`, `HiddenPostThreadService`, `ReportModerationService`, `ReportSubmissionService`, `SharedFolderAccessService`, `RestaurantService`, `RestaurantImportWorkflowService`, `WhatsForLunchSessionService`) from `PermissionService` to `CurrentAccountPort` (in `PostService`, delegate package-private `getSelfId()` to `currentAccountPort.currentAccountId()`). |
| R-3 | Remove resolved entries from `website/src/test/resources/architecture-baseline/e847d3fd-3e97-4258-ac91-4674dc7531ae` and `d43885c7-3445-4783-9d92-9fd489c02033` (confirm net reductions of at least `17` orchestration-direction entries and `30` cross-area entries with zero new entries). |
| R-4 | Pass `ModularMonolithArchitectureTest`, Checkstyle, full `:website:test`, `:website:bootJar`, and 10 non-Music feature-map runtime groups on disposable MongoDB `test` with zero regressions and `0` leftover listeners. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | All three `SharedFolder*Properties` records reside in `dev.christopherbell.sharedfolder.api` with unchanged property prefixes. Zero `sharedfolder -> configuration.SharedFolder*Properties` entries remain in either baseline. |
| AC-2 | R-2 | `PermissionService.currentAccountIdOptional()` returns `Optional.empty()` for `AnonymousAuthenticationToken`. Migrated services depend on `dev.christopherbell.account.api.CurrentAccountPort`, not `PermissionService`. Unit tests cover the anonymous token guard and authority delegation. |
| AC-3 | R-3 | `d43885c7-3445-4783-9d92-9fd489c02033` drops from `33` to `<= 16` lines. `e847d3fd-3e97-4258-ac91-4674dc7531ae` drops from `201` to `<= 171` lines. Zero new baseline lines are added. `ModularMonolithArchitectureTest` passes. |
| AC-4 | R-4 | Full `.\gradlew.bat :website:check :website:bootJar` passes, and 10 non-Music feature-map groups pass on disposable MongoDB `test` with `0` leftover listeners. |

## Verification
Run architecture, unit, Checkstyle, and build suites. Run an isolated candidate session with disposable MongoDB `test` and 10 feature-map groups.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Verify package locations, run `SharedFolderPropertiesTest`, `SharedFolderCatalogPropertiesTest`, and `V012RetainSharedFolderWorkTest`. Inspect baseline diff. | PASS | All 3 `SharedFolder*Properties` moved to `dev.christopherbell.sharedfolder.api` with unchanged prefixes. Tests passed on `c69ec1e1`. Zero `sharedfolder -> configuration.SharedFolder*Properties` lines remain. |
| AC-2 | Run unit tests for `PermissionService` (`AnonymousAuthenticationToken`) and migrated services. Confirm imports via `git grep`. | PASS | `PermissionServiceTest` passed (`currentAccountIdOptionalExcludesDefaultAnonymousToken`). All 16 services migrated to `CurrentAccountPort`. `CommandCenterControllerTest` and `RestaurantVoteServiceContractTest` passed. |
| AC-3 | Run `ModularMonolithArchitectureTest` and inspect exact before/after baseline line counts and diff. | PASS | `d43885c7-...` dropped `33 -> 16` (`-17`). `e847d3fd-...` dropped `201 -> 166` (`-35`). Zero new baseline lines added. `ModularMonolithArchitectureTest` passed on `c69ec1e1`. |
| AC-4 | Run `.\gradlew.bat :website:check :website:bootJar` and 10 non-Music feature-map groups on disposable MongoDB `test`. Confirm `0` leftover listeners. | PASS | `:website:check` (Checkstyle, JS, Pester `189/189`, and tests after 2 stub updates), `bootJar`, and `14/14` recorded runtime and Gradle cases passed. `/music` stayed excluded (missing `-MusicMediaToolsRoot`). `0` leftover listeners. |

## Architecture

### Current Architecture
- `sharedfolder` depends on `configuration.SharedFolder*Properties`, creating `17` orchestration-direction violations.
- Cross-area services depend directly on internal `permission.PermissionService`.

```mermaid
flowchart TD
    SF["sharedfolder.*"] -->|"orchestration violation"| CfgProps["configuration.SharedFolder*Properties"]
    Services["16+ cross-area services"] -->|"internal violation"| Perm["permission.PermissionService"]
```

### New Architecture
- `SharedFolder*Properties` live in published `dev.christopherbell.sharedfolder.api`.
- Cross-area services depend on published `dev.christopherbell.account.api.CurrentAccountPort`.

```mermaid
flowchart TD
    SF["sharedfolder.*"] --> ApiProps["sharedfolder.api.SharedFolder*Properties"]
    Cfg["configuration.SharedFolderConfiguration"] --> ApiProps
    Services["Cross-area services"] --> Port["account.api.CurrentAccountPort"]
    Perm["permission.PermissionService"] -.->|"implements"| Port
```

#### Impact
- Removes `17` orchestration-direction violations (`> 50%` reduction) and `30+` cross-area internal violations.
- Fixes `AnonymousAuthenticationToken` handling in `CurrentAccountPort`.

## Assumptions
- `SharedFolderConfiguration`'s `@EnableConfigurationProperties` binds moved records identically because their `@ConfigurationProperties` prefixes are unchanged.
- `-MusicMediaToolsRoot` is unavailable on this host, so `/music` stays excluded from local live runs.

## Risks
- Moving `@ConfigurationProperties` classes can miss a test or config import; mitigate with `.\gradlew.bat :website:check :website:bootJar` and runtime shared-folder feature-map proof.
- Changing `PostService` or another service constructor can break unit tests; mitigate by updating all affected test sites and running full `:website:test`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Spoke PR passes required CI, merges at the verified head, and live deployment readback succeeds.
- [x] Builder spec and durable verification report are validated and published to `main`.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-25` for project `christopherbell-dev`.
- Delivery 8 (item #5 of 6 requested upgrades: burn down frozen Spring Modulith and ArchUnit debt).
- Pre-edit spec review (`Delivery 8 Spec Reviewer`) returned `ready` with zero blockers. Baseline updates will be edited directly because `archunit.properties` disables auto-update.
- Combined code and evidence review (`Delivery 8 Combined Reviewer`) returned `ready` with zero blockers (`d43885c7-...` `33 -> 16`, `e847d3fd-...` `201 -> 166`, zero added lines).
- Spoke PR #1678 passed required CI, squash-merged at `c69ec1e1c269d9c2f146f8c20aa8c2860095d699` as `d19c1ea90748f7e885a9668daec5858d8e7e3716`, and live production serves `d19c1ea`.
