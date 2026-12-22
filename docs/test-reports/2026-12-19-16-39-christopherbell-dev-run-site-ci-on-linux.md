# Run site CI on Linux: Test Report

## Story/Issue
Verify the [Linux CI migration](https://github.com/azurras/builder/blob/d94c692ad8c68211b3045f41f588871dffb43620/docs/implementation-plans/2026-12-19-16-31-christopherbell-dev-run-site-ci-on-linux.md).

## Branch
`codex/linux-site-ci-20261219` at candidate `ac80dfd`

## Pass / Fail

> [!TIP]
> 6 of 6 cases passed on candidate `ac80dfd`.

| # | Test case | Result | Why |
|---|---|---|---|
| 1 | Workflow and release contracts [AC-1, AC-2, AC-3, AC-4] | ✅ PASS | Expected exit code 0 |
| 2 | CI script tests [AC-3] | ✅ PASS | Expected exit code 0 |
| 3 | Start the isolated website [AC-1] | ✅ PASS | Expected exit code 0 |
| 4 | Readiness [AC-4] | ✅ PASS | Expected status 200 and body containing 'UP' |
| 5 | Homepage HTTP status [AC-1] | ✅ PASS | Expected exit code 0 |
| 6 | Missing route [AC-1] | ✅ PASS | Expected exit code 0 |

## Test Cases
1. **Workflow and release contracts** [AC-1, AC-2, AC-3, AC-4]: command `pwsh -NoProfile -Command "$suites=Get-ChildItem website/build/test-results/test/TEST-*GitHubAutomationConfigurationTest.xml; if(!$suites){exit 1}; $suite=([xml](Get-Content $suites.FullName -Raw)).testsuite; $suite.testcase.name; if([int]$suite.failures -or [int]$suite.errors -or [int]$suite.skipped){exit 1}"`
2. **CI script tests** [AC-3]: command `pwsh -NoProfile -File $env:TEMP/cbell-ci-pester.ps1`
3. **Start the isolated website** [AC-1]: command `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-lci-ac80dfd.json`
4. **Readiness** [AC-4]: http `GET http://127.0.0.1:64189/actuator/health/readiness`
5. **Homepage HTTP status** [AC-1]: command `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:64189/`
6. **Missing route** [AC-1]: command `curl.exe -sS -H "Accept: application/json" -o NUL -w %{http_code} http://127.0.0.1:64189/missing-ci-route-20261219`

## App / Environment

| Setting | Value |
|---|---|
| App | christopherbell.dev |
| Runtime | Java 25, Spring test profile and isolated loopback MongoDB test database. Native checks on Debian and Windows with PowerShell 7 and Pester 5.9.0. |

## Local Run Details
- **Local command:** `pwsh -NoProfile -Command "$suites=Get-ChildItem website/build/test-results/test/TEST-*GitHubAutomationConfigurationTest.xml; if(!$suites){exit 1}; $suite=([xml](Get-Content $suites.FullName -Raw)).testsuite; $suite.testcase.name; if([int]$suite.failures -or [int]$suite.errors -or [int]$suite.skipped){exit 1}"` in `<spoke>`
- **Local command:** `pwsh -NoProfile -File $env:TEMP/cbell-ci-pester.ps1` in `<spoke>`
- **Local command:** `pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-lci-ac80dfd.json` in `<spoke>`
- **Local command:** `GET http://127.0.0.1:64189/actuator/health/readiness` in `<spoke>`
- **Local command:** `curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:64189/` in `<spoke>`
- **Local command:** `curl.exe -sS -H "Accept: application/json" -o NUL -w %{http_code} http://127.0.0.1:64189/missing-ci-route-20261219` in `<spoke>`
- **Candidate identity:** `ac80dfd`
- **Cleanup:** Stop-Candidate removed the temporary test database and sockets and verified both listeners stopped.

## Data Sent

### 1. Workflow and release contracts

```text
pwsh -NoProfile -Command "$suites=Get-ChildItem website/build/test-results/test/TEST-*GitHubAutomationConfigurationTest.xml; if(!$suites){exit 1}; $suite=([xml](Get-Content $suites.FullName -Raw)).testsuite; $suite.testcase.name; if([int]$suite.failures -or [int]$suite.errors -or [int]$suite.skipped){exit 1}"
```

### 2. CI script tests

```text
pwsh -NoProfile -File $env:TEMP/cbell-ci-pester.ps1
```

### 3. Start the isolated website

```text
pwsh -NoProfile -File ops/local/Start-Candidate.ps1 -StateFile $env:TEMP\cbell-lci-ac80dfd.json
```

### 4. Readiness

```http
GET http://127.0.0.1:64189/actuator/health/readiness
```

### 5. Homepage HTTP status

```text
curl.exe -fsS -o NUL -w %{http_code} http://127.0.0.1:64189/
```

### 6. Missing route

```text
curl.exe -sS -H "Accept: application/json" -o NUL -w %{http_code} http://127.0.0.1:64189/missing-ci-route-20261219
```

## Response Received

### 1. Workflow and release contracts

```text
exit code: 0
--- stdout ---
dependabotVerificationMetadataIsRegeneratedReadOnlyForReview()
ciRestoresCachedPesterAndRetriesTransientGalleryFailures()
dependencyReviewBlocksHighSeverityVulnerableAdditions()
websiteTestWorkerHasEnoughHeapForTheFullRepositorySuite()
productionWatchRunsOftenWithLeastPrivilegeAndNoInjectedContext()
staleAutomationIsBoundedExemptibleAndLeastPrivilege()
ciCancelsOnlySupersededPullRequestsAndBoundsWork()
codeQlPreservesAllDefaultSetupLanguagesAndBuildsJava()
ciBuildsAndPublishesOnLinuxWithoutGeneratedDatabaseSources()
ciCachesGradleAndRetainsFailedReports()
ciSummarizesTestResultsOnEveryOutcome()
ciCanBeRerunByHandForAMissedPush()
everyWorkflowActionUsesAFullCommitSha()
dependabotGroupsBothEcosystemsWithExistingLabels()
ciTestsGitHubScriptsWithPinnedPester()
```

### 2. CI script tests

```text
exit code: 0
--- stdout ---

Starting discovery in 2 files.
Discovery found 29 tests in 192ms.
Running tests.
[+] <spoke>\.github\scripts\tests\Test-ProductionSite.Tests.ps1 1.85s (1.3s|392ms)
[+] <spoke>\.github\scripts\tests\Write-TestSummary.Tests.ps1 272ms (213ms|43ms)
Tests completed in 2.14s
Tests Passed: 29, Failed: 0, Skipped: 0, Inconclusive: 0, NotRun: 0
```

### 3. Start the isolated website

```text
exit code: 0
--- stdout ---
{
  "baseUrl": "http://127.0.0.1:64189",
  "candidatePid": 20276,
  "candidatePort": 64189,
  "mongoPid": 22364,
  "mongoPort": 64188,
  "testMongoRoot": "<temp>\\christopherbell-test-mongo-e7a87e6a085d4b0f886f060d5e5dad89",
  "javaSocketRoot": "<socket-parent>\\cbell-jdk-78c3b46b491846d28ab12b93221abace",
  "candidateLog": "<temp>\\christopherbell-test-mongo-e7a87e6a085d4b0f886f060d5e5dad89\\candidate.out.log",
  "candidateErrorLog": "<temp>\\christopherbell-test-mongo-e7a87e6a085d4b0f886f060d5e5dad89\\candidate.err.log",
  "testAdministratorFile": null,
  "databaseName": "test",
  "ready": true
}
```

### 4. Readiness

```text
HTTP 200 
X-Request-Id: 238a13cb-8402-4fb3-8ddd-21ccaf641807
Set-Cookie: [REDACTED]
X-RateLimit-Limit: 10000
X-RateLimit-Remaining: 9999
X-RateLimit-Reset: 1797720057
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
Date: Sat, 19 Dec 2026 22:39:57 GMT
Connection: close

{"status":"UP"}
```

### 5. Homepage HTTP status

```text
exit code: 0
--- stdout ---
200
```

### 6. Missing route

```text
exit code: 0
--- stdout ---
404
```

## Evidence

- Candidate ac80dfdbe627470e1bcc53dd6998a5852122e984. The four changed contract tests failed against the old workflows. The candidate passed all 15 tests after rebuilding with ops/local/Invoke-Gradle.ps1 :website:bootJar :website:test --tests dev.christopherbell.configuration.GitHubAutomationConfigurationTest. Case 1 checks that XML. Case 2 runs the exact Test GitHub scripts step extracted from ci.yml.
- AC-1 and AC-2. In an isolated Debian export, pointed Git at the source repository for version resolution. The full ./gradlew build passed in 79 seconds. In a disposable copy ./gradlew --write-verification-metadata sha256 --continue build passed in 97 seconds and left identical XML. Compared all four edited files with the committed bytes. Removed the exports.
- AC-3. The local Windows build passed in 295 seconds, including WindowsSharedFolderNativeJnaIntegrationTest. The four Pester suites passed 189, 208, 208 and 77 cases. Both operations runs skipped the opt-in install root ACL case.
- Break It. An independent verifier ran the workflow script step in disposable fixtures. Missing and empty test directories failed. Failing and passing cases returned 1 and 0 with NUnit XML. The summary reported malformed XML and still included valid totals. The metadata description step returned changed=false on clean input and changed=true with an added component. No persisted application state changed.
- AC-4. The workflow test checks the main-only publication condition and both required jobs. Local readiness was UP. The homepage returned 200 and the unknown route returned 404. Reviewed candidate.out.log and candidate.err.log. Only validator deprecation, SpringDoc defaults and JNA native access warnings appeared. No unexpected errors or exceptions. Both ports had zero listeners after teardown.
- Case 1 started 2026-12-19T16:39:41-06:00, took 327 ms, candidate `ac80dfd`
- Case 2 started 2026-12-19T16:39:41-06:00, took 3485 ms, candidate `ac80dfd`
- Case 3 started 2026-12-19T16:39:45-06:00, took 11766 ms, candidate `ac80dfd`
- Case 4 started 2026-12-19T16:39:57-06:00, took 61 ms, candidate `ac80dfd`
- Case 5 started 2026-12-19T16:39:57-06:00, took 202 ms, candidate `ac80dfd`
- Case 6 started 2026-12-19T16:39:57-06:00, took 30 ms, candidate `ac80dfd`

## Bugs / Follow-ups
Windows-specific suites now run locally. All seven applicable PR checks passed. Main run 50549546089 built and published on Ubuntu. The Linux timer deployed 05cd803 and both hostnames reached the expected build with readiness UP. A real Dependabot event was outside this test.

## Document Status
complete

## Project
christopherbell-dev
