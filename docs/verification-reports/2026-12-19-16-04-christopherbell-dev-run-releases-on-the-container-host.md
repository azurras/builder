# Run releases on the container host: Test Report

## Story/Issue
Verify [automatic host deployment](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-18-14-03-christopherbell-dev-run-deployments-and-backups-on-the-container-host.md).

## Branch
`codex/host-releases-20261218` at candidate `0841109`

## Pass / Fail

> [!TIP]
> 4 of 4 cases passed on candidate `0841109`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Optional shortcut safety | ✅ PASS | Expected exit code 0 |
| 2 | Start the isolated website | ✅ PASS | Expected exit code 0 |
| 3 | Readiness | ✅ PASS | Expected status 200 and body containing 'UP' |
| 4 | Homepage HTTP status | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Optional shortcut safety**: command `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1`
2. **Start the isolated website**: command `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-host-0841109.json`
3. **Readiness**: http `GET http://127.0.0.1:50508/actuator/health/readiness`
4. **Homepage HTTP status**: command `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:50508/`

## App / Environment

| Setting | Value |
|---|---|
| App | christopherbell.dev |
| Runtime | Java 25, Spring test profile, loopback MongoDB test database and isolated Docker Compose on the local guest. |

## Local Run Details
- **Local command:** `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1` in `<spoke>`
- **Local command:** `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-host-0841109.json` in `<spoke>`
- **Local command:** `GET http://127.0.0.1:50508/actuator/health/readiness` in `<spoke>`
- **Local command:** `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:50508/` in `<spoke>`
- **Candidate identity:** `0841109`
- **Cleanup:** Stop-Candidate confirmed zero listeners on both ports. Removed disposable MongoDB and sockets. Compose removed the temporary volumes. Removed the synthetic Restic repository.

## Data Sent

### 1. Optional shortcut safety

```text
pwsh -NoProfile -File ops/production/linux/Test-Release.ps1
```

### 2. Start the isolated website

```text
pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-host-0841109.json
```

### 3. Readiness

```http
GET http://127.0.0.1:50508/actuator/health/readiness
```

### 4. Homepage HTTP status

```text
curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:50508/
```

## Response Received

### 1. Optional shortcut safety

```text
exit code: 0
--- stdout ---
Shortcut invokes only the guest command and refuses unconfirmed rollback.
```

### 2. Start the isolated website

```text
exit code: 0
--- stdout ---
{
  "baseUrl": "http://127.0.0.1:50508",
  "candidatePid": 35020,
  "candidatePort": 50508,
  "mongoPid": 3748,
  "mongoPort": 50507,
  "testMongoRoot": "<temp>\\christopherbell-test-mongo-69cfd07c427341ac8377f18bb8225abf",
  "javaSocketRoot": "<socket-parent>\\cbell-jdk-2415e53eff124a36acb7ee4bcd0be2d4",
  "candidateLog": "<temp>\\christopherbell-test-mongo-69cfd07c427341ac8377f18bb8225abf\\candidate.out.log",
  "candidateErrorLog": "<temp>\\christopherbell-test-mongo-69cfd07c427341ac8377f18bb8225abf\\candidate.err.log",
  "testAdministratorFile": null,
  "databaseName": "test",
  "ready": true
}
```

### 3. Readiness

```text
HTTP 200 
X-Request-Id: eba44668-dee7-48f0-9247-1a1589af00b7
Set-Cookie: [REDACTED]
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 9999
X-RateLimit-Reset: 1797717876
X-Content-Type-Options: nosniff
X-XSS-Protection: 0
Cache-Control: no-cache, no-store, max-age=0, must-revalidate
Pragma: no-cache
Expires: 0
X-Frame-Options: SAMEORIGIN
Content-Security-Policy: default-src 'self'; base-uri 'self'; object-src 'none'; script-src 'self' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline' https://maxcdn.bootstrapcdn.com; font-src 'self' data: https://maxcdn.bootstrapcdn.com; img-src 'self' data: blob: https:; connect-src 'self' https://gateway.raisingcanes.com https://order.raisingcanes.com; frame-src 'self' https://www.youtube.com https://www.youtube-nocookie.com https://open.spotify.com https://w.soundcloud.com; frame-ancestors 'self'; media-src 'self' blob:; worker-src 'self' blob:; form-action 'self'
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), geolocation=(), microphone=(), payment=(), usb=()
Content-Type: application/vnd.spring-boot.actuator.v3+json
Transfer-Encoding: chunked
Date: Sat, 19 Dec 2026 22:03:36 GMT
Connection: close

{"status":"UP"}
```

### 4. Homepage HTTP status

```text
exit code: 0
--- stdout ---
200
```

## Evidence

- After merge, Linux restored and verified all 16 files from manual snapshot 4a29007c in a private directory. The timer blocked two releases while CI was pending. With the Windows task disabled, the next run took snapshot 54daf4aa and deployed 82d9f7f from 16:21:21 to 16:21:52 Central on December 19. Both public names served the merged revision, HTTP 200 and readiness UP. Restic verified both snapshots and all four packs.

- Built the candidate with ops/local/Invoke-Gradle.ps1 :website:bootJar :website:test --tests dev.christopherbell.configuration.GitHubAutomationConfigurationTest. The build passed. Logs are in the temporary cbell-host-logs-0841109 directory. The homepage returned HTTP 200.
- Used the LF archive of candidate 0841109 on the local Linux guest. A Windows archive with CRLF in the Compose image name failed parsing. Re-exported with core.autocrlf=false. The command bash test-release.sh e9e303303d6ee2b20cb35829406b33149e802729 used the unchanged application from the verified public image with the new candidate scripts. It refused a missing owner, reached healthy with the right owner, selected database test on isolated port 37171, restored the archive with identical inventory and passed the release guards. systemd-analyze verify passed for the timer and service.
- In a separate temporary directory ran restic init with a private random password, backed up 300 MiB from /dev/urandom and ran restic check --read-data. Snapshot 5730edc2 passed. Restored latest to an empty directory. cmp returned 0 for all 314572800 bytes. Overwrote bytes in one test data pack. The next check returned a nonzero status and reported a pack ID mismatch.
- Case 1 started 2026-12-19T16:03:26-06:00, took 296 ms, candidate `0841109`
- Case 2 started 2026-12-19T16:03:26-06:00, took 9406 ms, candidate `0841109`
- Case 3 started 2026-12-19T16:03:36-06:00, took 47 ms, candidate `0841109`
- Case 4 started 2026-12-19T16:03:36-06:00, took 218 ms, candidate `0841109`

## Bugs / Follow-ups
The timer reports an unsuccessful invocation if CI has not finished, then retries. Full repository verification can extend maintenance as snapshots accumulate.

## Document Status
complete

## Project
christopherbell-dev
