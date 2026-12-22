# Disk-backed website feature switches: Test Report

## Story/Issue
Disable Music, Radio and Shared Folder with independent configuration switches and configurable roots.

## Branch
`codex/disk-backed-features-20261129` at candidate `7152cc7`

## Pass / Fail

> [!TIP]
> 1 of 1 cases passed on candidate `7152cc7`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Signed-in browser and disk-backed API behavior in all switch states | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Signed-in browser and disk-backed API behavior in all switch states**: command `pwsh -NoProfile -File C:\Users\CHRIST~1\AppData\Local\Temp\cbell-disk-runtime-proof.ps1`

## App / Environment

| Setting | Value |
|---|---|
| Browser | Desktop Chrome headless on Windows |
| Database | Disposable loopback MongoDB database test, separately started for each switch mode |
| Configuration | Switches off, backend only, and both enabled with individual features enabled in all three cases |

## Local Run Details
- **Local command:** `pwsh -NoProfile -File C:\Users\CHRIST~1\AppData\Local\Temp\cbell-disk-runtime-proof.ps1` in `A:\Projects\christopherbell.dev.worktrees\disk-backed-features`
- **Candidate identity:** `7152cc7`
- **Cleanup:** The candidate, MongoDB and Chrome processes stopped. The application and MongoDB listener checks returned zero in each mode. The disposable databases, browser profiles and JDK socket directories were removed.

## Data Sent

### 1. Signed-in browser and disk-backed API behavior in all switch states

```text
pwsh -NoProfile -File C:\Users\CHRIST~1\AppData\Local\Temp\cbell-disk-runtime-proof.ps1
```

## Response Received

### 1. Signed-in browser and disk-backed API behavior in all switch states

```text
exit code: 0
--- stdout ---
{"mode":"off","baseUrl":"http://127.0.0.1:53604","version":"0.0.0-dev.7152cc7374474b70c9bac82adaefb27a6ae8edd6","database":"test","mongoPort":53603,"readiness":"UP","storageRootsCreated":false,"adminNavigation":{"music":false,"sharedFolder":false,"mediaTab":false,"player":false},"response":{"/api/disk-features":[200,{"music":false,"sharedFolder":false}],"/music":[404,null],"/shared":[404,null],"/api/music/2026-07-28/access":[404,null],"/api/shared-folder/2026-07-17/entries":[404,null],"/api/music/2026-07-28/radio":[404,null],"/api/shared-folder/2026-07-17/content?path=disk-root-proof.txt":[404,null]}}
port 53604 listeners: 0
port 53603 listeners: 0
removed C:\Users\Christopher\AppData\Local\Temp\christopherbell-test-mongo-c2725c2385834ed781219b558b618973
removed C:\Temp\cbell-jdk-d21bdf71a5484e9ab7fe40379682e1c8
{"mode":"backend","baseUrl":"http://127.0.0.1:53111","version":"0.0.0-dev.7152cc7374474b70c9bac82adaefb27a6ae8edd6","database":"test","mongoPort":53110,"readiness":"UP","storageRootsCreated":true,"adminNavigation":{"music":false,"sharedFolder":false,"mediaTab":false,"player":false},"response":{"/api/disk-features":[200,{"music":false,"sharedFolder":false}],"/music":[404,null],"/shared":[404,null],"/api/music/2026-07-28/access":[200,null],"/api/shared-folder/2026-07-17/entries":[200,null],"/api/music/2026-07-28/radio":[200,null],"/api/shared-folder/2026-07-17/content?path=disk-root-proof.txt":[200,"configured root fixture"]}}
port 53111 listeners: 0
port 53110 listeners: 0
removed C:\Users\Christopher\AppData\Local\Temp\christopherbell-test-mongo-91804517e5ac41b0916c83d0b6cb188b
removed C:\Temp\cbell-jdk-118a728b8c7046be9a900660f8df1c3d
{"mode":"on","baseUrl":"http://127.0.0.1:55027","version":"0.0.0-dev.7152cc7374474b70c9bac82adaefb27a6ae8edd6","database":"test","mongoPort":55026,"readiness":"UP","storageRootsCreated":true,"adminNavigation":{"music":true,"sharedFolder":true,"mediaTab":true,"player":false},"response":{"/api/disk-features":[200,{"music":true,"sharedFolder":true}],"/music":[200,null],"/shared":[200,null],"/api/music/2026-07-28/access":[200,null],"/api/shared-folder/2026-07-17/entries":[200,null],"/api/music/2026-07-28/radio":[200,null],"/api/shared-folder/2026-07-17/content?path=disk-root-proof.txt":[200,"configured root fixture"]}}
port 55027 listeners: 0
port 55026 listeners: 0
removed C:\Users\Christopher\AppData\Local\Temp\christopherbell-test-mongo-f5bc0a88ce884bd8898fa2dd901cece8
removed C:\Temp\cbell-jdk-0fecd168bc6e49a9a5e2a0312c2c40ad
```

## Evidence
- Case 1 started 2026-11-29T13:10:16-06:00, took 35391 ms, candidate `7152cc7`

The full website build on 195b43b5 passed 2,119 Java tests, with 126 skipped, and 492 JavaScript tests. The final commit 7152cc73 changed only the operations scripts, manifest and README. Its JAR build and four targeted Windows Pester suites passed with 312 tests and one skip. The pinned tools installer verified the replacement release asset with the unchanged package SHA-256.

## Bugs / Follow-ups
None

The earlier enabled startup on 195b43b5 exposed a missing pinned tool set and the old package URL returned 404. The final runtime proof uses the verified vendor package at an isolated configured tool root.

## Document Status
complete

## Project
christopherbell-dev
