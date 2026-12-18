# Verified Linux releases: Test Report

## Story/Issue
Verify [one-click Linux deployment](../implementation-plans/2026-12-18-13-20-christopherbell-dev-deploy-the-linux-website-from-a-verified-image.md).

## Branch
`codex/linux-release-20261218` at candidate `e1576ed`

## Pass / Fail

> [!TIP]
> 4 of 4 cases passed on candidate `e1576ed`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Windows recovery checks | ✅ PASS | Expected exit code 0 |
| 2 | Start the isolated website | ✅ PASS | Expected exit code 0 |
| 3 | Readiness | ✅ PASS | Expected status 200 and body containing 'UP' |
| 4 | Homepage HTTP status | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Windows recovery checks**: command `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1`
2. **Start the isolated website**: command `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-e1576ed.json`
3. **Readiness**: http `GET http://127.0.0.1:51715/actuator/health/readiness`
4. **Homepage HTTP status**: command `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:51715/`

## App / Environment

| Setting | Value |
|---|---|
| App | christopherbell.dev |
| Runtime | Java 25 and Spring test profile. Isolated loopback MongoDB database test. Linux Docker Compose on the local Hyper-V guest. |

## Local Run Details
- **Local command:** `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1` in `<spoke>`
- **Local command:** `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-e1576ed.json` in `<spoke>`
- **Local command:** `GET http://127.0.0.1:51715/actuator/health/readiness` in `<spoke>`
- **Local command:** `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:51715/` in `<spoke>`
- **Candidate identity:** `e1576ed`
- **Cleanup:** Stop-Candidate confirmed zero listeners on both ports. Removed temporary database and sockets. Compose removed the disposable project and its volumes.

## Data Sent

### 1. Windows recovery checks

```text
pwsh -NoProfile -File ops/production/linux/Test-Release.ps1
```

### 2. Start the isolated website

```text
pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-e1576ed.json
```

### 3. Readiness

```http
GET http://127.0.0.1:51715/actuator/health/readiness
```

### 4. Homepage HTTP status

```text
curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:51715/
```

## Response Received

### 1. Windows recovery checks

```text
exit code: 0
--- stdout ---
Verified encrypted checkpoint $env:TEMP\cbell-proof-mjkgzujn.mus\20261218-133208-d94f152912894b080bd7a377d2c1c1cc535bd5d1931b0082f3b668ab608a8a2e.tgz.dpapi
DPAPI round trip passed. Corruption refused.
```

### 2. Start the isolated website

```text
exit code: 0
--- stdout ---
{
  "baseUrl": "http://127.0.0.1:51715",
  "candidatePid": 19124,
  "candidatePort": 51715,
  "mongoPid": 11472,
  "mongoPort": 51714,
  "testMongoRoot": "<temp>\\christopherbell-test-mongo-7d881614a1574218b5906b10ef4175b0",
  "javaSocketRoot": "<socket-parent>\\cbell-jdk-f2506f49ff334a319d5fab6b75f7e027",
  "candidateLog": "<temp>\\christopherbell-test-mongo-7d881614a1574218b5906b10ef4175b0\\candidate.out.log",
  "candidateErrorLog": "<temp>\\christopherbell-test-mongo-7d881614a1574218b5906b10ef4175b0\\candidate.err.log",
  "testAdministratorFile": null,
  "databaseName": "test",
  "ready": true
}
```

### 3. Readiness

```text
HTTP 200 
X-Request-Id: fc6a85dd-7f11-4657-aa85-d4c9dc504b44
Set-Cookie: [REDACTED]
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 9999
X-RateLimit-Reset: 1797622400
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
Date: Fri, 18 Dec 2026 19:32:20 GMT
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

- Built the exact Git archive with Docker and SOURCE_REVISION=e1576eddfaa50f13c7d7f6d8c244de897619bdd4 on the local Linux guest. Ran bash ops/production/linux/test-release.sh e1576eddfaa50f13c7d7f6d8c244de897619bdd4. The process exited 0. The website refused admission with exit 78. It became healthy with the correct owner. The isolated test profile used MongoDB on port 37171. The shell confirmed database test. The archive restored into a network-disabled container. Documents and indexes matched. The release guards passed.
- The GitHubAutomationConfigurationTest Gradle suite and 25 ProductionSite Pester tests passed. The Windows launcher refused rollback without compatibility confirmation. Paths below use local placeholders. Candidate logs were copied to the temporary cbell-release-logs-e1576ed directory.
- Case 1 started 2026-12-18T13:32:08-06:00, took 296 ms, candidate `e1576ed`
- Case 2 started 2026-12-18T13:32:08-06:00, took 11812 ms, candidate `e1576ed`
- Case 3 started 2026-12-18T13:32:20-06:00, took 47 ms, candidate `e1576ed`
- Case 4 started 2026-12-18T13:32:20-06:00, took 233 ms, candidate `e1576ed`

## Bugs / Follow-ups
Registry publication, a live switch, ingress and automatic scheduling require post-merge checks.

## Document Status
complete

## Project
christopherbell-dev
