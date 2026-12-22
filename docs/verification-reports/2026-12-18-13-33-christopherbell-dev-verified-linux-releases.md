# Verified Linux releases: Test Report

## Story/Issue
Verify [one-click Linux deployment](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-18-13-20-christopherbell-dev-deploy-the-linux-website-from-a-verified-image.md).

## Branch
`codex/linux-release-20261218` at candidate `b484407`

## Pass / Fail

> [!TIP]
> 4 of 4 cases passed on candidate `b484407`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Windows recovery checks | ✅ PASS | Expected exit code 0 |
| 2 | Start the isolated website | ✅ PASS | Expected exit code 0 |
| 3 | Readiness | ✅ PASS | Expected status 200 and body containing 'UP' |
| 4 | Homepage HTTP status | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Windows recovery checks**: command `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1`
2. **Start the isolated website**: command `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-b484407.json`
3. **Readiness**: http `GET http://127.0.0.1:58512/actuator/health/readiness`
4. **Homepage HTTP status**: command `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:58512/`

## App / Environment

| Setting | Value |
|---|---|
| App | christopherbell.dev |
| Runtime | Java 25 and Spring test profile. Isolated loopback MongoDB database test. Linux Docker Compose on the local Hyper-V guest. |

## Local Run Details
- **Local command:** `pwsh -NoProfile -File ops/production/linux/Test-Release.ps1` in `<spoke>`
- **Local command:** `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-b484407.json` in `<spoke>`
- **Local command:** `GET http://127.0.0.1:58512/actuator/health/readiness` in `<spoke>`
- **Local command:** `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:58512/` in `<spoke>`
- **Candidate identity:** `b484407`
- **Cleanup:** Stop-Candidate confirmed zero listeners on both ports. Removed temporary database and sockets. Compose removed the disposable project and its volumes.

## Data Sent

### 1. Windows recovery checks

```text
pwsh -NoProfile -File ops/production/linux/Test-Release.ps1
```

### 2. Start the isolated website

```text
pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-release-b484407.json
```

### 3. Readiness

```http
GET http://127.0.0.1:58512/actuator/health/readiness
```

### 4. Homepage HTTP status

```text
curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:58512/
```

## Response Received

### 1. Windows recovery checks

```text
exit code: 0
--- stdout ---
Verified encrypted checkpoint $env:TEMP\cbell-proof-gko5ltfz.aft\20261218-133827-d94f152912894b080bd7a377d2c1c1cc535bd5d1931b0082f3b668ab608a8a2e.tgz.dpapi
DPAPI round trip passed. Corruption refused.
```

### 2. Start the isolated website

```text
exit code: 0
--- stdout ---
{
  "baseUrl": "http://127.0.0.1:58512",
  "candidatePid": 7732,
  "candidatePort": 58512,
  "mongoPid": 33208,
  "mongoPort": 58511,
  "testMongoRoot": "<temp>\\christopherbell-test-mongo-7ef3367c22ac48b799b44c40d7193dc1",
  "javaSocketRoot": "<socket-parent>\\cbell-jdk-e9f9466481244d958fbbf8af99d2963f",
  "candidateLog": "<temp>\\christopherbell-test-mongo-7ef3367c22ac48b799b44c40d7193dc1\\candidate.out.log",
  "candidateErrorLog": "<temp>\\christopherbell-test-mongo-7ef3367c22ac48b799b44c40d7193dc1\\candidate.err.log",
  "testAdministratorFile": null,
  "databaseName": "test",
  "ready": true
}
```

### 3. Readiness

```text
HTTP 200 
X-Request-Id: a32f02bf-5c27-4339-b92c-b0428e558514
Set-Cookie: [REDACTED]
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 9999
X-RateLimit-Reset: 1797622777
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
Date: Fri, 18 Dec 2026 19:38:37 GMT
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

- Production deployment on December 18 used the installed PowerShell launcher and the verified main CI digest. It staged the image, stopped the writer, restored a logical dump into an isolated MongoDB container and verified a Windows DPAPI checkpoint. Both public names reported readiness UP and revision e9e303303d6ee2b20cb35829406b33149e802729. A repeat invocation returned the same result. The Windows task returned 0. After the connector restart, four tunnel connections registered. With Windows Cloudflared stopped, the homepage, blog and readiness endpoints returned 200 on both names.

- The website and Dockerfile did not change from e1576ed. Built that Git archive with Docker and SOURCE_REVISION=e1576eddfaa50f13c7d7f6d8c244de897619bdd4 on the local Linux guest. Ran bash ops/production/linux/test-release.sh e1576eddfaa50f13c7d7f6d8c244de897619bdd4. The process exited 0. The revised test also passed on the local guest with the 8.3.18 branch explicitly selected in a temporary copy. The website refused admission with exit 78. It became healthy with the correct owner. The isolated test profile used MongoDB on port 37171. The shell confirmed database test. The archive restored into a network-disabled container. Documents and indexes matched. The release guards passed.
- The GitHubAutomationConfigurationTest Gradle suite and 25 ProductionSite Pester tests passed. The Windows launcher refused rollback without compatibility confirmation. Paths below use local placeholders. Candidate logs were copied to the temporary cbell-release-logs-b484407 directory.
- Case 1 started 2026-12-18T13:38:27-06:00, took 281 ms, candidate `b484407`
- Case 2 started 2026-12-18T13:38:28-06:00, took 9312 ms, candidate `b484407`
- Case 3 started 2026-12-18T13:38:37-06:00, took 31 ms, candidate `b484407`
- Case 4 started 2026-12-18T13:38:37-06:00, took 234 ms, candidate `b484407`

## Bugs / Follow-ups
The first registry push failed during publication. The publisher retry succeeded. The live deployment did not need a rollback. A physical reboot and production rollback remain untested.

## Document Status
complete

## Project
christopherbell-dev
