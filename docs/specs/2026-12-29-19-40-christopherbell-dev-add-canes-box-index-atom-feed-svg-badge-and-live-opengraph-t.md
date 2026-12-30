# Spec: Add Canes Box Index Atom feed, SVG badge, and live OpenGraph tags

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `defbd462-e7c3-47e8-abb8-111007142b23` (`7145a55417524e5ff391695591d7377227dfbe9a50c6375953dc2b1e9b5b2844`)
- **Revision:** `f84b493b67bb37232188a90ac6a0a810b67d519b`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\canes-feeds-badge-og\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Readers and automated tools lack a syndication feed, embeddable badge, and live price metadata for the Raising Cane's Box Index.

- RSS and Atom readers cannot subscribe to weekly Raising Cane's Box Index releases at `/canes-box-tracker/feed.xml`.
- External pages and README files cannot embed a live SVG price badge at `/canes-box-tracker/badge.svg`.
- Social link previews for `/canes-box-tracker` and `/canes-box-tracker?metro=<name>` show static generic copy without live price, YoY percent, store count, or week date.
- The `#canesBoxExportPopover` menu lacks links for the Atom feed and embeddable badge Markdown.

## Goals
- Provide a deterministic Atom 1.0 feed for weekly Raising Cane's Box Index releases (`R-1`).
- Provide a quiet flat dark embeddable SVG badge supporting optional `?metro=` filtering with strict XML escaping (`R-2`).
- Populate live verified price, YoY percent, store count, and week date in HTML OpenGraph and description tags (`R-3`).
- Keep feed and badge endpoints publicly readable with HTTP cache headers and conditional `304` responses (`R-4`).
- Expose the Atom feed and badge Markdown copy action inside `#canesBoxExportPopover` without extra toolbar buttons (`R-5`).
- Keep `CanesBoxTrackerService.java` untouched by reading cached history through `getCachedHistory(...)` (`R-6`).

## Non-Goals
- Do not modify `CanesBoxTrackerService.java` or `CanesBoxTrackerController.java`.
- Do not modify `StaticAssetRequestMatcher.java` because feed and badge payloads are dynamic.
- Do not change Raising Cane's collector scheduling, MongoDB schemas, or API response shapes under `/api/canes-box-tracker/`.
- Do not add new top-level toolbar buttons or layout changes outside `#canesBoxExportPopover` and `<head>`.
- Do not touch `/music` or add Void or Survive image uploads.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | `GET /canes-box-tracker/feed.xml` serves an Atom 1.0 feed (`application/atom+xml;charset=UTF-8`). It reverses cached history newest first and caps output at 52 entries, keeping unpriced weeks as `No verified price`. Each entry shows national average, verified metro count, store sample count, as-of-entry monthly YoY percent when available, and top three metro movers. Movers compare verified metro prices against the prior priced week, ranked by absolute USD delta descending then metro name ascending. Store sample counts use `max(sampleCount, storeSamples.size())` with minimum `1` per verified metro. Entry `<id>` uses `#week-<weekStartDate>`, and `<updated>` uses `collectedOn`, `<weekStartDate>T00:00:00Z`, or `2026-01-01T00:00:00Z` when empty. Output strips XML-illegal control characters before StAX escaping. Responses hash rendered UTF-8 bytes into weak SHA-256 `ETag` (`W/"<32 hex>"`), handle RFC 9110 `If-None-Match` `304`, and set `Cache-Control: public, max-age=300, stale-while-revalidate=600` and `Vary: Accept-Encoding`. `canes-box-tracker.html` adds the Atom alternate `<link>`. |
| R-2 | `GET /canes-box-tracker/badge.svg` serves a flat dark SVG badge (`image/svg+xml;charset=UTF-8`) with optional `?metro=`. Blank or whitespace `?metro=` selects national mode (`Canes Box Index`, national average plus optional YoY percent, or `No data`). Non-blank `?metro=` strips control characters, collapses whitespace, caps length at 80 characters, and matches verified `latest.metroPrices` by exact non-empty alphanumeric key. Punctuation-only or unmatched keys render `No data`. Output strips XML-illegal control characters before StAX escaping and computes dynamic unclipped width. SVG excludes scripts, `<foreignObject>`, and active link or `url(` attributes. Responses hash rendered UTF-8 bytes into weak SHA-256 `ETag` (`W/"<32 hex>"`), handle `304`, and set `Cache-Control: public, max-age=300, stale-while-revalidate=600`, `Vary: Accept-Encoding`, and `X-Content-Type-Options: nosniff`. |
| R-3 | `ToolsViewController` renders live verified latest price, monthly YoY percent when available, store count, and week date in `<meta name="description">`, `og:title`, and `og:description`. It omits YoY when unavailable and uses the same exact alphanumeric metro match rule as `R-2`. It preserves `pageTitle` (`<title>`) and canonical `previewUrl` (`og:url`). Empty history or unknown or unverified metros fall back to existing generic copy. |
| R-4 | `SecurityConfig.PUBLIC_URLS` explicitly permits `GET:/canes-box-tracker/feed.xml` and `GET:/canes-box-tracker/badge.svg` alongside existing `GET:/canes-box-tracker/**`. Non-GET methods such as `POST` and `DELETE` remain rejected. |
| R-5 | `#canesBoxExportPopover` in `canes-box-tracker.html` adds `Atom feed (XML)` (`href="/canes-box-tracker/feed.xml"`) and `Copy badge Markdown` without extra toolbar buttons. Existing `#canesBoxShareBtn` and `CANES_INDEX_SERIES_META` remain unchanged, and `a.canes-box-export-item` sets `display: block` and `text-decoration: none`. `Copy badge Markdown` uses `selectedMetroName`, then falls back to URL query `?metro=`, then national mode. Closing the modal metro drawer clears `selectedMetroName` and `?metro=`, returning copy mode to national. `buildCanesBoxBadgeMarkdown({ metroName, origin })` defaults `origin` to `https://www.christopherbell.dev`, encodes `?metro=` with `encodeURIComponent`, and escapes brackets after stripping control characters. Format: `[![Raising Cane's Box Index](<origin>/canes-box-tracker/badge.svg)](<origin>/canes-box-tracker)` or `[![Raising Cane's Box Index · <alt>](<origin>/canes-box-tracker/badge.svg?metro=<encoded>)](<origin>/canes-box-tracker?metro=<encoded>)`. |
| R-6 | New backend classes `CanesBoxSyndicationService.java` and `CanesBoxSyndicationController.java` live in `dev.christopherbell.canesboxtracker` and read history only through `CanesBoxTrackerService.getCachedHistory(HistoryView.SUMMARY)`. `CanesBoxTrackerService.java` stays unmodified. |
| R-7 | Automated suites, isolated MongoDB `test` runtime checks, and Playwright browser checks pass on the committed candidate SHA before PR creation. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `GET /canes-box-tracker/feed.xml` returns `200`, `application/atom+xml;charset=UTF-8`, and valid Atom 1.0 XML with newest-first entries capped at 52. Entries include national average (or `No verified price`), verified metro count, store sample count, as-of-entry YoY percent when available, and at most three metro movers. Headers include weak SHA-256 `ETag`, `Cache-Control: public, max-age=300, stale-while-revalidate=600`, and `Vary: Accept-Encoding`. Repeated calls return identical bytes. |
| AC-2 | R-1 | Matching `If-None-Match` (weak, strong, list, or `*`) returns `304` with empty body and matching `ETag`, `Cache-Control`, and `Vary`. Empty history returns valid Atom 1.0 XML with deterministic `ETag`. Hostile characters and control characters produce valid escaped XML. `canes-box-tracker.html` contains the Atom alternate `<link>`. |
| AC-3 | R-2 | `GET /canes-box-tracker/badge.svg` returns `200`, `image/svg+xml;charset=UTF-8`, and flat dark SVG with dynamic unclipped width. Headers include `X-Content-Type-Options: nosniff`, `Cache-Control: public, max-age=300, stale-while-revalidate=600`, `Vary: Accept-Encoding`, and weak SHA-256 `ETag`. National, metro, YoY, blank `?metro=`, punctuation-only `?metro=!!!`, and `No data` badges render cleanly. Matching `If-None-Match` returns `304` with empty body and matching headers including `nosniff`. |
| AC-4 | R-2 | `GET /canes-box-tracker/badge.svg` with `<script>alert(1)</script>`, `url(javascript:alert(1))`, `href=foo`, quotes, ampersands, and control characters returns well-formed SVG. Parsed XML contains zero `<script>` or `<foreignObject>` elements, zero `href`/`xlink:href`/`on*` attributes, and zero `url(` values inside attributes or styles. Hostile text appears only escaped inside text nodes. |
| AC-5 | R-3 | `/canes-box-tracker` and `/canes-box-tracker?metro=<name>` emit live verified price, optional YoY percent, store count, and week date in description and OpenGraph tags. `pageTitle` and `previewUrl` stay intact. Empty history, unknown metros, and punctuation-only queries fall back to generic copy. Hostile `?metro=` values stay HTML-escaped. |
| AC-6 | R-4 | Security matcher tests confirm unauthenticated `GET` matches `/canes-box-tracker/feed.xml` and `/canes-box-tracker/badge.svg`. `POST` and `DELETE` fail to match both paths. |
| AC-7 | R-5 | `#canesBoxExportPopover` contains `Atom feed (XML)`, `Copy badge Markdown`, and existing `#canesBoxShareBtn` without extra toolbar buttons. `a.canes-box-export-item` disables underlines. `buildCanesBoxBadgeMarkdown` returns encoded Markdown for national and metro states, strips control characters, and escapes brackets. `Copy badge Markdown` uses `selectedMetroName`, then URL query `?metro=`, then national mode. |
| AC-8 | R-6 | `git diff origin/main -- website/src/main/java/dev/christopherbell/canesboxtracker/CanesBoxTrackerService.java` is empty. Syndication classes read data only via `getCachedHistory(HistoryView.SUMMARY)`. |
| AC-9 | R-7 | Full `./gradlew --no-daemon check`, isolated MongoDB `test` candidate checks, and Playwright browser checks pass on the committed candidate SHA. Owned processes stop with zero leftover listeners. |

## Verification
Run targeted unit, MockMvc, security, JS, and full Gradle checks plus isolated runtime and browser verification on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | `CanesBoxSyndicationServiceTest` and `CanesBoxSyndicationControllerTest` parse Atom XML via namespace-aware parser and verify headers, ordering, 52-entry cap, unpriced weeks, as-of-entry YoY, 3-mover cap, and determinism. | PASS | Service, controller, and full Gradle tests passed on `54e65f69`; live `GET /canes-box-tracker/feed.xml` returned `200`, `application/atom+xml; charset=UTF-8`, `Cache-Control: public, max-age=300, stale-while-revalidate=600`, `Vary: Accept-Encoding`, weak `ETag` `W/"99b030b3750498a56e17b8a6677546f1"`. |
| AC-2 | Controller tests verify `304` for weak, strong, list, and `*` `If-None-Match`, empty history deterministic `ETag`, hostile XML and control-char escaping, and `ViewControllerTest` checks `<link rel="alternate">`. | PASS | All `304` variants, mismatch `200`, empty deterministic `ETag`, XML escaping, and alternate `<link>` passed in unit/MockMvc tests and live candidate (`atom-feed-304`, `atom-feed-304-wildcard`, `feed-etag-mismatch-200`, `page-national-og-and-atom-link`). |
| AC-3 | `CanesBoxSyndicationServiceTest` and `CanesBoxSyndicationControllerTest` parse SVG XML, check headers, `nosniff` on `200` and `304`, empty `304` body, dynamic width, national, metro, blank, punctuation-only, and `No data` outputs. | PASS | Unit/MockMvc tests passed all cases; live candidate returned `200`/`304`, `image/svg+xml; charset=UTF-8`, `X-Content-Type-Options: nosniff`, `Cache-Control`, `Vary`, weak `ETag` `W/"0f4ad142ffbe28fabfe7150408a43a8c"`, and `No data` for `?metro=Austin`, `?metro=!!!`, and oversized 200-char `?metro=`. |
| AC-4 | Service and controller tests pass `<script>`, `url(javascript:alert(1))`, `href=foo`, quotes, ampersands, and control characters via `?metro=` and inspect parsed XML for zero active elements or attributes. | PASS | `<svg>` uses `aria-labelledby="badge-title"` and `<title id="badge-title">`, keeping untrusted text out of all attributes. Service/controller tests verified zero `<script>`, `<foreignObject>`, `href`, `xlink:href`, `aria-label`, `on*`, or attribute `url(` values; live candidate escaped `<script>alert(1)</script>` cleanly. |
| AC-5 | `ViewControllerTest` verifies live national, live metro with YoY, preserved `pageTitle` and `previewUrl`, empty-history, unknown-metro, and punctuation-only fallbacks, plus escaped hostile `?metro=` metadata. | PASS | `ViewControllerTest` passed live national/metro/YoY, preserved `pageTitle`/`previewUrl`, fallbacks, and escaped hostile `?metro=`; live candidate passed `page-national-og-and-atom-link` and `page-metro-og-fallback`. |
| AC-6 | `SecurityConfigTest` verifies unauthenticated `GET` access and rejects `POST` and `DELETE` for both new endpoints. | PASS | `SecurityConfigTest` passed `GET` permit and `POST`/`DELETE` rejection; live candidate rejected `POST /canes-box-tracker/feed.xml` and `POST /canes-box-tracker/badge.svg` with `403`. |
| AC-7 | `canes-box-export.test.js` and `canes-box-tracker.test.js` verify `buildCanesBoxBadgeMarkdown`, popover markup, `a.canes-box-export-item` CSS, and `CANES_INDEX_SERIES_META`; Playwright exercises the popover live. | PASS | JS tests passed; Playwright verified `display: block`, `text-decoration-line: none`, national and `?metro=Austin` clipboard Markdown, zero console/network errors, and inspected dark desktop, light desktop, mobile `390x844`, and SVG badge screenshots. |
| AC-8 | Inspect `git diff --stat origin/main` and confirm `CanesBoxTrackerService.java` has zero modifications and syndication classes only call `getCachedHistory(...)`. | PASS | `canes-service-disjointness` (`git diff --exit-code origin/main -- website/src/main/java/dev/christopherbell/canesboxtracker/CanesBoxTrackerService.java`) exited `0`; `ModularMonolithArchitectureTest` passed via published `canesboxtracker.api`. |
| AC-9 | Run `.\ops\local\Invoke-Gradle.ps1 --no-daemon check`, build `bootJar`, start `Start-Candidate.ps1`, curl all endpoints (`200`, `304`, `?metro=`), inspect `/canes-box-tracker` in Playwright (dark, light, mobile `390x844`), and stop with `Stop-Candidate.ps1`. | PASS | Full `check :website:bootBuildInfo :website:bootJar` exited `0` on `54e65f69`; isolated MongoDB `test` candidate (`DB=test`, `/actuator/info` verified `54e65f69`), 15 HTTP checks, Playwright checks, and `Stop-Candidate.ps1` cleanup (`LEFTOVER_LISTENERS=0`) all passed. |

## Architecture

### Current Architecture
- `SecurityConfig.PUBLIC_URLS` already permits `GET:/canes-box-tracker/**`.
- `ToolsViewController` returns static generic copy for `/canes-box-tracker` and name-only copy for `/canes-box-tracker?metro=<name>`.
- `CanesBoxTrackerService` exposes cached weekly history via `getCachedHistory(HistoryView)` sorted oldest-to-newest with weak ETags.
- No Atom feed or SVG badge endpoint exists under `/canes-box-tracker/`.
- `#canesBoxExportPopover` lists copy summary, copy link, PNG, SVG, historical CSV, and historical JSON actions.

```mermaid
flowchart TD
    Browser["Browser / Crawler"] --> ViewCtrl["ToolsViewController"]
    Browser --> TrackerCtrl["CanesBoxTrackerController"]
    ViewCtrl --> Template["canes-box-tracker.html (static copy)"]
    TrackerCtrl --> Service["CanesBoxTrackerService"]
```

### New Architecture
- `CanesBoxSyndicationService` reads cached history through `CanesBoxTrackerService.getCachedHistory(HistoryView.SUMMARY)` and computes Atom 1.0 XML, flat dark SVG badges, monthly YoY percent, notable movers, and live OpenGraph metadata.
- `CanesBoxSyndicationController` serves `GET /canes-box-tracker/feed.xml` and `GET /canes-box-tracker/badge.svg` with cache headers, weak SHA-256 `ETag`, `304` handling, and `nosniff` on SVG responses.
- `ToolsViewController` delegates `/canes-box-tracker` preview metadata construction to `CanesBoxSyndicationService`.
- `canes-box-tracker.html`, `canes-box-export.js`, `canes-box-tracker.js`, and `tools.css` wire the Atom `<link>` tag and two popover menu items.

```mermaid
flowchart TD
    Client["Browser / Feed Reader / Embed"] --> Sec["SecurityConfig (GET permitAll)"]
    Sec --> SyndCtrl["CanesBoxSyndicationController"]
    Sec --> ViewCtrl["ToolsViewController"]
    SyndCtrl --> SyndSvc["CanesBoxSyndicationService"]
    ViewCtrl --> SyndSvc
    SyndSvc --> TrackerSvc["CanesBoxTrackerService (read-only)"]
    ViewCtrl --> Template["canes-box-tracker.html (live OG + link)"]
```

#### Impact
- External feed readers and README badges gain cacheable, deterministic public endpoints.
- Social link shares display current verified price, YoY percent, store count, and week date.
- `CanesBoxTrackerService.java` stays untouched, eliminating merge conflicts with parallel work.

## Assumptions
- `CanesBoxTrackerService.getCachedHistory(HistoryView.SUMMARY)` returns weeks oldest-to-newest and retains `latest.storeSamples`, weekly `averagePrice`, and `metroPrices` with `sampleCount`.
- Local isolated MongoDB `test` runs cleanly through `ops\local\Start-Candidate.ps1` and `ops\local\Stop-Candidate.ps1`.
- An empty `test` database exercises `No data` and fallback paths live. Unit and MockMvc tests cover populated data, YoY, movers, and escaping.

## Risks
- XML or SVG injection via `?metro=` or upstream metro names: mitigated by StAX `XMLStreamWriter`, control-character stripping, strict tests, and `X-Content-Type-Options: nosniff`.
- Badge text clipping on long metro names or wide characters: mitigated by character-class width estimation with padding and length capping.
- Non-deterministic Atom `<updated>` timestamps breaking `ETag` caching: mitigated by deriving timestamps solely from snapshot fields or a fixed epoch constant when empty.
- Existing `ViewControllerTest` failing after adding constructor dependency to `ToolsViewController`: mitigated by adding `@MockitoBean` for `CanesBoxSyndicationService` with empty-history fallback stubbing in `ViewControllerTest`.
- Unescaped brackets in Markdown badge alt text: mitigated by sanitizing `[` `]` and newlines in `buildCanesBoxBadgeMarkdown`.
- Parallel merge conflict on `CanesBoxTrackerService.java`: mitigated by never editing that file.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] `CanesBoxTrackerService.java` has zero diff against `origin/main`.
- [x] Unit, MockMvc, security, JS, and full `./gradlew --no-daemon check` suites pass on the candidate commit.
- [x] Local isolated runtime verification and Playwright checks pass with cleanup verified.
- [x] Independent combined review returns `ready` with zero blockers.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-29` for project `christopherbell-dev` (Item 5 `mgr-canes-distribution`).
- Disjointness constraint: Item 8 owns `CanesBoxTrackerService.java` in parallel; this change only calls `getCachedHistory(HistoryView.SUMMARY)`.
- Prior reviewed draft fingerprint (revisions for B-1, B-2, B-3, W-1..W-5): `b139653724fc66ba994d49a42b8cf35e1151970052e209bb3ff09d493ec769c4`.
- `SecurityConfig.PUBLIC_URLS` already permits `GET:/canes-box-tracker/**`; explicit feed and badge entries guard against future wildcard narrowing.
- Added published API package `dev.christopherbell.canesboxtracker.api` (`CanesBoxPagePreview`, `CanesBoxPagePreviewProvider`) so `ToolsViewController` obeys `ModularMonolithArchitectureTest` without weakening ArchUnit baselines.
- Fixed a pre-existing mobile `390x844` overflow on `.canes-box-export-popover` in `tools.css` (`popRight: 401.9px` -> flush inside hero actions row) caught by Playwright.
- Fixed combined review blockers on `54e65f69`: replaced `aria-label` with `aria-labelledby="badge-title"` and `<title id="badge-title">`, removed the test exemption, re-recorded all 18 cases against the spoke worktree SHA, and applied W-1/W-2/W-4 cleanup.
- Combined review (`12a1574a-582c-493c-a2b8-62d82b0c4005`): `ready` with 0 blockers on `54e65f69efc3ddb208a0771ac0d2a1911af97a05` (residual warning `W-3`: YoY text omits comparison month label on fallback).
- CodeQL fix (`dc99756cd39b360b92748b7e46ce34b4592ddf19`): escaped backslashes first in `escapeMarkdownAltText` in `canes-box-export.js` and added backslash+bracket test coverage in `canes-box-export.test.js`.
- Re-verified after merge with `main` (`f86c84db`) at `f84b493b67bb37232188a90ac6a0a810b67d519b`: merge delta matches `f1adb67e..f86c84db` identically (0 extra lines), full Gradle check+bootJar and 14/14 isolated runtime+Playwright cases passed.
- Durable evidence report: `C:\Users\Christopher\Developer\builder\.git\builder-evidence\2026-12-29-20-24-christopherbell-dev-canes-box-index-atom-feed-svg-badge-and-live-opengraph-tags.md`.
- Outcome: PR #1723 merged verified head `f84b493b67bb37232188a90ac6a0a810b67d519b` (prior `54e65f69`, CodeQL fix `dc99756c`) as `89ea375f62aa6faae6a67d7a075cd00d7d83ea37` (`89ea375`). Production readback confirmed live revision `89ea375`.
- Reviews: spec `71f28ada-490b-4e04-bab4-33632ca4f1cc` (`ready`, 0 blockers); combined `57dbccb0-4dfe-4d41-97bb-f46c7b25c5e7` (`ready`, 0 blockers); CodeQL delta `9fdfb6a5-59d6-47ab-ab2b-343c2d5cd0c9` (`ready`, 0 blockers); merge delta `791a4c62-e145-42a3-96b0-5b672fd550ff` (`ready`, 0 blockers).
