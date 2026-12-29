# Spec: Prune old Docker images and build cache after release

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `independent-reviewer` (`fb1886fe007633bf3dae385187e776202261eb676c6630c345b6642771b9f15e`)
- **Revision:** `ca400ada0423a2d0198358c981cd33fda3a7f4c8`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\release-disk-hygiene\plan.md`)
- **Proof Mode:** `native` — Shell release script change with no Java or web app runtime change; verified via syntax checks and stubbed bash tests in ops/production/linux/test-release.sh

## Problem / Motivation
Old Docker release images and stale build cache accumulate on the Linux production guest because `release.sh` never reclaims them.

- On 2026-12-29, 84 old images and 26.95 GB of build cache filled `/dev/sda2` to 98% with 1.8 GB free.
- The 2.06 GB free-space guard in `ops/production/linux/release.sh` then refused to deploy revision `684ba5f1`.
- Manual host cleanup unblocked deployment, but future releases will repeat this failure without safe automatic hygiene.

## Goals
- Run safe post-release Docker image and build cache cleanup after each verified release swap (`R-1`).
- Protect the deployed image, the previous rollback image, and every image used by any existing container (`R-2`).
- Reclaim stale build cache without touching Docker volumes, site data, or restic backups (`R-3`).
- Keep cleanup non-fatal so a verified live release never fails due to prune errors (`R-4`).
- Prove all cleanup invariants with stubbed tests in `ops/production/linux/test-release.sh` (`R-5`).

## Non-Goals
- Do not run `docker volume prune`, `docker system prune`, or `docker image prune -af`.
- Do not delete files under `/srv/christopherbell/data` or `/var/backups/cbell`.
- Do not modify `backup` mode or no-op `release` mode (when `$old == "$revision"`).
- Do not add Java, frontend, migration, or workflow changes.
- Do not deploy `/opt/cbell/release.sh` to the production guest or merge the PR in this task.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Call `prune_old_releases "$registry" "$image" "$prior"` in `ops/production/linux/release.sh` strictly after `check_public "$revision"`, `mv control/pending control/current`, and `sync` succeed. Both `release` and `rollback-compatible` modes run cleanup; `backup` and no-op `release` early exits stay unchanged. |
| R-2 | In `prune_old_releases`, remove unused `ghcr.io/azurras/christopherbell.dev` image IDs one at a time without `--force` or `-f`. Protect `$image`, `$prior`, and every image ID returned for `docker ps -aq` containers. Skip all image removal if `$image` or `$prior` is empty or starts with `-`. Also skip if any inspect or list command fails or any ID fails `^sha256:[a-f0-9]{64}$`. |
| R-3 | Prune stale unused Docker build cache via `docker builder prune -af --filter "until=24h"` regardless of image-prune outcome. Never invoke `docker volume prune`, `docker system prune`, or `docker image prune`, and never touch `/srv/christopherbell/data` or `/var/backups/cbell`. |
| R-4 | Execute `prune_old_releases` non-fatally so cleanup errors write warnings to stderr, preserve `control/current`, leave `control/pending` absent, and let `release.sh` exit `0`. One failed `docker image rm` must not stop remaining removals or build cache pruning. |
| R-5 | Add isolated subshell `run_prune_tests` in `ops/production/linux/test-release.sh` covering ordering, protection, deduplication, fail-closed inspection, stale cache pruning, forbidden commands, production paths, and non-fatal errors. Dispatch `--prune-tests` before `GITHUB_SHA` parsing so hosts without Docker run it cleanly; keep default CI execution using real `jq` and Compose intact. Preserve LF line endings on both scripts. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | End-to-end stubbed `release.sh` run verifies `check_public "$revision"` ran for both hosts and `control/current` equals `"$revision $image"` with `control/pending` absent before cleanup starts. `rollback-compatible` runs cleanup after `touch control/paused`. `backup` and no-op `release` paths leave cleanup log empty. |
| AC-2 | R-2 | Stubbed test removes unused `ghcr.io/azurras/christopherbell.dev` image IDs one at a time, once each, without `--force` or `-f`. It preserves `$image`, `$prior`, and every image ID from running or stopped `docker ps -aq` containers. |
| AC-3 | R-2 | Stubbed negative tests skip all `docker image rm` calls when `$image` or `$prior` fails validation or inspect, `docker ps -aq` fails, container inspect fails, `docker image ls` fails, or any returned ID fails `^sha256:[a-f0-9]{64}$`. Empty container or image lists succeed cleanly. |
| AC-4 | R-3 | Stubbed test verifies `docker builder prune -af --filter "until=24h"` runs after image pruning, including on fail-closed runs. No logged call contains `volume prune`, `system prune`, `image prune`, `/srv/christopherbell/data`, or `/var/backups/cbell`. |
| AC-5 | R-4 | Stubbed failure test returns non-zero from one `docker image rm` and from `docker builder prune`. `release.sh` prints stderr warnings, removes remaining unused IDs, keeps `control/current` equal to `"$revision $image"`, leaves `control/pending` absent, and exits `0`. |
| AC-6 | R-5 | `bash -n` passes on both scripts with zero CRLF bytes. `test-release.sh --prune-tests` passes all cases before `GITHUB_SHA` parsing. Default CI invocation keeps real `jq`, Compose, guard, and isolated prune suites intact. |

## Verification
Run syntax checks, line-ending checks, and the real `ops/production/linux/test-release.sh --prune-tests` harness on the committed candidate SHA. Full Docker Compose and real `jq` guard sections run in GitHub Actions CI.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `bash ops/production/linux/test-release.sh --prune-tests` against a copied `release.sh` with event logging. Verify both public hosts checked, `control/current` matches `"$revision $image"`, and `control/pending` is absent before cleanup runs. Verify `rollback-compatible` runs cleanup after `control/paused`, and `backup` and no-op `release` skip cleanup. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: `test-release.sh --prune-tests` passed `happy-release`, `rollback-prune`, `backup-skips-cleanup`, and `noop-release` in WSL Debian (exit 0). |
| AC-2 | In `--prune-tests`, supply duplicate old repo image IDs plus `$image`, `$prior`, running container ID, and stopped container ID. Verify only unused old repo IDs pass one at a time to `docker image rm` without `--force` or `-f`. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: `happy-release` and `rollback-prune` matched exact `rm.log` with deduplicated unused IDs only and no `--force` or `-f` flags (exit 0). |
| AC-3 | In `--prune-tests`, test empty container/image lists and fail each inspection boundary (`$image`, `$prior`, leading-`-` `$prior`, `docker ps -aq`, container inspect, `docker image ls`, malformed candidate ID). Assert zero `docker image rm` calls on each failure. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: `empty-lists` and all 9 fail-closed scenarios exited 0 with empty `rm.log` and stderr warnings on failure cases. |
| AC-4 | In `--prune-tests`, verify `builder prune -af --filter until=24h` runs on normal and fail-closed runs. Assert zero calls contain `volume prune`, `system prune`, `image prune`, `/srv/christopherbell/data`, or `/var/backups/cbell`. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: all active scenarios ran `docker builder prune -af --filter until=24h` and passed forbidden-command and production-path checks (exit 0). |
| AC-5 | In `--prune-tests`, fail the first `docker image rm` and `docker builder prune`. Verify exit code `0`, stderr warnings, second unused ID still removed, `control/current` equals `"$revision $image"`, and `control/pending` is absent. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: `fail-prune-commands` exited 0, logged all 3 warnings, removed `unused_two`, kept `control/current`, and left `control/pending` absent. |
| AC-6 | Run `bash -n` on both scripts, verify zero CRLF bytes with Python, run `bash ops/production/linux/test-release.sh --prune-tests`, and confirm default invocation keeps Compose, real `jq` guards, and subshell-isolated prune tests intact. | PASS | Candidate `ca400ada0423a2d0198358c981cd33fda3a7f4c8`: both `bash -n` checks exited 0 with zero CRLF bytes. Default run required `GITHUB_SHA` (exit 1). All 15 prune scenarios exited 0 (`jq` stubbed locally; CI uses real `jq`). |

## Architecture

### Current Architecture
- `ops/production/linux/release.sh` runs under `set -euo pipefail` with `flock` locking. It pulls and validates the new image, creates a restic backup, switches the Compose stack, verifies health, and moves `control/pending` to `control/current`.
- No Docker cleanup runs after release promotion, so old image digests and build cache grow until the disk guard blocks deploys.
- `ops/production/linux/test-release.sh` runs Compose backup/restore proofs followed by stubbed guard tests using `docker`, `curl`, and `jq`.

```mermaid
flowchart TD
    Swap["docker compose up & check_public"] --> Commit["mv control/pending control/current; sync"]
    Commit --> Done["Exit 0 (old images and cache stay)"]
```

### New Architecture
- `ops/production/linux/release.sh` defines `prune_old_releases(repository, current_image, previous_image)`.
- After `mv control/pending control/current` and `sync` (for both `release` and `rollback-compatible`), `release.sh` invokes `prune_old_releases "$registry" "$image" "$prior" || echo "Warning: post-release Docker cleanup completed with warnings" >&2`.
- `prune_old_releases` validates `current_image` and `previous_image` are non-empty and do not start with `-`. It resolves `current_image`, `previous_image`, and every `docker ps -aq` container image ID via `^sha256:[a-f0-9]{64}$` validation before listing `docker image ls --no-trunc --quiet "$repository"`.
- If any lookup fails or any candidate ID fails `^sha256:[a-f0-9]{64}$`, it logs a warning and skips all image removal. Empty output lines are skipped cleanly.
- Deduplicated unprotected image IDs are removed one at a time with `docker image rm` (never `--force` or `-f`).
- `docker builder prune -af --filter "until=24h"` runs independently so cache cleanup still runs when image pruning skips or hits errors.
- `ops/production/linux/test-release.sh` dispatches `--prune-tests` before `GITHUB_SHA` handling with its own temp dir and trap. Default runs execute Compose, guard tests with real `jq`, and `run_prune_tests` inside a subshell `( ... )` with scoped stubs so nothing leaks into CI teardown.

```mermaid
flowchart TD
    Swap["docker compose up & check_public"] --> Commit["mv control/pending control/current; sync"]
    Commit --> Protect["Resolve $image, $prior, docker ps -aq image IDs"]
    Protect -->|valid| RmOld["docker image rm unused repo IDs (no --force)"]
    Protect -->|invalid| SkipRm["Log warning; skip image removal"]
    RmOld --> Cache["docker builder prune -af --filter until=24h"]
    SkipRm --> Cache
    Cache --> Done["Non-fatal warning if status != 0; exit 0"]
```

#### Impact
- Prevents `/dev/sda2` exhaustion from accumulated `ghcr.io/azurras/christopherbell.dev` digests and stale build cache.
- Preserves instant rollback to `$prior` and protects every running or stopped container image.
- Leaves volumes, `/srv/christopherbell/data`, `/var/backups/cbell`, `backup` mode, and release failure semantics unchanged.

## Assumptions
- The Linux production guest runs Bash 5+ with Docker Engine supporting `docker image inspect`, `docker image ls --no-trunc --quiet`, `docker image rm`, `docker ps -aq`, `docker inspect`, and `docker builder prune -af --filter "until=24h"`.
- Local Windows/WSL verification runs stubbed `--prune-tests` in WSL Debian Bash (no local Docker Engine or `jq`); GitHub Actions CI runs the full `test-release.sh` with real Docker Compose and `jq`.
- `ops/production/linux/release.sh` is synced to `/opt/cbell/release.sh` separately after merge.

## Risks
- Deleting `$image`, `$prior`, or a container-referenced image would break rollback or recreate; mitigated by fail-closed `sha256` ID resolution and an associative-array protection set.
- `docker image rm` removes shared images if forced. Mitigation: omit `--force` and scope candidates to `ghcr.io/azurras/christopherbell.dev`.
- Cleanup failure under `set -e` aborts `release.sh` after deployment. Mitigation: run `prune_old_releases` on the left side of `||`. Because `||` disables `set -e` inside the function, check every fail-closed command status explicitly and use `${arr[$key]+x}` under `set -u`.
- Malformed image IDs starting with `-` act as flags. Mitigation: enforce `^sha256:[a-f0-9]{64}$`.
- CRLF line endings break Bash on Linux; mitigated by checking zero `\r\n` bytes before commit.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] PR is opened against `main` after `preflight_spoke_pr.py --fetch` passes (do not merge in this assignment).

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-29` for project `christopherbell-dev` (incident: 84 images and 26.95 GB build cache blocked deploy of `684ba5f1`).
- Prior reviewed fingerprint: `cbccdad3d68972d371ce2f7942c86d18ec5a41490c268a984ec139c04e304b43` (`independent-reviewer` `16df7805-7894-4637-9e44-2093f804059c`, `verdict: ready`, 6 warnings + 3 optionals incorporated below).
- Owned files: `ops/production/linux/release.sh` and `ops/production/linux/test-release.sh` only.
- In `run_prune_tests`, a test-only `jq` stub runs only when `jq` is absent locally (e.g., WSL Debian without `jq`). Default CI on `ubuntu-latest` always uses real `jq` for guard tests and prune tests.
- Step 5 combined review (`independent-reviewer` `2d474635-ef4c-43d1-b872-0c78efa9216f`) returned `verdict: ready` with 0 blockers on candidate `a0ee0a66f2abc57685988e96905bbfba75597a8e`. Non-blocking warning noted: add `-z $repository || $repository == -*` before reusing `prune_old_releases` with dynamic repository callers.
- PR opened: `https://github.com/azurras/christopherbell.dev/pull/1714` (head `a0ee0a66f2abc57685988e96905bbfba75597a8e`). Do not merge or remove worktree here; Chief of Staff owns CI queue, merge, and guest sync.
- Merged `origin/main` (`776ca737c620e00bc561880302787400259c3391`) cleanly into `work/release-disk-hygiene` as `ca400ada0423a2d0198358c981cd33fda3a7f4c8` (zero conflicts; diff vs `origin/main` is byte-identical to `a0ee0a66f2abc57685988e96905bbfba75597a8e`). Re-ran `bash -n` (WSL + Git Bash), LF check (0 CRLF), and `test-release.sh --prune-tests` (15/15 PASS).
- Outcome: PR #1714 (`https://github.com/azurras/christopherbell.dev/pull/1714`) passed CI and merged verified head `ca400ada0423a2d0198358c981cd33fda3a7f4c8` as `fc9bc4c900a6f855eebc9899433ef3ecfefe393a`. Production readback confirmed revision `fc9bc4c` on `www.christopherbell.dev/actuator/info`.
