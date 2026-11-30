# Combined Back Office and Command Center: Test Report

## Story/Issue
Combine the Back Office and Command Center into one interface with the current site CSS.

## Branch
`codex/unified-admin-workspace-20261129` at candidate `f8efec5`

## Pass / Fail

> [!TIP]
> 5 of 5 cases passed on candidate `f8efec5`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Build the committed candidate and rerun frontend and view checks | ✅ PASS | Expected exit code 0 |
| 2 | Start isolated candidate with Shared Folder and Music enabled | ✅ PASS | Expected exit code 0 |
| 3 | Actuator serves the committed artifact | ✅ PASS | Expected status below 400 and body containing 'f8efec59fd6394759a4016f1e16be4603e525dc9' |
| 4 | Signed-in desktop and phone flows and access-denial handling | ✅ PASS | Expected exit code 0 |
| 5 | Stop isolated candidate and verify cleanup | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Build the committed candidate and rerun frontend and view checks**: command `pwsh -NoProfile -File ./ops/local/Invoke-Gradle.ps1 :website:jsTest :website:test --tests dev.christopherbell.view.ViewControllerTest :website:bootJar`
2. **Start isolated candidate with Shared Folder and Music enabled**: command `pwsh -NoProfile -File ./ops/local/Start-Candidate.ps1 -StateFile <scratch>\state.json -WithTestAdministrator -EnableSharedFolder -EnableMusic -MusicMediaToolsRoot <scratch>\media-tools`
3. **Actuator serves the committed artifact**: http `GET http://127.0.0.1:55140/actuator/info`
4. **Signed-in desktop and phone flows and access-denial handling**: command `python <scratch>\browser.py <scratch>`
5. **Stop isolated candidate and verify cleanup**: command `pwsh -NoProfile -File ./ops/local/Stop-Candidate.ps1 -StateFile <scratch>\state.json -LogDestination <scratch>\final-candidate-logs`

## App / Environment

| Setting | Value |
|---|---|
| Database | test on a disposable loopback MongoDB |
| Browser | Headless Edge at 1440x900 and 390x844 |
| Profile | test with Shared Folder and Music enabled |

## Local Run Details
- **Local command:** `pwsh -NoProfile -File ./ops/local/Invoke-Gradle.ps1 :website:jsTest :website:test --tests dev.christopherbell.view.ViewControllerTest :website:bootJar` in `<scratch>\spoke`
- **Local command:** `pwsh -NoProfile -File ./ops/local/Start-Candidate.ps1 -StateFile <scratch>\state.json -WithTestAdministrator -EnableSharedFolder -EnableMusic -MusicMediaToolsRoot <scratch>\media-tools` in `<scratch>\spoke`
- **Local command:** `GET http://127.0.0.1:55140/actuator/info` in `<scratch>\spoke`
- **Local command:** `python <scratch>\browser.py <scratch>` in `<scratch>\spoke`
- **Local command:** `pwsh -NoProfile -File ./ops/local/Stop-Candidate.ps1 -StateFile <scratch>\state.json -LogDestination <scratch>\final-candidate-logs` in `<scratch>\spoke`
- **Candidate identity:** `f8efec5`
- **Cleanup:** Stopped the candidate and MongoDB. Both ports had zero listeners. The disposable database and JDK socket directories were removed.

## Data Sent

### 1. Build the committed candidate and rerun frontend and view checks

```text
pwsh -NoProfile -File ./ops/local/Invoke-Gradle.ps1 :website:jsTest :website:test --tests dev.christopherbell.view.ViewControllerTest :website:bootJar
```

### 2. Start isolated candidate with Shared Folder and Music enabled

```text
pwsh -NoProfile -File ./ops/local/Start-Candidate.ps1 -StateFile <scratch>\state.json -WithTestAdministrator -EnableSharedFolder -EnableMusic -MusicMediaToolsRoot <scratch>\media-tools
```

### 3. Actuator serves the committed artifact

```http
GET http://127.0.0.1:55140/actuator/info
```

### 4. Signed-in desktop and phone flows and access-denial handling

```text
python <scratch>\browser.py <scratch>
```

### 5. Stop isolated candidate and verify cleanup

```text
pwsh -NoProfile -File ./ops/local/Stop-Candidate.ps1 -StateFile <scratch>\state.json -LogDestination <scratch>\final-candidate-logs
```

## Response Received

### 1. Build the committed candidate and rerun frontend and view checks

```text
exit code: 0
JavaScript: 492 passed, 0 failed
ViewControllerTest: 51 passed, 0 failed
Gradle: BUILD SUCCESSFUL
```

### 2. Start isolated candidate with Shared Folder and Music enabled

```text
exit code: 0
--- stdout ---
{
  "baseUrl": "http://127.0.0.1:55140",
  "candidatePid": 35284,
  "candidatePort": 55140,
  "mongoPid": 36600,
  "mongoPort": 55139,
  "testMongoRoot": "<disposable-mongo-root>",
  "javaSocketRoot": "<candidate-socket-directory>",
  "candidateLog": "<disposable-mongo-root>\candidate.out.log",
  "candidateErrorLog": "<disposable-mongo-root>\candidate.err.log",
  "testAdministratorFile": "<disposable-mongo-root>\test-administrator.json",
  "databaseName": "test",
  "ready": true
}
```

### 3. Actuator serves the committed artifact

```text
HTTP 200 
X-Request-Id: d53ca330-da46-4cb5-920d-7ec869be94d6
Set-Cookie: [REDACTED]
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 9999
X-RateLimit-Reset: 1796050902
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
Content-Length: 176
Date: Mon, 30 Nov 2026 15:00:42 GMT
Connection: close

{"build":{"artifact":"website","name":"website","time":"2026-11-30T15:00:18.113Z","version":"0.0.0-dev.f8efec59fd6394759a4016f1e16be4603e525dc9","group":"christopherbell.dev"}}
```

### 4. Signed-in desktop and phone flows and access-denial handling

```text
exit code: 0
--- stdout ---
Desktop 1440x900: single Back Office menu entry, reports, user queue, recent activity, five operations panels, and Shared Folder audit and recycle controls, and Music access audit.
Command Center: rendered telemetry, applied WARN and literal log filters, paused/resumed, cleared, and toggled auto-scroll. Protected recovery challenge opened and canceled. No action was submitted.
Phone 390x844: legacy URL reached #command-center with delayed dashboard disk features. All four Back Office tabs and Command Center fit the viewport.
Phone: bookmark also reached Command Center after the dashboard finished before its role check.
Console-only HTTP 403 hid Command Center and left the Back Office user queue usable.
Signed-out browser and USER-role UI fixture reached /404. Signed-out snapshot returned HTTP 403.
```

### 5. Stop isolated candidate and verify cleanup

```text
exit code: 0
--- stdout ---
port 55140 listeners: 0
port 55139 listeners: 0
removed <disposable-mongo-root>
removed <candidate-socket-directory>
```

## Evidence
- Case 1 started 2026-11-30T09:00:13-06:00, took 16906 ms, candidate `f8efec5`
- Case 2 started 2026-11-30T09:00:30-06:00, took 11468 ms, candidate `f8efec5`
- Case 3 started 2026-11-30T09:00:42-06:00, took 61 ms, candidate `f8efec5`
- Case 4 started 2026-11-30T09:00:42-06:00, took 8750 ms, candidate `f8efec5`
- Case 5 started 2026-11-30T09:00:59-06:00, took 3203 ms, candidate `f8efec5`

## Bugs / Follow-ups

- Initial candidate aefb816 passed the full website check. It reported 2,245 Java tests with 126 skipped and zero failures. The browser measured 498px of content at 390px.
- Candidate f8efec5 corrected the filter grid and build identifier width. It passed the affected checks above and the browser rerun.
- Recovery was checked through challenge creation and cancellation. No host action was submitted. The USER role response and console-only 403 were browser fixtures.

## Document Status
complete

## Project
christopherbell-dev
