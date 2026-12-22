# Hyper-V origin recovery test report

## Story/Issue
The requester classified address changes after restart as P0. [Recovery plan](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-13-19-18-christopherbell-dev-recover-hyper-v-origin.md).

## Branch
Operational change on this machine. Builder plan c06ed5a7de6d667f8c6d8fdf5ec679c557b6ccea. The site served b89095146f7a6e2c97243ae5e18a7d9a06bff0dd during verification.

## Pass / Fail
| # | Test case | Result | Evidence |
|---|---|---|---|
| 1 | Linux relay | PASS | The timer preserved the healthy listener and single gateway restriction. |
| 2 | Windows decision logic | PASS | Missing and stale rules selected. Ambiguity and wrong keys rejected. |
| 3 | Installed scheduled recovery | PASS | The next periodic run repaired the private test route within 58 seconds. |

## Test Cases
1. Simulate both address pairs and invalid combinations. Verify the live relay process after periodic refresh.
2. Simulate an empty Hyper-V address list. Use only the named adapter and validate the guest key and direct readiness.

3. Change only test port 18086 to a stale loopback destination. Observe the next scheduled repair and recheck public readiness.

## App / Environment
Local probes used http://127.0.0.1:18086 and http://127.0.0.1:8080 on Windows and http://127.0.0.1:18085 on Linux. Windows Hyper-V Default Switch and Ubuntu systemd. The Windows VM start action is Start. The protected task runs as SYSTEM at boot and every minute. The Linux timer checks after boot and every 45 seconds.

## Local Run Details
The first guest query omitted the MAC. Reading the full adapter and filtering global IPv4 entries passed. The Windows adapter exposed no addresses, so the task uses an exact switch and MAC match when necessary. Native parser checks, Python tests and PowerShell checks passed. The real guest accepted the pinned public key comparison.

## Data Sent
~~~text
At 19:22:46 Central the test route pointed to loopback port 18087. Public port 8080 remained on the verified guest. Synthetic stale, unchanged, ambiguous and missing rules.
GET /actuator/health/readiness and GET /actuator/info
~~~

## Response Received
~~~text
At 19:23:44 both routes pointed to the verified guest. Test readiness returned UP.
Linux timer result=success, exit=0. Relay PID 27735 unchanged.
Both public readiness requests returned {"status":"UP"} after redirects.
~~~

## Evidence
SHA-256 for the reviewed machine files.

- Recover.ps1 1B783A1AF6A260272FF4447EF29D04BCDB33F742665432090BFA72A45508BBF9
- relay.py 0AB33F7CF052EA6E293F531FF394C65211A1E5ECFC897B8A1B18D56D612CBE28

## Bugs / Follow-ups
No physical reboot. DHCP and guest startup can delay recovery. Replacing the VM, adapter or host key requires revalidation. The saved interactive SSH address can become stale. The scheduled task does not need that file.

## Document Status
complete

## Project
christopherbell-dev
