# Disable disk-backed website features through configuration

## Document Status

complete

## Objective

> [!IMPORTANT]
> Ship independent backend and browser configuration switches for Music, Radio and Shared Folder, with both off and filesystem roots configurable.

## Background

Music and Shared Folder have individual settings. Production Music defaults on, admin navigation exposes both tools through permissions, and media configuration and the Windows worker use fixed drive defaults.

## Goals

- Disable disk-backed APIs, jobs and browser entry points through configuration (AC-1, AC-2).
- Configure storage locations through deployment or profile settings (AC-3).
- Deliver and verify the production release (AC-4).

## Non-Goals

| Excluded | Reason |
| --- | --- |
| Database storage, packaged web assets and infrastructure logging | These are dependencies of the website itself. |
| Moving or deleting existing files | This change controls access and location selection. |

## Acceptance Criteria

| ID | Done when |
| --- | --- |
| AC-1 | The backend switch is off by default and overrides per-feature settings. Direct media requests and background work cannot access configured roots while off. |
| AC-2 | The frontend switch is off by default and controls direct pages, navigation and playback entry points, subject to backend availability. |
| AC-3 | Media and shared folder roots can be supplied through configuration and nondefault paths resolve consistently. |
| AC-4 | The runtime-verified change lands through required CI and production readback confirms the merged release. |

## Inputs

- User request on 2026-11-29.
- Spoke origin/main f7bd5191fa73e1e12c1ccfba230da919ec089ed5. Inspected Spring profile YAML, feature property consumers, ContentViewController, nav.js and Windows startup scripts.

## Branch

codex/disk-backed-features-20261129 from spoke origin/main.

## Assumptions

- Disk-backed features refer to user-facing filesystem features such as media and file sharing.

## Open Questions

None.

## Design

Apply a backend master switch at startup and reuse the existing per-feature guards. Publish effective browser availability through server-rendered configuration. Keep the frontend switch independent of backend enforcement. Use configuration at the filesystem root boundary and preserve existing relative private directory names.

| Alternative | Tradeoff |
| --- | --- |
| Individual switches only | Each operator would have to disable every feature separately. |
| Browser-only control | Direct APIs and scheduled work could still use the disks. |

## Expected Changes

| File or area | Change |
| --- | --- |
| Spring configuration and Music/Shared Folder services | Enforce the backend switch and resolve configured roots. |
| Content views, shared templates and browser scripts | Apply frontend availability to pages and controls. |
| Windows production and local candidate tooling | Carry settings to the app and worker and support isolated verification. |
| Tests and feature documentation | Verify gating and custom roots and document re-enabling. |

## Task Breakdown

### Task 1 - Gate disk features and configure roots

Required skill: write-chris-street-style-code

| Contract | Detail |
| --- | --- |
| **Dependencies** | None. |
| **Files** | website/src/main/resources/application.yml, website/src/main/resources/application-prod.yml, website/src/main/resources/META-INF/spring.factories, website/src/main/java/dev/christopherbell/view/content/ContentViewController.java, website/src/main/resources/static/js/components/nav.js, ops/production/windows/service/Start-ChristopherBellDev.ps1, ops/production/windows/service/Start-SharedFolderMediaWorker.ps1 and their owning feature areas and tests. |
| **Symbols** | MusicProperties.enabled, SharedFolderProperties.enabled, toolsMenuItems, getMusicPage, getSharedFolderPage, Read-ProductionEnvironment and the shared folder worker roots. |
| **Inspection** | Read the listed configuration and entry points at f7bd5191fa73e1e12c1ccfba230da919ec089ed5. Existing service guards consume the feature properties and Windows startup uses an explicit environment allowlist. |
| **Behavior** | Default to disabled at the backend and frontend, with independent config values and configurable roots. |
| **Invariants** | Preserve permissions and safe filesystem boundaries when re-enabled. Preserve stored files. |
| **Boundary/API** | Spring configuration governs feature access. Browser availability exposes booleans only. |
| **Effects and failures** | Disabled features must avoid feature disk access. Requests to disabled entry points return an unavailable response. |
| **Tests and evidence** | Cover master-off with feature flags on and re-enable with alternate roots. |
| **Verification** | Run native Java, JavaScript and changed operations checks, then exercise the committed candidate using verify-local-app. |

## Test Plan

| AC | Native check | Local runtime check |
| --- | --- | --- |
| AC-1 | Backend configuration and feature guard regression tests | Confirm off with feature flags on and use sentinel roots. |
| AC-2 | View and navigation regression checks | Load a signed-in page and exercise direct routes in off and on modes. |
| AC-3 | Config binding and worker checks | Use disposable alternate roots and verify the application resolves them. |
| AC-4 | Required PR CI | Publish committed candidate runtime evidence before PR creation and confirm production commit after merge. |

Rerun affected runtime checks after any runtime-affecting edit.

## Rollback or Recovery

Restore configured switches and paths through the documented release configuration. Use the supported deployment rollback if startup regresses.

## Risks

| Risk | Likelihood | Mitigation |
| --- | --- | --- |
| A background worker or persistent player bypasses UI gating | Medium | Trace their independent startup and test off and on states. |
| Missing or mismatched roots after re-enable | Medium | Document all roots and verify with alternate disposable paths. |

## Implementation Log

### 2026-11-29 - Apply feature switches to application and worker

- **Change:** Added a public endpoint that returns only browser visibility booleans. The deploy command disables or configures the Windows media worker from the protected application settings.
- **Reason:** The navbar and persistent player share JavaScript across page templates, and the Windows worker has an independent disk-polling process.
- **Impact:** Disabled application properties override individual feature flags, the worker is stopped when disabled, and deployment smoke candidates force both master switches off. Custom worker roots are passed through a protected file with no application secrets.

### 2026-11-29 - Restore Builder validation for the plan checkpoint

- **Change:** Added missing schema structure to three existing Survive records, preserving their recorded text and evidence, and updated the generated report index.
- **Reason:** The hub validator rejected these existing records before plan publication.
- **Impact:** Builder validation passed and the disk-feature plan was published. The prerequisite documentation correction is commit 9cffea8.

### 2026-11-29 - Restore pinned media tool provisioning

- **Change:** Pointed the existing FFmpeg manifest at the vendor release asset with the identical SHA-256. Deployment provisions the configured Music tool root when needed. The isolated candidate accepts a preverified tool root.
- **Reason:** The previous package URL returned 404, which broke re-enabling on a new private root.
- **Impact:** The test downloaded and verified the existing pinned package from the replacement URL. The application still requires the verified tools when Music is enabled.

## Outcome

> [!TIP]
> Production serves merge 8273c35. Both switches are off. The Windows media worker is stopped and its startup type is Disabled.

| AC | Result | Evidence |
| --- | --- | --- |
| AC-1 | The backend switch blocked the media APIs and left the candidate roots uncreated. Production stopped the worker. | [Runtime report](../test-reports/2026-11-29-13-11-christopherbell-dev-disk-backed-feature-switches.md) |
| AC-2 | Signed-in navigation respected the frontend switch. Production reports both features hidden. Both page routes returned HTTP 404. | [Production availability](https://www.christopherbell.dev/api/disk-features) |
| AC-3 | Shared Folder served a fixture from the configured root. The enabled Music candidate used a separate configured tool root. | [Runtime report](../test-reports/2026-11-29-13-11-christopherbell-dev-disk-backed-feature-switches.md) |
| AC-4 | All five required checks passed. Production readiness returned UP on merge 8273c35. | [Pull request](https://github.com/azurras/christopherbell.dev/pull/1640) · [Production version](https://www.christopherbell.dev/actuator/info) |

## Project

christopherbell-dev

## Plan Format

task-contract-v2
