# Recover the Linux origin after Hyper-V address changes

## Status of Change
complete

## Overview
Keep christopherbell.dev reachable after host restart or resume without requiring manual IP edits.

## Problem
Windows retained an obsolete guest address for ports 8080 and 18086. The Linux relay could no longer bind and its gateway restriction was stale. The site returned 502 while Linux readiness was UP. A pinned SSH check and manual repair restored access.

## Goals
Refresh both relay addresses (AC-1), correct Windows forwarding (AC-2) and verify recovery safely (AC-3).

## Non Goals
No changes to the app, database, Cloudflare configuration, Windows writer services or deployment automation. No forced reboot of the user's computer.

## Requirements
- AC-1. A Linux boot and periodic check derives the guest and gateway from the private interface. Keep port 18087 restricted to the gateway and forward only to loopback 18085.
- AC-2. An administrator-protected Windows task runs at startup and periodically without login. Check the exact Hyper-V VM and NIC, trusted SSH host key and direct readiness before updating only the two loopback routes. Leave healthy routes unchanged.
- AC-3. Verify stale, missing, invalid and healthy inputs. Exercise installed recovery on the private test forward, check both public hostnames and publish results.

## Design
Install machine-local operational files outside both repositories. A Linux systemd timer refreshes a volatile relay configuration and restarts the relay only when needed. Windows Task Scheduler queries Hyper-V and verifies the existing pinned public host key for that single guest before routing. It needs no private credentials. Retry boot races on the next interval. Record task results.

## Decisions
The requester classified automatic restart recovery as P0. Retain the existing Hyper-V Default Switch and host-only access. Keep machine identifiers and files out of Git.

## Open Questions
None.

## Verification
- AC-1. Check Linux syntax, simulate address changes, validate systemd units and confirm the live listener and gateway restriction.
- AC-2. Parse PowerShell, exercise decision cases and verify protected task settings. Repair a deliberately stale private test route. Check the next run makes no changes.
- AC-3. Verify public health and matching build before and after. Record actual inputs and results in a test report. A physical reboot is outside scope.

## Implementation Notes
### 2026-12-13 - Independent plan review

- **Change:** Reviewer review cleared 3291eb6a against ffd1393 with zero blockers.
- **Reason:** The host and guest must agree after restart.
- **Impact:** Confirm direct readiness and the single gateway restriction after repair.

## References
The 2026-12-13 P0 request and Linux release authorization in this conversation. See [Linux operations](https://github.com/azurras/christopherbell.dev/blob/acbeaa0ed8d5708638adcd387bd9204573dc99c2/docs/operations/linux-production.md).

## Tasks Instructions
### Task 1 - Install bounded recovery on both hosts
Required skill: write-chris-street-style-code

| Contract | Detail |
|---|---|
| Dependencies | Existing relay, IP Helper, OpenSSH, Hyper-V, systemd and Task Scheduler |
| Files | Local relay helper, systemd override and timer, Windows recovery script, task and protected host pin |
| Symbols | christopherbell-relay, guest IPv4 and gateway, two portproxy rules |
| Inspection | Inspected running unit, Default Switch, VM identity, SSH pin and netsh output |
| Behavior | Recover address changes in sequence on each host and retry unavailable dependencies |
| Invariants | Host-only ingress, strict identity, no database or application edits, no unrelated forwarding |
| Boundary/API | Linux routes and Windows Hyper-V provide the addresses. Only the existing relay and loopback routes can change |
| Effects and failures | Reject ambiguous or invalid addresses and mismatched keys. Avoid overlapping jobs. Back up working configuration before installation |
| Tests and evidence | Parser checks, synthetic inputs, actual scheduled runs and HTTP checks |
| Verification | Independent inspection of exact local scripts and results, then live checks |

## Branch
Builder main at ffd1393 for evidence. Machine-only deployment against the current Linux installation.

## Assumptions
The guest boots and obtains a private DHCP address. Verify VM startup settings and relay state before claiming recovery.

## Expected Changes
Local system services, scheduled task and protected scripts plus Builder records only.

## Rollback or Recovery
Disable and unregister the new Windows task and remove the timer and override. Restore the saved relay settings and previous forwards if still valid. Verify readiness on the current addresses. Never reactivate the Windows writer.

## Risks
A wrong route can misdirect traffic. Check VM identity and host pin before changes. Missing DHCP or a stopped guest can delay recovery. Bound execution and retry without altering unrelated resources.

### 2026-12-13 - Installed recovery

- **Change:** Reviewer review found the simulated network checks needed real guest data. The IPv4-only query missed the MAC. The full adapter query now selects global IPv4 addresses. On Windows the VM reported no IP addresses. The fallback selects the exact adapter on the Default Switch.
- **Reason:** Both host and guest addresses changed after restart. The guest remained healthy while its relay could not bind.
- **Impact:** Reviewer review returned ready with zero blockers for relay.py 0ab33f7c, Recover.ps1 1b783a1a and Install.ps1 cd387808. The VM start action is Start. The protected ChristopherBellOriginRecovery task uses the installed script under Program Files. The guest runs christopherbell-origin.timer with a drop-in for christopherbell-relay.service. No private key was copied.

## Outcome
- AC-1 passed. The live listener restricts access to the current gateway. Repeated checks kept the same relay process.
- AC-2 passed. The SYSTEM task corrected a stale private test destination in under a minute without changing the public route.
- AC-3 passed. [Runtime evidence](../test-reports/2026-12-13-19-23-christopherbell-dev-recover-hyper-v-origin.md) includes both public readiness checks and the unchanged live build. No physical reboot was performed.

## Project
christopherbell-dev

## Plan Format
task-contract-v3
