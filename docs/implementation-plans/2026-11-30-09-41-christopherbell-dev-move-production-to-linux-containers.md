# Move christopherbell.dev production to Linux containers

## Status of Change

in-progress

## Overview

> [!IMPORTANT]
> Run the site on its existing Windows host in a Linux VM that starts before sign-in. Operators can diagnose a failed release, recover a service, and verify which commit serves the public site. The migration is complete only when the feature inventory, recovery drills and production readback pass.

## Problem

The production runbook binds the web app, MongoDB, tunnel, media worker and release process to Windows services, protected directories and a SYSTEM task. The repository's Compose file starts a development database. Running the application JAR in a Linux image alone would lose the production deployment checks, media tooling, access controls and physical-host operations. The production profile also points Command Center at Windows executables, a native sensor directory and a WinSW log. A standard operator can read a redacted status summary today, but some failures require protected detail to identify the step that failed. The inspected source revision is recorded under Branch. Installed settings and the active production SHA require separate readback.

## Goals

- Preserve public, account, admin and scheduled behavior, on-disk state and feature switches (AC-1, AC-3 through AC-7).
- Recover from host restarts, failed releases and loss of the guest while C: remains available with evidence an operator can read (AC-2, AC-8 through AC-11).
- Move traffic once, establish a single writer and prove the running release before retiring Windows services (AC-10 through AC-12).

## Non Goals

| Exclusion | Reason |
|---|---|
| UI redesign, product removals, enabling optional features or a database major upgrade | These would obscure regressions caused by moving platforms. The existing unified admin interface and site CSS are acceptance fixtures. |
| A second physical host, cloud migration or Kubernetes deployment | The requested topology retains Windows startup on the current machine. The owner selected local backups on C: and accepts the shared hardware failure risk. |
| Provisioning, production access changes, copying live data or switching traffic during planning | The current request ends at the reviewed and published plan. Future implementation and cutover are distinct actions. |

## Requirements

| ID | Acceptance condition |
|---|---|
| AC-1 | Every route, visible action, scheduled writer, operations command, integration, flag, secret and persistent path has a source, destination, owner and passing check. An unmapped item blocks cutover. |
| AC-2 | A cold Windows boot reaches the public health check before sign-in. Service exits recover unattended. A sustained readiness failure produces a bounded recovery attempt or an actionable alert. A maintenance hold survives reboot. |
| AC-3 | An isolated Linux candidate passes the feature matrix below, the Windows comparison and the same revision's native suite. Existing URLs, permissions, sessions, design and feature-switch precedence match. |
| AC-4 | Shared Folder and Music pass enabled and disabled journeys with the expected file contents, path confinement, quotas, tool identity, worker access and recovery after interruption. |
| AC-5 | The unified admin interface retains role checks, actions, physical-host telemetry and bounded log search. An authorized standard operator can read a redacted release failure with its stage, error and recovery action. |
| AC-6 | The migration reproduces database namespaces, collection options, counts and indexes, schema/ledger state, disk content, ownership and application identities from the same write boundary. Keys continue to verify existing tokens and actor identity. |
| AC-7 | Public TLS, trusted client address, redirects, cookies, rate limits, mail, federation and scheduled jobs match the recorded configuration. A second writer, message or job delivery fails the rehearsal. |
| AC-8 | A successful main-branch CI result can deploy the exact verified image without login. Failed checks, ambiguous image identity and requests-only commits preserve the active release. |
| AC-9 | Given an unreachable registry, interrupted deployment, failed migration or service crash, the operator can identify the cause and return to a verified serving state or documented safe hold without unrestricted host access. |
| AC-10 | A restore on an empty target and a timed cutover rehearsal meet the owner's recorded recovery point, recovery time, maintenance window and performance limits. |
| AC-11 | A controlled cutover keeps at most one authoritative writer set. Direct fallback requires proof that the handoff never committed and no live Linux writer started. A committed or uncertain handoff invokes post-transfer recovery, even if the site served no requests. |
| AC-12 | This planning request ends with the reviewed Builder plan. During later authorized delivery each application slice has candidate proof and a published report before its PR. Production closure requires public SHA, authenticated parity, recovery and observation evidence. |

## Design

### Runtime and ownership

Use one dedicated Linux VM on Hyper-V. Set VM automatic start to Always and graceful guest shutdown. Use a supported LTS distribution with Docker Engine and Compose. Enable the engine at guest boot. Store the approved Compose definition and release manifests on the guest. A boot unit validates mounts, identities and the durable active/maintenance marker before it admits writers. Reconcile service creation with Compose. Give long-running services exit restart policies and use health probes for readiness. Gated web/worker entrypoints must check the persistent writer fence on every start, including an engine restart. A held release stays fenced. A guest timer monitors repeated readiness failures, backs off and alerts. First prove that policy with disposable services in Task 2. Repeat the delayed-database boot, worker exit and failed readiness check with the integrated stack in Task 8.

| Component | Proposed Linux boundary and durable state |
|---|---|
| Website | Non-root Java 25 process. Use the Gradle-built JAR and revision metadata. Package templates, JS, CSS and resources together. Mount the feature-owned writable paths and a bounded plain Command Center log plus ECS JSON logs. Apply container CPU/memory limits tested with the JVM. |
| MongoDB | Private database service on Linux-native durable storage, independent of app/image lifecycle. Pin compatible server and database tools to the observed version and FCV. Separate app, backup, migration and restore identities with scoped credentials. Keep databases inaccessible from public and LAN interfaces. |
| Shared Folder and media | Mount distinct Linux-native originals and private system roots. The app owns permitted mutations. The lower-priority worker reads originals and verified tools, writes only processing subdirectories, and obeys job deadlines and cancellation. Preserve external consumers of the current roots or obtain owner sign-off on an equivalent access method before moving them. |
| cloudflared | Separate outbound connector with protected credentials. Preserve public hostname, origin protocol and TLS behavior. Restrict the origin listener to the connector network and local administrative probes. Trust forwarded addresses only from the controlled connector path. |
| Release and operations | A systemd timer outside the app owns the single deployment lock, immutable current/previous digests, durable operation IDs, rollback hold and redacted diagnostics. Expose fixed actions through the existing merged-request interface. Keep writing access to engine and protected configuration outside the web and operator accounts. |
| Physical Windows host | A small authenticated host service supplies allowlisted measurements and, if configured, physical reboot/shutdown/cancel. Bind it to a private host/guest path, authenticate both peers, restrict caller identity and operation type, enforce expiration and replay protection, audit outcomes. Keep separate endpoints/identities for observation and power. An app restart targets the app only. |

### Feature parity matrix

Collect a Windows baseline and replay the same fixture data, roles and normal entry points on Linux. Record both outcomes, a SHA and any intentional environment substitution. Expand each row into individual tests in Task 1.

| Surface | What to exercise through the deployed application |
|---|---|
| Public site, content and navigation | Home, tools and signed-in menus, photos, blog, redirects, static CSS/fonts/JS, canonical URLs and error pages. Compare status, links, assets, keyboard navigation and desktop/mobile screenshots. |
| Accounts and authorization | Signup, login, refresh/logout, resets via a mail sink, profiles, follows, preferences, account deletion, distinct roles/capabilities, denied access, cookies and cross-site request protection. Verify session continuity with a designated test identity. |
| Void, moderation and messages | Create/reply/like, feeds, report and resolve in Back Office, conversation and notification read/unread, reconnect and expiry. Check persistence across app restart. |
| Tools, external data and schedules | ZIP/location lookup, VIN, saved vehicles/NHTSA, Website Monitor, What's For Lunch imports and daily picks, Cane's weekly collection and review. Exercise success, timeout and retry with recorded fixtures. Verify schedule timezone, cursor and unique owner. |
| Survive | Load a saved character and world, resume a session, exercise supported multiplayer/combat and reconnect flows, check progression after restart. Compare the features present in the baseline. |
| Unified Back Office and Command Center | Open existing deep links, compare every admin tab and tool against the Windows inventory with current site CSS, verify unauthorized and signed-in roles, health, release SHA, physical CPU/GPU/disk/memory/temperature availability, trend history, plain log search/pagination, restart and power cancellation. |
| Shared Folder | Browse, upload/resume, concurrent mutation, download/range, rename/move/delete/recycle/restore, quotas/free space, preview, audit and permission failures. Compare bytes and metadata for case, Unicode and long names. |
| Music, Radio and media | Browse catalog, scan, artwork, playlists, stream/seek, radio tick, transcode known samples, cancel or restart a running job. Queue tracks and make an undoable metadata edit on the source before copy. After transfer, play the queued item and undo the edit using the preserved backup. Repeat on separate fixtures for reverse migration and empty-guest restore. A changed source must retain its conflict. Compare formats and timing tolerance. Exercise combined backend, frontend, Music and Shared Folder flags including fully disabled. |
| Federation, email and public discovery | Verify stable actor URLs and key fingerprints, WebFinger/NodeInfo, local delivery/inbox/outbox fixtures and retry/idempotence, allowed peers and outbound time fence. Match current switches. Use sink mail and a test peer in isolated environments. |
| Operations | Install/verify startup, deploy, auto-status/diagnostics, backup/restore, migration and inventory, rollback, ops requests, sensors, media tooling and credential rotation. Map every additional prod.cmd verb from source with its use case, permissions, failure and Linux equivalent. |

### Data and cutover checkpoints

Record effective production values by name, location, reader, rotation owner and a non-secret identity check. Include database credentials, JWT signing, federation encryption/key material, SMTP, connector and GitHub credentials. Deliver secrets as protected mounted files or service credentials with the minimum reader set. Restore existing signing/encryption material before first use. Test rotation, expiry, revocation and recovery in staging. Store recovery material outside the VM, encrypted under separately recoverable keys.

Pre-copy large immutable files while Windows serves. During an approved write freeze, drain requests, queues, app schedulers, worker, external file editors, deployments and database writers. Record the fence and last completed jobs. Take a consistent logical Mongo archive plus all required filesystem state. Final-sync changes and deletions using a dry-run manifest before applying them to the destination. Include file sizes, hashes, application IDs, timestamps, ownership mapping, private jobs and retention. Classify each cache as durable or reproducible. Rebuild only those proven reproducible. Music revision tokens include the filesystem file key, which can change on copy even when contents and timestamps match. Capture source path, durable track ID, observed revision and content hash while fenced. Before writer admission, match each proven unchanged destination file to its new revision. Update a stored reference only if it matched the source revision before copy and the destination content hash matches. Reconcile catalog entries, persisted radio queue revisions, eligible metadata undo records, backup file references and other disk-bound references identified in discovery. Preserve prior conflicts and the original undo deadline. Record the transformation in a scoped, idempotent ledger. Apply and verify the same procedure for reverse migration and empty-guest restore. Halt on ambiguous identity or unexplained divergence. Fail on unexplained skipped files, stale data, case collisions or incompatible permissions. Validate the destination before opening it to writes. Treat VM snapshots as a convenience. Independently restore an encrypted backup from C: to an empty guest.

Use a private staging name with separate tunnel credentials and restricted access. Suppress production email, federation delivery, imports, deployment requests, telemetry callbacks and scheduled mutations there. At cutover, persist the Windows fence across reboot. Route the public hostname to a maintenance responder that cannot access production state. Verify the connector and the intended image on an isolated clone. Overlapping connectors for one tunnel cannot reliably select an origin. Once the final restore is verified and all source writers are fenced, durably record Linux ownership and the release identity before admitting any process that could change the live target. MongoMigrationRunner acquires a database lease at site startup. From the handoff onward, including an interrupted start, use post-transfer recovery even if no user request succeeded. Keep Windows recoverable and fenced during the agreed observation window.

## Decisions

| Choice | Reason and alternative considered |
|---|---|
| Use the full Builder dev loop | The migration changes persistent data, service permissions and production deployment across the website, worker, database and host. These components must transfer together at cutover. |
| Dedicated Linux VM on the Windows host | Preserves the existing machine and an explicit pre-login startup chain. The inspected computer reports a hypervisor and a running VM management service. Docker Desktop with user sign-in adds a session dependency. A dedicated Linux machine can use the same guest deployment later if availability requires it. |
| One Compose stack with separate services | The worker and database have distinct permissions, limits, upgrade and recovery needs. A single container couples their failure and storage lifecycles. |
| Build once in CI and promote by digest | Removes the production compiler/build cache dependency. Retains source SHA, CI gating, candidate restore, promotion checks and an independently recoverable release agent. |
| Keep a minimal Windows adapter | Physical temperature and machine power remain Windows responsibilities. Separate host, guest and container labels keep alerts and administrative actions meaningful. |
| Retain Mongo schema and pinned compatible versions on first move | Makes platform parity and rollback measurable. A schema or major-version upgrade can have its own plan and recovery proof. |
| Preserve access through named operations and useful logs | A standard operator can trace and recover expected failures. Secrets, arbitrary shell commands, broad sudo, public database listeners and the Docker socket stay outside application and routine operator access. |

## Open Questions

| Decision owner | Evidence and deadline |
|---|---|
| Operator and host owner | In Task 1 identify the production machine, active SHA, available disk/RAM/CPU during peak, guest network, storage/backup location, external file consumers and available recovery access. Their confirmation gates provisioning in Task 2. |
| Site owner | Use measured backup/replay times and traffic to set maximum write loss, outage, recovery time, performance tolerances, fallback retention and soak duration before Task 8. Proposed cutover target is zero loss of acknowledged writes. Keep a fallback through at least one full cycle of each critical job or its witnessed equivalent. |
| Credential and service owners | Before Task 7 rehearsal, confirm who can recover keys, adjust Cloudflare routing and authenticate to GitHub registry and deployment records. Record the role and recovery method only. |
| Physical host owner | Confirm which sensors, host power features and external shares are configured and who may use them. Task 5 needs this baseline. Schedule any physical restart or irreversible production test separately. |

## Verification

| ID | Input, check and expected evidence |
|---|---|
| AC-1 | Reconcile route mappings, templates/menus, Java schedules, operational command dispatch, volumes and effective config with the signed inventory. Every entry has a test ID, owner and a result on each applicable platform. |
| AC-2 | On a designated rehearsal host boot from power-off, leave Windows signed out, observe VM, disks, engine, DB, app, optional worker, tunnel, timer and external HTTP 200. Kill one process, delay a dependency, inject a persistent unhealthy state and boot under hold. Check recovery times, bounded alerts and zero writes under hold. |
| AC-3 | Run Windows native checks and Linux Gradle build/JS checks, then the committed Linux image through verify-local-app. Drive the matrix with anonymous, member, operator and admin fixtures including denied requests. Save response evidence and screenshots with the exact SHA. |
| AC-4 | Use disposable Linux-native volumes with Unicode/case fixtures, overlapping uploads and a bounded media sample. Check byte hashes, access modes from both service identities, job outputs, cancel/retry and original contents after recreation. Use pre-copy queued tracks and unexpired edits on a new filesystem. Verify playback and undo on unchanged files, and continued conflict on a changed file. Disable backend with frontend enabled and verify routes/jobs remain gated. |
| AC-5 | Compare admin navigation, role denial, 15-minute trends, freshness/absence, log pagination and actions with challenges. In rehearsal disconnect the adapter and induce a release failure. A standard operator reads the correlation ID, stage, error and remedy. No secret appears in outputs. |
| AC-6 | Compare source/restore inventories, indexes with ordered keys, options, TTLs, counts per kind, migration ledger, file manifests and actor key fingerprint. Remove a fixture index/file and require comparison to fail. Test an existing session and decryption with designated fixture keys. |
| AC-7 | Through restricted ingress, test trusted and untrusted forwarded addresses, secure cookies/HSTS, redirect URLs, IP limiting, SMTP sink, authenticated discovery and configured peers. Pause/restart job owners and inspect claims, retries and external delivery counts. |
| AC-8 | Drive the release timer through unchanged main, requests-only, missing CI, failing CI, CI-green main, wrong digest, concurrent poll and candidate failure. Only the verified release promotes. GitHub deployment status, active manifest, Command Center and actuator agree on the expected SHA for an application release. |
| AC-9 | Interrupt promotion before and after publication, expire a token, lose registry access and cause a schema incompatibility. Confirm current cached image, durable hold, bounded retries, actionable diagnostics, and enforcement of the compatible rollback path. |
| AC-10 | Restore data, files, credentials and active/previous image manifests on an empty VM without access to its predecessor VM, using the protected archive on C:. Measure restore time, newest recoverable write and capacity. Compare normal and peak web latency, media throughput, backup duration and resource headroom with Task 1 thresholds. |
| AC-11 | On representative data, interrupt both sides of the ownership handoff and interrupt live application startup before any HTTP response. Prove the correct recovery branch each time. Fail back after unique Linux file and DB changes. The recovered authority retains both, serves the expected SHA, and has exactly one scheduler, worker and release agent set. Repeat the agreed checks at authorized production cutover. |
| AC-12 | Verify this plan's published Git blob. For later implementation, complete native checks before starting the committed candidate. Publish the candidate test report in Builder before opening any PR, including a draft, and rerun affected checks after runtime edits. At closeout read readiness, public content and actuator identity through the actual domain and record the agreed observation results. |

For routine candidate proof use the exact test profile and disposable loopback MongoDB on a non-production port with database `test`. Give a containerized test candidate a test-only network namespace where the disposable database is available on that exact loopback address. Exercise the existing V015 runner normally. Do not use the development Compose DB or a production credential. The guarded production deployment rehearsal is a different workflow. It starts the production-profile candidate on the bounded restore clone with scheduling off, credentials scoped to the clone, isolated file roots and external side effects suppressed. A candidate must never connect to writable live state.

## Implementation Notes

### 2026-11-30 - Record independent readiness review

- **Change:** Independent reviewer `/root/review` checked draft `8f57fcc60e4304f3857837d385f9cdbf06286e00` and found one dependency blocker. Task 2 now uses disposable guest services. Task 3 covers ordinary application journeys. Tasks 4–7 prove their own components and Task 8 exercises the complete stack.
- **Reason:** Boot and site checks must be executable before the production connector, host adapter and restore tooling exist. The reviewer rechecked the full revised draft `8c06cef7c390a389ff676341d86875da6ea20316` and returned `ready` with zero blockers. The native validator passed on that revision.
- **Impact:** The plan is ready to start read-only discovery when implementation is authorized. Owner decisions on capacity, recovery limits and the production window gate the later tasks. Implementation and production verification are pending.

### 2026-12-01 - Correct the cutover boundary and preserve Music revisions

- **Change:** A fresh independent review of published plan blob `fa3f6726a31c9131f0e59be572f57491f4197de1` found two blockers. Record the ownership handoff before any live Linux writer can start. Reconcile Music revisions from the fenced file manifest on each storage move.
- **Reason:** Application startup writes a migration lease before serving HTTP. The Music file revision includes a filesystem-specific key, and persisted radio queue items and undo records depend on that revision.
- **Impact:** Tasks 4, 6, 8 and 9 now require tests for pre-existing media references, stale-file rejection and crashes on both sides of the handoff. Independent re-review covers the complete revised plan.

### 2026-12-01 - Record independent approval after both fixes

- **Change:** Independent reviewer `/root/independent_migration_review` verified plan blob `713cff3245c48769d5a0a4eb3a33a46f61bbc0a0` against site commit `8c810a8384c405d6caf70afcea55a31b66c51ca4`. The reviewer reran the native validator and returned `ready` with zero blockers after reviewing all twelve acceptance criteria and nine tasks.
- **Reason:** The revised cutover sequence and recovery drills cover startup writes. The media tests cover queue entries and undo records created before the copy, including reverse migration, empty-host recovery and stale-file rejection.
- **Impact:** The plan is ready for implementation to begin with the read-only inventory. Capacity, recovery objectives, rehearsal results and owner authorization still gate production cutover.

### 2026-12-01 - Correct the delivery track and implementation handoff

- **Change:** Recorded the full dev loop under Decisions. This entry corrects the earlier note titled “Record independent approval after both fixes.” That verdict established technical readiness. Human approval to implement is pending.
- **Reason:** Builder now requires the delivery track and its rationale in the plan. Step 5 requires an authorized person to approve the published revision after independent review.
- **Impact:** Task 1 can begin after the approval record is complete. Production cutover retains its separate rehearsal and owner-authorization requirements.

### 2026-12-01 - Record technical readiness under the current dev loop

- **Change:** Independent reviewer `/root/independent_migration_review` returned `ready` with zero blockers on plan blob `bd43384c0d3aadf5bbcc9e788e2e27318860977b` against Builder `5a7acd55` and application `8c810a83`.
- **Reason:** The reviewer confirmed the full dev loop decision and the human approval procedure, verified the cutover and Music recovery safeguards, and passed the native plan validator and diff check.
- **Impact:** The reviewed plan is ready to publish. Implementation awaits explicit human approval of the published revision under step 5.

### 2026-12-01 - Record human approval and start the inventory

- **Change:** On 2026-12-01 the requester (Christopher) explicitly approved implementing published Builder revision `7945ee97a318b63bffd3a508dd5f27c6ef4ab604`. Approval reference: the reply “approved” in this Builder chat immediately following the revision-specific step 5 approval request.
- **Reason:** The published revision records the independent review verdict and the required full dev loop. The requester approved that revision after publication.
- **Impact:** Implementation begins with Task 1, the read-only production inventory. The separate owner decisions for provisioning and production cutover still apply.

### 2026-12-01 - Record Windows inventory and retiring disk constraint

- **Change:** Established the Windows baseline and completed the source inventory draft. The owner excluded the retiring A: drive from all migration work and accepts planned downtime.
- **Reason:** Production is healthy on an older release. Its deployer points to missing source and backup directories on the retiring drive. The independent backup destination and peak capacity are unverified.
- **Impact:** Use C: for inventory and isolated fixtures. All 15 live migrations match source. Preserve additive runtime records during restore. Keep Task 1 open until a retained storage layout, independent backup destination and recovery limits are established.

### 2026-12-02 - Record retained storage and fixture restore

- **Change:** Checked retained storage and ran a disposable MongoDB archive/restore on C:. The restored copy matched the collection names, document counts and normalized indexes for all 17 fixture collections. Dump took 0.06 seconds and restore took 0.52 seconds for a 3,915-byte archive. Both fixture listeners and temporary database state were removed.
- **Reason:** The initial comparison failed with the application still running and without index normalization. The repeat stopped the fixture writer and compared indexes by name. The timings establish a local tooling check for a tiny dataset.
- **Impact:** C: is the proposed local VM volume with about 1.26 TiB free at observation. B: is a separate internal disk on the same host. No USB backup disk or SMB mapping was visible. Task 1 still needs an off-host destination and a representative restore to establish recovery limits.

### 2026-12-02 - Record C drive backup destination

- **Change:** The owner chose C: for the migration backup in this chat. Use a protected directory outside the VM and its virtual disks. Keep A: excluded.
- **Reason:** There is no designated off-host backup destination. The owner explicitly chose local storage.
- **Impact:** Rehearse recovery into an empty guest from a verified C: archive. The VM and backup share the physical disk. Recovery from loss of C: is outside the approved backup scope.

### 2026-12-02 - Record initial MongoDB archive on C drive

- **Change:** Created a 6,910,300-byte online MongoDB archive in the protected migration backup directory on C:. The archive passed the native restore dry run. Recomputing SHA-256 matched the saved sidecar.
- **Reason:** The owner selected C: for backup. This initial capture establishes the local backup path and verifies that MongoDB tools can read the archive.
- **Impact:** Use a new backup during the cutover write freeze. The online archive does not establish a consistent cutover point, empty-guest recovery time or filesystem parity.

### 2026-12-02 - Record successful isolated production archive restore

- **Change:** Restored the verified C: production archive into a disposable MongoDB instance on a non-production loopback port and a separate restore namespace.
- **Reason:** An actual restore verifies more than a dry run. MongoDB restored the archive in 2.25 seconds. The restored copy had 14 collections, 126 indexes, 15 applied migrations, one TARGET_ACTIVE ledger entry and one saved Survive world.
- **Impact:** The documented local archive is recoverable in the Windows rehearsal. Both fixture processes and the temporary database files were removed. Linux guest setup, write-freeze timing, media parity and full service recovery remain to be measured.

### 2026-12-02 - Record independent review of local backup scope

- **Change:** The independent reviewer returned ready with zero blockers on blob 628d84454cdb22a99d6a85ce7722dca338e083ec.
- **Reason:** Task 6 now writes backups to protected storage on C: and restores from that location into an empty guest.
- **Impact:** The owner's local backup decision applies. Empty-guest recovery remains to be demonstrated on Linux.

### 2026-12-02 - Record Ubuntu and Docker rehearsal startup

- **Change:** Installed Ubuntu 24.04.5 LTS on the isolated Generation 2 Hyper-V rehearsal VM on C:. Installed Docker Engine 29.10.1 and Compose 5.8.1. The guest uses the Default Switch, SSH key authentication and a loopback-only HTTP fixture. Configured the VM to start with Hyper-V and shut down gracefully.
- **Reason:** The native console helper could not launch from the retired workspace. The verified Ubuntu image and unattended installer completed on the rehearsal virtual disk. The Docker smoke container passed.
- **Impact:** The private fixture returned its expected body after Docker daemon restart and after guest reboot. A changed boot ID and the pinned SSH identity confirmed the guest restart despite its DHCP address changing. Windows cold boot before sign-in, persistent writer fencing and the full Linux application restore remain unverified.

### 2026-12-02 - Record Linux maintenance and archive restore proof

- **Change:** Verified the disposable writer ran when admitted and skipped under a maintenance hold or when its volume marker was absent. After a guest reboot the hold persisted, the writer stayed blocked and the private HTTP fixture recovered. Restored the checksum-verified C: archive into MongoDB 8.3.2, FCV 8.3, in a network-disabled container using temporary memory-backed storage.
- **Reason:** The initial restore exceeded the 512 MiB test filesystem once MongoDB reserved its minimum index-build free space. A 1 GiB allocation allowed the restore to complete without changing MongoDB limits.
- **Impact:** The successful run took 1.85 seconds including transfer. It had 14 collections, 126 indexes, 15 applied migrations, one TARGET_ACTIVE record and one saved Survive world. The restore container was removed. This evidence covers MongoDB and a boot guard fixture. The production app writer fence, full feature matrix and Windows startup before sign-in still need proof.

### 2026-12-02 - Record Linux application and admin smoke checks

- **Change:** Ran the committed website artifact at 8c810a8384c405d6caf70afcea55a31b66c51ca4 on Linux with Java 25, as a non-root read-only container. A dedicated internal Docker network and shared namespace exposed only the test database on 127.0.0.1:27029. Public routes were checked through a temporary loopback relay and SSH tunnel.
- **Reason:** Actuator reported the expected build SHA and readiness UP. A fixture administrator signed in on desktop and saw Reports, Users and Operations. At 390 pixels the legacy Command Center link reached the combined page without horizontal overflow. Shared Folder was disabled in this run.
- **Impact:** Linux JVM startup, disposable test migrations and the basic signed-in admin journey passed. Both containers, their private network, the relay and fixture credentials were removed. A reproducible Linux-built image, full feature parity and production writer admission are pending.

### 2026-12-02 - Record managed Linux image candidate

- **Change:** Added the managed Linux image and Git-backed build command in application commit 6127aa870726b6e27bb845f8c0a7c8db663ccaa6. The independent reviewer returned ready with zero blockers on the staged files that entered that commit.
- **Reason:** The build must exclude workstation data, derive source and revision from one Git object, and supply the existing managed release metadata at startup.
- **Impact:** The exact committed image passed Linux build, runtime and negative metadata tests. See the [candidate report](../test-reports/2026-12-02-09-05-christopherbell-dev-build-a-managed-linux-site-image-from-git.md). CI, merge and production deployment are pending.

### 2026-12-02 - Record production-profile rehearsal and image pull request

- **Change:** Started image commit 6127aa870726b6e27bb845f8c0a7c8db663ccaa6 with prod,deploy-smoke against a separate temporary database restored from the C: archive. Both containers shared an isolated network namespace with no external network. Scheduling, mail, federation, disk features and physical sensor/power actions were disabled.
- **Reason:** The exact candidate must also pass the recurring managed schema guard against a real restored ledger. Readiness returned UP and actuator identified the expected SHA.
- **Impact:** The app and memory-backed restore container were removed. PR #1645 is open with the published candidate report. Current Windows production still serves 8273c35 while origin/main is 8c810a8, so the supported deployment-aware merge queue cannot advance.

### 2026-12-02 - Record Windows deployer recovery and image merge

- **Change:** The first Windows path repair stopped at an existing backup directory. The retry preserved that directory and used a new protected native backup directory on C:. The Windows poller deployed 8c810a8, confirmed by the public actuator endpoint. The deployment-aware queue merged image PR #1645 as 6235c95411baeb5f7fc1eab7d9f49ea1ea3fbebd.
- **Reason:** The scheduled task was healthy but both configured deployment paths pointed to the retiring A: drive.
- **Impact:** The Windows delivery path can advance while Linux rehearsal continues. The image merge uses the existing Windows runtime and does not switch production traffic to Linux.

### 2026-12-02 - Record parallel Linux image CI proof

- **Change:** Added a parallel Linux image verification job to CI Build in application commit 338b07d0461511c2c1be57cbb65ff60c38095ac4. The existing Windows job remains in the workflow. Independent review returned ready with zero blockers.
- **Reason:** The Linux runner must exercise the supported Git-backed image build and check the image revision, managed release metadata and non-root UID.
- **Impact:** The committed workflow command and resulting application passed in the rehearsal VM. The [test report](../test-reports/2026-12-02-15-11-christopherbell-dev-check-the-linux-image-in-ci.md) is published. PR #1646 awaits hosted CI and deployment-aware merge. Public production was confirmed UP on the image recipe merge 6235c95 before queuing this PR.

### 2026-12-02 - Record Linux Java suite portability finding

- **Change:** GitHub passed the Linux image job on PR #1646. Ran the existing Java suites in a two-CPU Linux container. The library suite ran 126 tests with zero failures. The website suite ran 2,245 tests with 155 skips and one failure in SavedSurviveServiceTest.competingProcessesCannotOverwriteAnAcknowledgedMove.
- **Reason:** The failing assertion waited for both common-pool tasks to enter a latch. The same targeted test passed on the two-CPU guest with common-pool parallelism explicitly set to two.
- **Impact:** Keep the full Linux Java suite result open. Give the competing-moves fixture independent workers and verify the intended race on a constrained guest before adding the whole suite as a CI gate.

### 2026-12-02 - Record Linux Java and browser-side test results

- **Change:** PR #1646 passed the hosted Linux image job and merged as 146000a931560e480c47ca489fac7cd99671629f. The Survive race fixture now has a dedicated two-thread executor in local commit 71da6d78f724d79540a52beeb299e7352e3e8e21. Independent review returned ready with zero blockers on the fixture.
- **Reason:** The previous fixture could wait for two workers on a two-CPU guest with only one available common-pool worker. The fix keeps the original mutation and persistence assertions.
- **Impact:** The two-CPU Linux rerun had zero failures across 126 library tests and 2,245 website tests, with 155 website skips. Node 24.23.0 passed all 492 JS tests after the read-only harness provided writable temporary storage. The fixture fix remains a local commit. Main-branch CI for 146000a9 must pass before the existing Windows poller deploys that merge.

### 2026-12-02 - Record Shared Folder and Survive Linux proof

- **Change:** Rebased the Survive concurrency fixture fix to 693f243. Linux Java suites and image smoke passed on the exact candidate. Opened PR #1647 with the [published report](../test-reports/2026-12-02-15-27-christopherbell-dev-give-the-survive-race-test-two-dedicated-workers.md). In a separate candidate run, enabled Shared Folder and used a read-only app container with disposable writable storage.
- **Reason:** The portable private boundary rejects a direct mount point as its configured root. The initial fixture failed to start. Pre-created subdirectories beneath the mounted parent allowed readiness while retaining the boundary checks.
- **Impact:** A signed-in test administrator saw the Shared Folder audit and recycle panels and could list a seeded file. The mobile Command Center redirect also passed. Fixture credentials, temporary relay, containers and private network were removed. Preserve the parent-mount layout in production and test worker, upload and download flows separately.

### 2026-12-02 - Record Linux upload finalization blocker

- **Change:** The signed-in Linux rehearsal downloaded a seeded file and matched its bytes. Upload session creation returned 201 and the chunk write returned 200. Completion returned 503. A repeat with both directories beneath one mount and executable temporary storage still failed to publish the upload.
- **Reason:** PortableSharedFolderPrivateBoundary.moveOut rejects production path-based moves unless a retained provider mutation capability is available. The test-only path move is a fixture seam. A Linux production mutation boundary needs its own implementation and parity checks.
- **Impact:** Shared Folder upload finalization remains a cutover blocker. Keep the current failure behavior and do not use the test seam in production. Verify protected publication, conflict and retry handling, and the media worker before the timed handoff and rollback rehearsal. Removed the rehearsal containers, scratch database, relay and fixture credentials.

### 2026-12-03 - Record Linux upload and media delivery

- **Change:** PR #1649 merged as 2bd04719a2f588b897cb1d30ec5066da5483df29. Production readback confirmed that revision. PR #1648 merged as 493e4ad8e6675fb651ab21690829153c4b2d6d66 and is an ancestor of the live revision.
- **Reason:** Both Linux changes passed their committed candidate rehearsals and hosted checks. The media rehearsal exercised signed-in playback, progressive output, byte ranges, cache reuse, process isolation, and recovery.
- **Impact:** New-file upload finalization and the Linux playback worker are available for the migration rehearsal. Enabling the Linux worker, Music and Radio parity, full storage capacity and the timed authority handoff remain cutover work.

### 2026-12-03 - Record Linux Music and Radio delivery

- **Change:** PR #1650 merged as 2e0a0d1229b5be6d017ff79a39f073bce916ad60. Production readback confirmed the release. The optional Linux Music target was exercised on generated media.
- **Reason:** Both tool configurations, catalog, playback, Radio, metadata edit, scoped fixture restore and undo passed. The isolated Mongo contract suite and Windows checks passed.
- **Impact:** Keep production flags and traffic under the existing Windows deployment. The next slice preserves native Music revisions across filesystems. The parent rehearsal still needs an in-place production-profile restart and full transfer.

### 2026-12-03 - Record Music transfer delivery and Windows deployer recovery

- **Change:** Restored the guarded Windows deployment root ACL to SYSTEM and Administrators. The extra entry belonged to the operator account. Confirmed the website runs as SYSTEM and verified the configured root, lock directory and TARGET_ACTIVE schema marker.
- **Reason:** The exact ACL admission check blocked the automatic rollout before release validation.
- **Impact:** The automatic deployer recovered. Production readback confirmed b89095146f7a6e2c97243ae5e18a7d9a06bff0dd. The Music transfer operations remain scoped to disposable fixture rehearsal.

## References

- User request in this Builder chat, 2026-11-30. Plan a Linux production migration with all current functionality, better operations where justified, Windows boot recovery and automatic releases.
- [Site revision and feature inventory](https://github.com/azurras/christopherbell.dev/tree/8c810a8384c405d6caf70afcea55a31b66c51ca4), [production configuration](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/website/src/main/resources/application-prod.yml), [unified administration change](https://github.com/azurras/christopherbell.dev/pull/1643).
- [Windows operations and release contract](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/docs/operations/windows-production.md), [database and writer runbooks](https://github.com/azurras/christopherbell.dev/tree/8c810a8384c405d6caf70afcea55a31b66c51ca4/docs/operations), [delegated requests](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/ops/requests/README.md).
- [Startup migration lease](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/website/src/main/java/dev/christopherbell/configuration/mongo/migration/MongoMigrationRunner.java#L45-L60), [music file revision](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/website/src/main/java/dev/christopherbell/music/catalog/MusicFileRevision.java#L27-L35), [queued radio playback](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/website/src/main/java/dev/christopherbell/music/radio/MusicRadioService.java#L159-L171) and [metadata undo](https://github.com/azurras/christopherbell.dev/blob/8c810a8384c405d6caf70afcea55a31b66c51ca4/website/src/main/java/dev/christopherbell/music/metadata/MusicMetadataService.java#L140-L150).
- [Hyper-V automatic start and stop](https://learn.microsoft.com/en-us/powershell/module/hyper-v/set-vm), [Docker restart policy behavior](https://docs.docker.com/engine/containers/start-containers-automatically/), [GitHub image publication](https://docs.github.com/en/actions/tutorials/publish-packages/publish-docker-images), [MongoDB restore compatibility](https://www.mongodb.com/docs/database-tools/mongodump/mongodump-behavior/), [Cloudflare tunnel replica routing](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-availability/). Consulted 2026-11-30.

## Tasks Instructions

Before Task 1, obtain explicit human approval to implement the independently reviewed, published plan revision. Record the approver, date, approved revision and approval reference in Implementation Notes. A material revision requires another independent review, publication and human approval before the affected work begins. Use the inspected base below for all Inspection fields. Refresh the base before each slice. If the feature contract changed, update its inventory and tests before editing. Record the result of each exit check in the living plan. Give independently shippable changes their own linked plan, implementation review and test report.

### Task 1 - Baseline the running service and agree on acceptance limits

| Field | Contract |
|---|---|
| Dependencies | None. Start with read-only source and supported diagnostics. |
| Files | README.md, website/src/main/resources/application*.yml, docs/operations/, ops/production/windows/prod.ps1, ops/requests/README.md, .github/workflows/production-watch.yml. Add a portability inventory beside docs/operations/windows-production.md. |
| Symbols | Request mappings, feature switches, @Scheduled, ops command dispatch, release.json, actuator info, diagnostics.json, protected config inventory. |
| Inspection | The Windows runbook documents three core services, an optional worker and a one-minute deployment task. Repo defaults alone cannot establish enabled production features. |
| Behavior | Read public identity and standard-user diagnostics. Enumerate endpoints, commands, tools, job owners, feature flags, secret names, actual mount sources, backup size and external clients. Mark enabled, disabled-supported or unavailable. Compare code with actual Windows behavior. Measure normal and peak load, disk growth and transfer rate. Assign an owner, test ID and threshold to each row. |
| Invariants | Keep protected values and user content out of the inventory. Record who can provide readback when an installed setting requires privileged inspection. |
| Boundary/API | Current operators and application users supply the compatibility contract. Preserve old URLs, operational semantics and optional modes. |
| Effects and failures | Read-only evidence collection. Record an inaccessible setting as unknown and block only its dependent decision. Resolve affected unknowns before host or storage changes. |
| Tests and evidence | Capture redacted baseline health, release SHA, host capacity, flag matrix, timed backup history, admin screenshots, and safe fixture results. Estimate required space for originals, private state, DB, staging restore, backups, images and growth on each physical disk. |
| Verification | Reconcile 100% of enumerated entries to owners/checks. Have the owner accept measurable gates and the writable-data authority map before the dependent rehearsal (AC-1, AC-3, AC-10). |

### Task 2 - Provision the rehearsal guest and boot path

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 host, capacity, network and ownership records. Use an isolated guest and distinct credentials. |
| Files | New ops/production/linux/ and docs/operations/linux-production.md alongside the Windows equivalents. Keep compose.yaml as the development entry point. |
| Symbols | Hyper-V AutomaticStartAction, guest mount units, docker.service, Compose networks, restart policy, durable maintenance hold. |
| Inspection | The installed Windows path depends on service startup order and performs an external smoke check. The development Compose service is only MongoDB. |
| Behavior | Provision a supported guest OS. Pin supported OS/engine/Compose, mount data volumes by stable identity, define private service and connector networks, configure time synchronization, log rotation, engine boot and resource limits. Implement the shared start fence. Use a disposable HTTP responder, stateful test writer and delayed test dependency on the private guest network to prove it before installing the site. Test guest boot without a desktop session. |
| Invariants | An absent data disk, stale fence or missing identity prevents writes. Image recreation preserves durable state. No public app, management or DB port is required. |
| Boundary/API | Windows owns VM lifecycle. Guest systemd owns engine, prerequisites, timer and diagnostics. The container runtime owns individual process restart. |
| Effects and failures | Provision only the designated rehearsal target. Reapply installation idempotently. Keep cached active artifacts and emit an alert for recurrent failures. |
| Tests and evidence | Demonstrate signed-out boot on a designated host, delayed storage, an engine restart and a maintenance hold. Record fixture startup and a private HTTP probe. Task 7 supplies the production connector and Task 8 proves end-to-end startup with it. |
| Verification | On two boots inspect fixture volume IDs, responder readiness and the test writer count. Missing mount yields explicit unhealthy state. Repeated exit/health failures stay bounded (AC-2, AC-9). |

### Task 3 - Build the Linux application and prove ordinary site behavior

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 inventory and Task 2 test guest and networks. |
| Files | New production Dockerfile beside build.gradle.kts, .dockerignore, .github/workflows/ci.yml, website/src/main/resources/application-prod.yml, ops/local/ beside Start-Candidate.ps1. |
| Symbols | Java 25 Gradle bootJar, :website:jsTest, IsolatedTestDatabase, profile-specific file paths, GIT_COMMIT and actuator info. |
| Inspection | The project serves Thymeleaf and static modules directly. The production profile contains Windows-only paths and the test bootstrap requires loopback MongoDB. |
| Behavior | Build one immutable image per commit with the wrapper and a compatible non-root Java runtime. Externalize OS-specific paths without changing the Windows profile behavior. Keep Windows CI active, add Linux build and test checks, include static assets, timezone and required native runtime libraries. Compare ordinary application journeys on both platforms using local ingress and test dependencies. Enable the Linux deployment target only in rehearsal until Task 9. Merges during the transition must keep the existing Windows deployment healthy. |
| Invariants | Keep APIs, URLs, roles, migration guards, cookies, CSS and flag defaults. Source SHA, artifact and runtime must agree. |
| Boundary/API | Browser clients, workers and cloudflared use existing interfaces. The test candidate gets disposable loopback Mongo and scratch volumes. |
| Effects and failures | Stop candidate on wrong SHA or DB target. Clean up only its identified processes, containers and volumes. Save logs before cleanup. |
| Tests and evidence | Run Gradle build and :website:jsTest plus the Windows wrapper checks. Start the committed image, prove SHA, exercise public navigation, account and social flows, public tools and saved Survive state on desktop and mobile, and publish a redacted report before the PR. Task 4 proves disk/media, Task 5 proves host/admin operations, Task 6 proves restore, Task 7 proves public connector/deployment and external integrations, and Task 8 combines all rows. |
| Verification | Compare the ordinary site routes, roles and persisted fixtures from this task with Task 1. Use test mail/peer endpoints and hold live scheduled integrations. Fail on a missing asset, incorrect status, styling regression, duplicate job or mismatched revision (AC-3, AC-7, AC-12). |

### Task 4 - Port disk-backed features and the media worker

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Task 1 effective roots and Task 3 working image. Use real Linux filesystem semantics. |
| Files | website/src/main/java/dev/christopherbell/sharedfolder/fs/, sharedfolder/media/ and music/ under the same Java package, ops/production/windows/modules/Production.SharedFolderWorker.psm1, ops/production/windows/config/media-tools-manifest.json. Place the Linux worker beside the Linux Compose definition. |
| Symbols | NioSharedFolderFileSystemBoundary, MusicExecutableResolver, MediaWorkerJobDescriptor, APP_DISK_FEATURES_BACKEND_ENABLED and APP_DISK_FEATURES_FRONTEND_ENABLED. |
| Inspection | Windows uses handle-based file operations, pinned executable hashes and a separate low-privilege worker. Music verifies executable identity at startup. |
| Behavior | Qualify portable file operations on the chosen filesystem. Implement missing containment/atomicity guarantees, permissions and case handling. Inventory every persisted caller of MusicFileRevision. Implement verified, retry-safe remapping for unchanged files and their references using the fenced manifest. Preserve stale-revision protection when content differs. Port worker claim, cancel, staging and publication. Pin Linux ffmpeg/ffprobe builds, codecs and digests. Start worker only under the existing flag rules. |
| Invariants | Originals remain writable by authorized web mutations and read-only to the worker. Keep roots disjoint. Reject symlink/hardlink boundary violations and unresolved filename conflicts. Partial outputs never appear as completed media. |
| Boundary/API | Existing browser/API contracts and worker job schema cover uploads, ranges, private queue files, output status and media delivery. |
| Effects and failures | Handle full disk, stale claims, cancellation and restart. Copy interrupted durable jobs according to validated protocol or drain them before migration. Audit reconciliation. |
| Tests and evidence | Use filesystem fixtures and actual encoded media on Linux. Test concurrent edits, permission denial, interrupted upload and transcode, hashes, MIME/range semantics, low-space refusal and enabled/disabled combinations. |
| Verification | Run sharedfolder/music native tests and full fixture journeys through the candidate. Compare expected byte hashes, permission failures, outputs and restart state (AC-3, AC-4, AC-6). |

### Task 5 - Restore Command Center operations and physical host telemetry

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Tasks 1–3 supply action/telemetry baseline, private guest link and admin entry points. |
| Files | website/src/main/java/dev/christopherbell/admin/commandcenter/, website/src/main/resources/application-prod.yml, ops/production/windows/modules/Production.Sensors.psm1. Add guest operations adapter and narrow Windows service beside the existing operations modules. |
| Symbols | CommandExecutor, CommandCenterActionService, HostMetricsProvider, CommandCenterLogService, MongoPendingActionStore and WindowsCommandExecutor. |
| Inspection | Windows actions distinguish RESTART_SITE, RESTART_COMPUTER, SHUTDOWN_COMPUTER and cancellation. The profile sets a 60-second power delay and has independent log and telemetry paths. |
| Behavior | Route site restart to guest supervisor. Route the two machine actions and cancellation to the Windows adapter. Persist action IDs and deadlines across retries. Expose source-labelled guest and physical telemetry, release identity and bounded plain-text and ECS logs. Supply a standard-user diagnostic command with protected diagnostic detail sanitized at source. |
| Invariants | Keep fresh authentication, exact challenge phrase, role checks, cooldown, audit, delayed cancellation and feature-disable behavior. No shell arguments supplied by the web client. Report stale/unavailable sensor data truthfully. |
| Boundary/API | Use scoped authenticated local interfaces with timeouts and replay-resistant operation IDs. Keep admin UI, legacy links and operator log filters/pagination compatible. |
| Effects and failures | The adapter may be unavailable during a guest restart. Reconcile durable pending operations with their actual host result. Refuse duplicates and surface unavailable status; never translate host shutdown into guest shutdown. |
| Tests and evidence | Exercise simulated host actions plus a witnessed action on a disposable Windows host. Verify denied identities, cancel-before-deadline, admin controls, log redaction, metric trend and missing sensor states. |
| Verification | Run command center native tests and signed-in UI journeys. A standard operator can identify a deliberately failed release stage; unauthorized calls fail and a replay has no second effect (AC-5, AC-9). |

### Task 6 - Implement consistent backup, restore and writer fencing

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Tasks 1, 2 and 4 identify all data owners, compatible binaries and file roots. |
| Files | docs/operations/mongodb-backup-restore.md, mongodb-migrations.md, mongodb-collection-catalog.md and scheduled-writers.md in docs/operations/, ops/production/windows/modules/Production.DomainCollections.psm1, Production.WriterStart.psm1 and ops/production/windows/scripts/. Port orchestration under ops/production/linux/. |
| Symbols | Get-MongoInventory, DomainCollectionManifest.js, V015, TARGET_ACTIVE, domain schema direction, candidate clone allowlist, durable cutover owner and leases. |
| Inspection | Windows verifies archive SHA, dry run and actual restore to an exact generated clone. Schema-direction and writer-start guards control which binary may run. |
| Behavior | Port backup, inventory, verifiable restore and cleanup, guarded schema publication and restart recovery. Map every protected ledger, manifest, role, service account, credential and volume. Test durable ownership after guest crash. Configure encrypted backups in protected storage on C: outside the VM with retention, expiry alerts, separate key recovery and restore drills. |
| Invariants | Keep one authoritative writer set. Preserve migration history and catalog/index definitions, rollback eligibility and exact database scope. A failed check retains the prior verified backup. Production data restoration needs separate approval. |
| Boundary/API | DB, filesystem and key manifests share a recorded freeze point. Keep test-profile bootstrap separate from guarded release-candidate clones. |
| Effects and failures | Use minimum-privilege credentials per role, with maintenance identity for migration. On mismatch stop unready, retain evidence and verify the exact cleanup target. Prevent TTL/background expiry from invalidating comparisons by measuring/controlling it within the consistency boundary. |
| Tests and evidence | Use representative disposable fixtures for normal tests. Rehearse a separately authorized restricted backup restore in an empty guest with no external delivery. Compare metadata, seeded identities, hashes, keys and file access. Reconcile and exercise pre-copy music queue and undo fixtures on a fresh filesystem. Verify a second run leaves the same mapping and any unexplained conflict blocks admission. |
| Verification | Intentionally omit a fixture index and file, corrupt a backup, interrupt each schema transition and restart. Each failure blocks admission or resumes from recorded safe state. Verify compatible and incompatible recovery (AC-6, AC-9, AC-10, AC-11). |

### Task 7 - Automate verified deployment, delegated requests and ingress

Required skill: write-chris-street-style-code

| Field | Contract |
|---|---|
| Dependencies | Tasks 2–6 provide the runnable image, actions, restore guard and release-state persistence. |
| Files | .github/workflows/ci.yml, .github/workflows/production-watch.yml, ops/requests/README.md, ops/production/windows/modules/Production.AutoDeploy.psm1 and Production.Deploy.psm1. Add the image publish workflow, guest timer and status reader under the corresponding workflow and Linux operations paths. |
| Symbols | CI Build on main, desired SHA, image digest/provenance, release.json, current/previous, AWAITING_CI, CI_FAILED, CHECK_FAILED, diagnostics.json, GitHub deployment records. |
| Inspection | Current poller checks once per minute, uses CI for the main SHA and processes allowlisted merged requests once. The external watch reports a stale release after 45 minutes. |
| Behavior | Publish a digest and provenance bound to trusted repository, workflow and main commit. Poll outbound for CI-green main and verify producer identity and digest before pulling. Enforce one deployment lock, unchanged no-op, failure backoff and active recovery. Save rollback hold and request ledger across reboot. Bootstrap, verify and roll back deployer updates separately. Configure connector and restricted staging route. |
| Invariants | Requests-only commits run validated operations without a release. Keep request schema, 24-hour freshness, idempotency, expectedActiveSha rollback guard, audit and controlled break-glass procedure. Preserve the external watch and GitHub deployment lifecycle. |
| Boundary/API | Given an eligible release, back up, verify SHA, dry-run, restore to the exact bounded clone, isolate all candidate writers/files, start candidate, run health/home/known-login/discovery checks, verify cleanup, then promote under the live migration guard. Mark success only after public SHA and readiness agree. |
| Effects and failures | If startup, restore, cleanup, registry verification or token checks fail, retain current or stop under the incompatible-migration hold. Bound retries, log stage/error/remedy, and keep previous digest locally. Verify reconnect, token rotation and secret redaction. |
| Tests and evidence | Use synthetic release and request histories plus a real rehearsal registry image. Prove no-op, duplicate request, registry outage, failing CI, exact-SHA mismatch, service recovery and a passing controlled promotion. Test actual proxy source and a direct untrusted request. |
| Verification | Run operations contract tests and observe the public rehearsal endpoint, release SHA, status record, redacted reason and watch alert/recovery across success and injected failures (AC-5, AC-7, AC-8, AC-9). |

### Task 8 - Rehearse the complete move and both fallback paths

| Field | Contract |
|---|---|
| Dependencies | Tasks 1–7 passed. Owner has set downtime, recovery, load limits and observation period. |
| Files | docs/operations/linux-production.md, docs/operations/windows-production.md, docs/operations/scheduled-writers.md and this Builder plan's verification matrix. |
| Symbols | Maintenance checklist, write authority, routing owner, recovery manifest, independent key custody, RPO and RTO. |
| Inspection | The native runbook requires explicit production restore and blocks rollback to an incompatible binary. The Windows and Linux hosts must agree on who owns each writer. |
| Behavior | Build staging from a blank guest. Restore representative state, run the complete parity matrix, load and disk-pressure tests, cold boot, release/revert, outage and data recovery drills. Time pre-copy, freeze, final sync, restore, ingress change and abort. Interrupt immediately before the durable ownership handoff, immediately after it and during application startup before the first HTTP response. Confirm only the pre-handoff case with proof of a continuous fence can return to Windows directly. Complete a reverse restore after unique Linux DB and file writes and verify both on the recovered authority. |
| Invariants | Hold production side effects, callbacks, tunnel credentials and external file writers outside staging. Protect any authorized real data and expire rehearsal copies under the approved retention rule. |
| Boundary/API | Operator follows the draft runbook using standard diagnostics and allowlisted operations. The routing owner measures continuity via the restricted staging name. At this point repeat the boot and browser matrix with the actual app, worker, database, connector, release agent and Windows adapter. |
| Effects and failures | Abort on unknown owner, failed comparator or missed outage/recovery limit. Rehearse returning authority only after state and binary compatibility checks pass. |
| Tests and evidence | Produce timings, old/new manifests and digests, role-based browser results, least-privilege checks, logs, reboot timeline, full restore and fallback with retained marker writes. |
| Verification | Approve rehearsal only when every matrix row passes, every discrepancy is resolved, and measured outage, RPO, RTO and load meet the recorded gates (AC-1 through AC-11). |

### Task 9 - Cut over, observe and retire the Windows runtime

| Field | Contract |
|---|---|
| Dependencies | Task 8 passing report, owner-approved production window, named duty operator, access to the protected C: backup and explicit go/no-go. |
| Files | docs/operations/linux-production.md, docs/operations/windows-production.md, .github/workflows/production-watch.yml and Builder plan/report records. |
| Symbols | Write freeze, final archive/checksum manifest, first Linux write, connector route, active writer count, release identity, observation window. |
| Inspection | Current Windows services and deployment poller start unattended. They need a persistent inhibit during the rollback window to prevent split writes after reboot. |
| Behavior | Pre-copy, announce maintenance, fence traffic and writers on Windows, disable automatic reactivation and attest zero writers. Take final consistent archive and delta. Restore and compare. Switch ingress to the isolated maintenance responder. Verify routing there and prove the candidate SHA against the clone. Persist Linux ownership before releasing the live target fence for any app, migration process or worker. Start the live app behind maintenance with external actions held. Verify live readiness and SHA, admit user traffic, then enable the baseline job owners, delivery and deployment. Validate from outside and via authenticated journeys. |
| Invariants | Every acknowledged write has one authoritative home. Preserve rollback artifacts, secret custody and a single connector destination. Keep external health and operator diagnostics during transition. |
| Boundary/API | Operators and users keep the existing domain and normal entry points. Production closure requires public actuator identity, ready state, scoped login/admin smoke and intact operations. |
| Effects and failures | If an exit criterion fails, invoke the stage-specific recovery below. Make the retirement decision only after soak, job cycles, a subsequent successful automatic deployment and empty-guest restore evidence. |
| Tests and evidence | Monitor request errors, job lag/duplicates, media queue, disk growth, backup age, release alerts, email/federation and physical metrics against baseline. Record any corrective action and its retest. |
| Verification | Record each AC result and evidence, including signed-out startup on the actual host in an authorized window. Archive fallback configurations, remove old services/credentials only with owner authorization and verify final traffic/backup/alerts (AC-2, AC-7 through AC-12). |

## Branch

Builder owns this planning record on `main`, inspected at `d255f4f8f998a0175fe783a366ef86e4e2223d25`. Application and deployment code belong to `azurras/christopherbell.dev`. The inspected `origin/main` is `8c810a8384c405d6caf70afcea55a31b66c51ca4`. Future implementation uses an isolated branch per deliverable under `codex/linux-production-*`, cut from freshly inspected main. This plan does not establish the currently deployed application SHA.

## Assumptions

- The intended production host can dedicate a guest and a protected backup directory on C: outside the guest. The inspected computer reports about 32 GiB installed RAM, a present hypervisor and a running Hyper-V VM management service. Verify host identity, peak free resources and actual storage throughput in Task 1.
- Existing URLs, credentials, enabled flags and externally used file access are compatibility requirements. Confirm effective settings, external shares/mounts, client apps and backup retention with their owners. Repository defaults describe supported behavior only.
- Existing application tests are useful behavioral fixtures. Windows-only tests can remain for their platform, but a skipped test cannot establish Linux parity. Replace each platform-only proof with a comparable Linux check or an observed host-adapter result.

## Expected Changes

| Area | Expected deliverable |
|---|---|
| Builder | This plan and index now. Subsequent authorized delivery adds slice-specific plans and test reports, decisions, measured timings and closure readback. |
| Site build and operations | Linux app and worker images, production Compose and boot configuration, CI publication and attestation, deployment and backup tools, inventory and Linux runbook. Keep the Windows path operational throughout rehearsal. |
| Application and protected host interface | Portable configuration, guarded filesystem and media boundaries, physical-host telemetry and actions, storage permissions, readable diagnostics and parity tests. Limit product changes to platform adapters and verified compatibility fixes. |
| Operations documentation | Installation, identity and key recovery, restart, patch/upgrade, backup/restore, diagnostics, deploy, credential rotation, safe rollback and retirement procedures. Map every former operation to its tested successor. |

## Rollback or Recovery

1. **Before routing changes, with confirmed Windows ownership and no live Linux writer start.** Keep Windows authoritative. Stop and fence Linux candidates. Verify Windows SHA, readiness, job ownership and public health. Retain rehearsal evidence.
2. **While maintenance serves traffic and before the ownership handoff.** Hold both origins and all external jobs. Require positive evidence that the Windows fence held since the final copy, the handoff never committed and no live Linux app, migration or worker was admitted. If any evidence is missing, use step 3. Restore the old route, remove only the Windows hold, verify identity and resume its writers.
3. **Once Linux ownership is recorded, a live writer start is attempted, or the boundary is uncertain.** Stop admission and drain/fence all writers. Preserve a verified backup of Linux DB, files, private jobs, keys and release state. Reconcile outbound delivery cursors and pending host actions. Recompute destination revision mappings from verified content and test pre-transfer media references on the recovery target before resuming service. Prefer forward repair. If Windows must resume, rehearse reverse restore to a clean compatible target, verify new DB and file writes and identities, then transfer routing and writer ownership. An earlier Windows copy alone cannot recover those writes. Production data replacement requires explicit authorization.
4. **After an incompatible schema migration.** Keep the service unready and retain backup, ledger, locks and prior release metadata. Use the guarded forward-recovery procedure. An older binary may resume only after a verified compatible data restore and an authorized decision on the resulting recovery point.
5. **After guest loss with C: intact.** Provision a replacement from the recorded configuration, retrieve secrets from protected storage outside the guest, restore the last consistent backup from C:, verify manifests and reconcile disk-bound revision references, run guarded startup and attach the tunnel. Measure restored write timestamp and elapsed recovery time. Close recovery only after external health, SHA, authenticated smoke and unique writer ownership pass.

## Risks

| Failure and user impact | Detection and response |
|---|---|
| The VM and source consume the same physical disk or RAM during copy. Production stalls or the restore fills the volume. | Measure simultaneous source, destination, transient restore and reserve needs. Throttle rehearsal. Add capacity or stop before the freeze if the measured margin is inadequate. |
| Linux filename, timestamp, ownership or file-handle rules change data visible to users. | Dry-run collision/ownership inventory and compare hashes after final copy. Resolve mappings with the storage owner before promotion. |
| A service starts against an empty mount, incompatible schema or stale writer lease. | Verify volume identity, direction marker, restore manifest and durable fence in every startup path. Fail closed and surface the blocked check. |
| Proxy topology changes client identity or session/federation continuity. | Check direct and connector paths, forwarded headers, cookie and actor key continuity, rate limits and mail delivery. Gate routing on the result. |
| A timer, worker or connector reactivates on the old host. | Use a persistent hold, disable its startup path, monitor owner identities and rehearse a reboot with both systems present. |
| Root cause is hidden in privileged logs, or diagnostics leak private data. | Use an operator account to inspect an injected failure and scan exported evidence for fixture secrets and personal data. Maintain protected raw logs with explicit access and retention. |
| C: fails or the selected restore exceeds the outage allowance. | Keep encrypted backups and recovery keys outside the guest. Demonstrate recovery on an empty guest while C: is available. Loss of C: can destroy both copies. |

## Outcome

Pending.

## Project

christopherbell-dev

## Plan Format

task-contract-v3
