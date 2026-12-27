# Spec: Remove Federation and Void Post Expiration

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`bb3729b286c7fb3ac17b086956d87f4308ac782213a8993530998ee45511aeb2`)
- **Revision:** `905401828e36fa78032556757ccf1bbe5f883c10`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/remove-federation-and-void-post-expiration-plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Christopher Bell refocused `christopherbell.dev` into a smaller personal site. Two unused subsystems remain in the codebase and increase complexity, startup requirements, and maintenance cost.

- The ActivityPub federation subsystem (`dev.christopherbell.federation`, secret initializer, consent APIs, and discovery routes) is unused and adds startup key requirements.
- The 24-hour Void post expiration mode (`posts.expiration.enabled: false`) leaves dead schedulers, dual-mode conditionals, countdown timers, and vanished-post templates across backend and frontend code.
- Windows production smoke scripts (`ops/production/windows/modules/Production.Deploy.psm1` and `ops/production/windows/modules/Production.AutoDeploy.psm1`) still check `/.well-known/nodeinfo` and `/nodeinfo/2.1`, which would trigger rollback after federation removal.

## Goals
- Remove all ActivityPub federation code, configuration, endpoints, consent UI, repository methods, and federation-only tests (`R-1`).
- Remove unused Void 24-hour post expiration code, scheduler, config, dual-mode UI/JS/CSS, repository methods, and expiration-only tests (`R-2`).
- Keep `DomainCollectionManifest.java`, `DomainCollectionManifest.js`, and all migrations `V001` through `V015` byte-identical for production MongoDB safety (`R-3`).
- Keep existing production `Account` and `Post` documents readable when legacy federation or expiration fields exist (`R-4`).
- Keep What's For Lunch, Survive, Canes Box Index, `ZipCoordinateLookup`, Void core, and lean `/back-office` intact (`R-5`).
- Update Windows production smoke checks and local candidate scripts so deployment and local runs do not probe removed federation routes (`R-6`).

## Non-Goals
- Do not modify `website/src/main/java/dev/christopherbell/configuration/mongo/domain/DomainCollectionManifest.java` or `ops/production/windows/scripts/DomainCollectionManifest.js`.
- Do not delete, rename, or change the `id()` or `checksum()` of migrations `V001` through `V015`.
- Do not drop, mutate, or migrate any production MongoDB collection or document.
- Do not weaken `SecurityConfig.isSafePublicHtmlPath()` namespace blocks for `/api`, `/.well-known`, `/nodeinfo`, or `/ap`.
- Do not remove or alter What's For Lunch (`/wfl`, `/wfl/top-liked`, `/wfl/favorites`, `/wfl/restaurants/{id}`), `ZipCoordinateLookup`, `/survive`, `/canes-box-tracker`, or `/back-office`.
- Do not modify `docs/specs/`, `docs/specs/index.md`, or Builder `main`.
- Do not merge or push the spoke branch automatically in this task.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove `dev.christopherbell.federation`, `FederationSecretApplicationContextInitializer`, `META-INF/spring.factories` entry, consent DTOs/endpoints, `Account` federation fields (`federationEnabled`, `federationEnabledOn`, `federationIdentity`), `Post.federationOutboundEligible`, federation `AccountRepository`/`PostRepository` methods (`findByUsernameIgnoreCaseAndStatusAndFederationEnabledTrue`, `findByIdInAndStatusAndFederationEnabledTrueOrderByUsernameAsc`, `findFederationEligibleAfter`, `findFederationOutboxPage`), `SecurityConfig` federation routes/filter, federation config keys, UI/JS/CSS, and federation tests. |
| R-2 | Remove `posts.expiration.*` config, `dev.christopherbell.post.expiration`, `dev.christopherbell.post.api.PostExpirationAggregation`, expiration scheduler, `Post.expiresOn`, expiration `PostRepository` methods (`findByExpiresOnLessThanEqual`, `countByExpiresOnAfter`, `findByExpiresOnAfter`, `findByExpiresOnIsNull`) and `requireActiveExpiration` flag on `editIfUnchanged`, `post-vanished.html`, `postExpirationEnabled` model/template conditionals, `feedSort` Expiring Soon UI, dual-mode lifespan/keep-alive JS/CSS, and expiration-only tests. Keep `Post.lastExtendedOn` for active-like discovery ordering. |
| R-3 | Keep `DomainCollectionManifest.java`, `DomainCollectionManifest.js`, and migrations `V001` through `V015` (`V006`, `V007`, `V010` included) completely intact with exact `id()` and `checksum()` values. |
| R-4 | Ensure MongoDB deserialization ignores removed legacy fields (`federationEnabled`, `federationEnabledOn`, `federationIdentity` on `Account`; `federationOutboundEligible` and `expiresOn` on `Post`). |
| R-5 | Preserve core Void actions (post, like/heart, reply, delete tree, bookmark/saved, drafts, inline edits, SSE, profiles, DMs, notifications), What's For Lunch, Survive, Canes Box Index, `ZipCoordinateLookup`, and `/back-office`. Extract `dev.christopherbell.post.lifecycle.PostLifecycleService` preserving current `expirationEnabled=false` write behavior. |
| R-6 | Remove `/.well-known/nodeinfo` and `/nodeinfo/2.1` from Windows production smoke paths in `ops/production/windows/modules/`, update `Production.Deploy.Tests.ps1` count (`22` to `16`), and remove `-EnableFederationDiscovery` from `ops/local/Start-Candidate.ps1`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Zero references to `dev.christopherbell.federation`, `FederationSecretApplicationContextInitializer`, `/self/federation`, or `app.federation.*` remain in `website/src/main`. On the running candidate, unauthenticated `GET` to `/.well-known/webfinger`, `/.well-known/nodeinfo`, `/nodeinfo/2.1`, `/ap/users/test`, and `/api/accounts/2026-07-28/self/federation` is rejected (`401` or `403`, never `200`), and authenticated `GET` returns `404`. |
| AC-2 | R-2 | Zero references to `posts.expiration`, `postExpirationEnabled`, `PostExpirationService`, `PostExpirationAggregation`, `post-vanished.html`, or `Expiring Soon` remain in `website/src/main`. Missing `/p/{id}` returns HTTP `404` with a content-free `post-not-found.html` page. |
| AC-3 | R-3 | SHA-256 hashes of `DomainCollectionManifest.java`, `DomainCollectionManifest.js`, `V006EnsureFederationActorIndex.java`, `V007EnsureFederationOutboundIndexes.java`, and `V010BackfillPostExpirationMetrics.java` match baseline `f57863acf7ed378bf86afb3f8e601e62baabeae9`. Clean test DB bootstrap applies `V001` through `V015`. |
| AC-4 | R-4 | An automated MongoDB test inserts raw `Account` and `Post` documents containing removed `federationEnabled`, `federationEnabledOn`, `federationIdentity`, `federationOutboundEligible`, and `expiresOn` fields and confirms Spring Data MongoDB reads them without error. |
| AC-5 | R-5 | All Gradle checks (`:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`), Node JS tests, and all 9 remaining feature map groups (`seed 42`) pass against the isolated test candidate. |
| AC-6 | R-5 | Playwright checks `/`, `/void`, `/p/{id}`, `/u/{handle}`, `/profile`, `/messages`, `/notifications`, `/wfl`, `/canes-box-tracker`, `/back-office`, and `/survive` in dark/light `1440x900` and `390x844` viewports with zero console errors and zero horizontal overflow, using seeded fixtures and `-WithTestAdministrator` for authenticated pages. |
| AC-7 | R-6 | `Production.Deploy.psm1` and `Production.AutoDeploy.psm1` exclude removed federation smoke routes, Pester tests pass (`Production.Deploy.Tests.ps1` and `Production.AutoDeploy.Tests.ps1`), and `Start-Candidate.ps1` starts cleanly without `-EnableFederationDiscovery`. |
| AC-8 | R-5 | Candidate teardown completes cleanly with zero leftover listeners on assigned ports. |

## Verification
Run Gradle, Node, Pester, isolated MongoDB feature-map, and real-browser Playwright checks on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Grep `website/src/main` for removed federation symbols. Request `GET /.well-known/webfinger`, `/.well-known/nodeinfo`, `/nodeinfo/2.1`, `/ap/users/test`, and `/api/accounts/2026-07-28/self/federation` both unauthenticated (expect `401`/`403`) and authenticated (expect `404`). | PASS | Zero grep hits in `website/src/main`. Live candidate returned `403` unauthenticated and `404` authenticated for all 5 paths. |
| AC-2 | Grep `website/src/main` for removed expiration symbols and request `GET /p/missing-post` on the live candidate. Verify `/void` omits `Expiring Soon` and permanent Like UI renders. | PASS | Zero grep hits in `website/src/main`. `GET /p/missing-post` returned `404` with content-free copy; `/void` omitted `#feedSort` and expiration copy and rendered permanent `Like`/`Liked`. |
| AC-3 | Compare SHA-256 hashes of manifest and `V006`/`V007`/`V010` files against baseline and inspect isolated test startup log confirming `V001` through `V015` complete with unchanged digest. | PASS | All 5 baseline SHA-256 hashes matched byte-for-byte. Isolated MongoDB `test` applied `15` migrations (`001` through `015`). |
| AC-4 | Run a dedicated MongoDB deserialization regression test reading raw BSON `Account` and `Post` documents with removed federation and expiration fields. | PASS | `LegacyMongoDeserializationContractTest` passed `2/2` tests (0 failures, 0 errors). |
| AC-5 | Run `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, `node --test` (via `:website:jsTest`), and all 9 feature groups in `ops/local/features/map.json` with `--seed 42`. | PASS | Gradle passed (`201` JUnit suites / `1250` tests, `0` failures, `83` skipped; `424` JS tests; `189` automationPester). All 9 feature groups (`12/12` cases, `--seed 42`) passed. |
| AC-6 | Run Playwright across all listed routes in dark/light `1440x900` and `390x844` viewports. Seed a test post/user for `/p/{id}` and `/u/{handle}` and use `-WithTestAdministrator` for authenticated pages. Check zero console errors, zero horizontal overflow, and inspect captured PNG screenshots. | PASS | `33` route checks passed with `0` console/page errors, `0` visible `.alert-danger` alerts, and `0` horizontal overflow. Refreshed `post-dark-1440x900.png` and `void-dark-1440x900.png` visually inspected via `read_file`. |
| AC-7 | Run Windows PowerShell Pester tests for `ops/production/windows/tests/Production.Deploy.Tests.ps1` and `ops/production/windows/tests/Production.AutoDeploy.Tests.ps1`, and boot the candidate via `ops/local/Start-Candidate.ps1`. | PASS | Deploy Pester passed `252/252` tests. `Start-Candidate.ps1 -WithTestAdministrator` booted cleanly without `-EnableFederationDiscovery` or federation key. |
| AC-8 | Run `ops/local/Stop-Candidate.ps1` and confirm zero active listeners remain on the candidate and MongoDB ports. | PASS | `Stop-Candidate.ps1` reported `candidatePort=61317 listeners=0` and `mongoPort=61316 listeners=0` and removed both temp directories. |

## Architecture

### Current Architecture
- `AccountService`, `PostCreationService`, `AccountViewController`, and `SecurityConfig` couple directly to `dev.christopherbell.federation`.
- `FederationSecretApplicationContextInitializer` runs before bean binding through `META-INF/spring.factories`.
- `PostCreationService`, `PostInteractionService`, `PostEditingService`, `PostBookmarkService`, `PostThreadService`, `PostFeedService`, `VoidDiscoveryQueryRepository`, and `PublicSitemapService` depend on `PostExpirationService` and `posts.expiration.enabled`.
- `PostExpirationService` mixes unused 24-hour expiration logic with required post counter updates (`likesCount` and `threadReplyCount` decrement on reply delete) and recursive post tree deletion. When `posts.expiration.enabled` is `false`, root reply-like and new-reply root counter increments are no-ops.
- `Production.Deploy.psm1` and `Production.AutoDeploy.psm1` list `/.well-known/nodeinfo` and `/nodeinfo/2.1` as mandatory smoke routes.

```mermaid
flowchart TD
    Req["HTTP / Browser Request"] --> Sec["SecurityConfig + FederationNoStoreFilter"]
    Sec --> Fed["federation package"]
    Sec --> Acct["AccountService + Consent API"]
    Acct --> Fed
    Sec --> Post["Post services"]
    Post --> Fed
    Post --> Exp["PostExpirationService (expiration + counters + delete tree)"]
    Boot["spring.factories"] --> Init["FederationSecretApplicationContextInitializer"]
    ProdSmoke["Production.Deploy smoke checks"] --> NodeInfo["/.well-known/nodeinfo & /nodeinfo/2.1"]
```

### New Architecture
- `dev.christopherbell.federation`, `FederationSecretApplicationContextInitializer`, consent APIs/UI, `dev.christopherbell.post.expiration`, `dev.christopherbell.post.api.PostExpirationAggregation`, and `posts.expiration.*` are deleted.
- A focused `dev.christopherbell.post.lifecycle.PostLifecycleService` and `PostLifecycleStore` (`MongoPostLifecycleStore`) preserve exact `expirationEnabled=false` write behavior. `applyLikeTransition(post, delta, changedOn)` updates `likesCount` (plus `lastUpdatedOn` and `lastExtendedOn` when `delta > 0`) via `incrementCounterAndDeadline(..., deriveDeadline=false)`. `deletePostTree(post)` removes the subtree, its likes, and decrements `threadReplyCount` on the root for reply deletion.
- `Account`, `Post` (retaining `lastExtendedOn` for active-like discovery ordering, removing `expiresOn` and `federationOutboundEligible`), `PostFeedItemAssembler`, `PublicSitemapService`, and Void discovery repositories run permanently without expiration flags or federation hooks.
- Missing `/p/{id}` renders `post-not-found.html` with HTTP `404` and content-free copy.
- `SecurityConfig.isSafePublicHtmlPath()` keeps `/api`, `/.well-known`, `/nodeinfo`, and `/ap` blocked so unauthenticated probes fail closed (`401`/`403`) and authenticated probes return `404`.
- `DomainCollectionManifest.java`, `DomainCollectionManifest.js`, and `V001` through `V015` stay byte-identical.
- `Production.Deploy.psm1` and `Production.AutoDeploy.psm1` check only the 8 active site routes (`16` public hostname checks across 2 hostnames).

```mermaid
flowchart TD
    Req["HTTP / Browser Request"] --> Sec["SecurityConfig (strict namespace blocks, no federation routes)"]
    Sec --> Acct["AccountService (core accounts only)"]
    Sec --> Post["Post services (permanent threads)"]
    Post --> Life["PostLifecycleService (likesCount + delete tree)"]
    Sec --> WFL["What's For Lunch / Survive / Canes / Back Office"]
    ProdSmoke["Production.Deploy smoke checks"] --> ActiveRoutes["8 active routes (16 public checks)"]
```

#### Impact
- Removes the `federation` subsystem and unused expiration code, scheduler, templates, and JS branches.
- Removes the startup dependency on `federation-key-encryption-secret.bin` for the Spring Boot application.
- Preserves 100% compatibility with existing production MongoDB schema digest, migration ledger (`V001` through `V015`), and legacy document fields.
- Prevents auto-deploy rollback by removing dead nodeinfo smoke checks in the same PR.

## Assumptions
- The worktree starts from `origin/main` at `f57863acf7ed378bf86afb3f8e601e62baabeae9`.
- Windows production deployment uses `ops/production/windows/modules/Production.Deploy.psm1` and `ops/production/windows/modules/Production.AutoDeploy.psm1`.
- Linux `ops/production/linux/release.sh` is outside Windows autoDeploy and left unchanged unless tests require edits.
- Local candidate verification uses `ops\local\Start-Candidate.ps1` with `-WithTestAdministrator` and isolated MongoDB database `test`.

## Risks
- Risk: Removing `PostExpirationService` breaks like counts or cascading reply deletion. Mitigation: Extract permanent `PostLifecycleService` matching current `expirationEnabled=false` write behavior and verify in `PostServiceTest`, `MongoPostInteractionContractTest`, and live Playwright/feature tests.
- Risk: Legacy production `Account` or `Post` documents fail deserialization after field removal. Mitigation: Add an explicit MongoDB deserialization regression test with raw BSON containing removed `federation*` and `expiresOn` fields.
- Risk: Changing `DomainCollectionManifest` or migration `id()`/`checksum()` crashes production startup. Mitigation: Keep manifest and `V001` through `V015` untouched and verify SHA-256 hashes before review. Note `DomainMongoOperationsFactory.forExactKind(...)` throws `ClassNotFoundException` only if invoked for retired federation kinds, and zero active callers invoke it.
- Risk: Leaving `/.well-known/nodeinfo` or `/nodeinfo/2.1` in `Production.Deploy.psm1` causes production smoke check rollback. Mitigation: Remove both routes from deploy modules and tests and run Pester.
- Risk: Architecture tests (`LegacyModuleDependencyRules`, `architecture-baseline`) fail after removing `federation`. Mitigation: Update `LegacyModuleDependencyRules.java` and baseline files following commit `f57863ac`.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] `DomainCollectionManifest.java`, `DomainCollectionManifest.js`, and `V006`/`V007`/`V010` SHA-256 hashes match baseline.
- [x] Zero references to removed federation or expiration subsystems remain in `website/src/main`.
- [x] Durable verification report saved in `.git/builder-evidence/` and passes `validate_verification_report.py --spec`.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-27` for project `christopherbell-dev`.
- Baseline SHA: `f57863acf7ed378bf86afb3f8e601e62baabeae9` on branch `work/remove-fed-exp`.
- Prior draft fingerprint before Step 2 review fixes: `14b9b54ed9e5fdc971b02e5c33a31a779962e913e9d7f6160d2fcc50c6a33f03`.
- Immutable file baseline SHA-256 hashes:
  - `website/src/main/java/dev/christopherbell/configuration/mongo/domain/DomainCollectionManifest.java`: `7EBD4D4864A6D89C18A7D46F8C47C0DD18A642C92DA33E0BBEB85666D7C5E109`
  - `ops/production/windows/scripts/DomainCollectionManifest.js`: `1E5D3F055481E75FECB9DD5154C3E2692BEEDC0B51AC0054D4B262E6345D9BB5`
  - `website/src/main/java/dev/christopherbell/configuration/mongo/migration/V006EnsureFederationActorIndex.java`: `BFE7FE7D4AFAB1E3716485C6FBF61328EE0EE2E121619EEC8EE70661689A2B0E`
  - `website/src/main/java/dev/christopherbell/configuration/mongo/migration/V007EnsureFederationOutboundIndexes.java`: `61EC5199BFED2DB9C2738954314DB315754DF817CEEA448A2CEF3793807E1472`
  - `website/src/main/java/dev/christopherbell/configuration/mongo/migration/V010BackfillPostExpirationMetrics.java`: `DF43D145B246A9DB6F500CA54BF04EA0D337338E6C32E4BA8E93247D108C9281`
- `V006`, `V007`, and `V010` have zero imports from `federation` or `post.expiration`, so no code changes are needed inside them.
- Step 2 spec review: `independent-reviewer` (`1e339c1f-abc2-4007-8799-818da5466e6e`) -> `ready`, `0` blockers (`bb3729b286c7fb3ac17b086956d87f4308ac782213a8993530998ee45511aeb2`).
- Step 5 combined review: `independent-reviewer` (`16825ba2-4fab-4dbe-a066-460624adedff`) -> `ready`, `0` blockers on candidate `905401828e36fa78032556757ccf1bbe5f883c10` (non-blocking follow-ups recorded in review note).
- PR #1699 (`https://github.com/azurras/christopherbell.dev/pull/1699`) merged verified head `905401828e36fa78032556757ccf1bbe5f883c10` as `4e3d6e94d8d692b4be9578de5a80a13fa1f9bc7f`. Production readback confirmed revision `4e3d6e9`.
