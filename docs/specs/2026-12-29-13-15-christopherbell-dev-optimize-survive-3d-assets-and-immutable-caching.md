# Spec: Optimize Survive 3D assets and immutable caching

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `63acf9f1-987a-4f2f-903c-2aed15e226fa` (`9b5a22bee8d7e02f554dada280919a4089d22942efc4ddd2ee81ea6164ec29bd`)
- **Revision:** `34caf66ab3c9a42eb54add318210b36f92cac418`
- **Last Updated:** `2026-12-29`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\perf-survive-assets\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The `/survive` 3D island downloads unversioned textures and `.glb` models, and its PNG files carry redundant alpha channels and metadata chunks. Unversioned `/images/survive/...` responses receive a one-hour cache header instead of one-year immutable caching.

- Runtime scripts hardcode `/images/survive/ronfaure` and `/images/survive/foliage-atlas.png`, bypassing `VersionedStaticAssetCacheFilter`.
- All 10 `ronfaure/*-normal.png` maps and `face-diffuse.png` are stored as RGBA (`color_type=6`) with fully opaque alpha and ~500 bytes of extra metadata chunks.
- All 14 PNG assets total `2,385,321` bytes before lossless recompression (`foliage-atlas.png`, `foliage.png`, `face-diffuse.png`, `flora-alpha.png`, and 10 `ronfaure/*-normal.png` maps).
- All 12 `ronfaure/*.jpg` diffuse textures carry `APP1` and `APP2` metadata segments (`512` bytes each, `6,144` bytes total).
- The four baked JSON meshes (`adventurer.json`, `wolf.json`, `bear.json`, `boar.json`) are already minified with zero floats (all integer coordinates).

## Goals
- Shrink Survive PNG textures losslessly with zero pixel loss or normal-map banding (`R-1`).
- Strip redundant metadata from `ronfaure/*.jpg` textures losslessly while leaving legacy JPGs and already-compact integer JSON meshes unchanged (`R-2`).
- Route all active `/survive` texture and `.glb` fetches through release-versioned `/<version>/images/survive/...` URLs with one-year immutable cache headers (`R-3`).
- Keep graceful `/images/survive` fallback for unit tests without a DOM or versioned template (`R-4`).

## Non-Goals
- Do not modify `adventurer.json`, `wolf.json`, `bear.json`, or `boar.json` because they are already minified integer arrays.
- Do not re-encode large legacy JPGs (`island-materials.jpg`, `actor-materials.jpg`, `authored-actors.jpg`) because no JPEG encoder is installed on this host and the active Three.js renderer does not load them.
- Do not modify `survive-world-renderer.js`, Java backend files, `SecurityConfig.java`, `application.yml`, or files outside the assigned owned paths.
- Do not delete `foliage.png`; optimize it losslessly in place.
- Do not deploy to production or merge the pull request.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Losslessly optimize all 14 PNG files under `static/images/survive/` and `static/images/survive/ronfaure/`, converting fully opaque RGBA files to RGB and keeping every decoded RGB/RGBA pixel identical. |
| R-2 | Strip redundant `APP1`/`APP2` metadata segments from `ronfaure/*.jpg` losslessly and verify JSON mesh byte counts remain unchanged. |
| R-3 | Expose `data-survive-asset-sample` on `<body>` in `templates/survive.html` using Thymeleaf `@{/images/survive/foliage-atlas.png}`. Route every texture and `.glb` request in `survive-three-actors.js`, `survive-three-scenery.js`, and `survive-world-materials.js` through `resolveSurviveAssetBase(documentRoot)`. |
| R-4 | Implement `resolveSurviveAssetBase(documentRoot)` returning `/images/survive` when no DOM, attribute, or versioned stylesheet matches. Accept only `""` or one version segment matching `^(?!\.\.?$)[A-Za-z0-9._-]+$` before `/images/survive`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Every modified PNG (`bit_depth=8`, `interlace=0`) keeps identical RGB/RGBA pixels. Opaque normal maps and `face-diffuse.png` use `color_type=2`, alpha maps keep `color_type=6`, and total PNG bytes drop below `2,150,000`. |
| AC-2 | R-2 | Every modified `ronfaure/*.jpg` keeps byte-identical `SOF`, `DQT`, `DHT`, `DRI`, `APP0`, `APP14`, and `SOS..EOI` segments while shrinking. All four JSON meshes and three legacy JPGs (`island-materials.jpg`, `actor-materials.jpg`, `authored-actors.jpg`) stay byte-for-byte unchanged. |
| AC-3 | R-3 | On the live `test` candidate, `/survive` serves a versioned `data-survive-asset-sample` and issues zero unversioned `/images/survive/` requests. Versioned `adventurer.json`, `foliage-atlas.png`, `grass-normal.png`, and `ffxi-adventurer.glb` return `200` with `Cache-Control: max-age=31536000, public, immutable`. |
| AC-4 | R-3 | Playwright checks `/survive` at `1440x900` and `390x844` under `prefers-color-scheme: dark` and `prefers-color-scheme: light` with zero console, page, or HTTP errors. Saved screenshots confirm the dark shell and 3D scene stay intact. |
| AC-5 | R-4 | Unit tests cover `resolveSurviveAssetBase` for valid `data-asset-prefix` (`/images/survive` or `/<version>/images/survive`), `data-survive-asset-sample`, stylesheet fallback, missing DOM, and rejected unsafe inputs. All Java and JS checks pass. |

## Verification
Run lossless pixel-equivalence checks, targeted JS tests, full `:website:check :website:bootBuildInfo :website:bootJar`, and isolated local candidate runtime verification with Playwright screenshots.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Decode each baseline and optimized PNG in Python, asserting `bit_depth=8`, `interlace=0`, identical RGB/RGBA pixels, and valid `color_type`. Print exact before/after raw and gzip byte totals. | PASS | `optimize_survive_assets.py verify` exited 0 on `34caf66a`. All 14 PNGs passed pixel equality: raw `2,385,321` to `2,090,184` (`-295,137` B, `-12.4%`), gzip `2,384,108` to `2,089,256` B. |
| AC-2 | Parse each `ronfaure/*.jpg` segment list before and after stripping `APP1`/`APP2`, asserting all other segments match byte-for-byte. Confirm `git diff` leaves all four JSON meshes and three legacy JPGs untouched. | PASS | All 12 `ronfaure/*.jpg` kept identical non-`APP1`/`APP2` segments and `SOS..EOI` bytes: raw `968,390` to `962,246` (`-6,144` B), gzip `964,871` to `960,655` B. Four JSON meshes and three legacy JPGs stayed byte-identical. |
| AC-3 | Start the isolated `test` candidate via `ops\local\Start-Candidate.ps1 -WithTestAdministrator`. Read `data-survive-asset-sample` from `/survive` and confirm HTTP `200` plus immutable headers on `adventurer.json`, `foliage-atlas.png`, `grass-normal.png`, and `ffxi-adventurer.glb`. | PASS | Live candidate `34caf66a` on `http://127.0.0.1:59202` (`db=test`, `UP`) returned version `/452ba82036ea35349b1a`. All 4 checks returned `200` with `max-age=31536000, public, immutable`; unversioned control returned `max-age=3600, public`. All 41 live `/images/survive/` requests were versioned and immutable. |
| AC-4 | Run Playwright against `/survive` at `1440x900` and `390x844` with `prefers-color-scheme: dark` and `light`. Assert zero unversioned `/images/survive/` requests, zero console/page/HTTP errors, and inspect screenshots via `read_file`. | PASS | Chrome headless SwiftShader passed all 4 scenarios plus joined 3D world (`AssetCheck`, night lighting) with `0` console, `0` page, `0` HTTP errors, and `0` unversioned requests. Screenshots inspected via `read_file` show an intact dark shell and 3D West Ronfaure scene. |
| AC-5 | Test `resolveSurviveAssetBase` (including external, `//`, multi-segment, `/../`, `/./`, backslash, encoded slash, query, and fragment rejections), Three.js loaders with `defaultView`, and `survive.html` template markup. Run `node --check` and `ops\local\Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar`. | PASS | `node --check` passed on 3 touched JS files. `node --test` passed `54/54` tests. `Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar` exited `0` on `34caf66a` (including Pester, Java, checkstyle, `jsTest`, and static asset fingerprint verification). |

## Architecture

### Current Architecture
- `templates/survive.html` versions CSS and JS via Thymeleaf `@{...}` but exposes no versioned `/images/survive` path.
- `survive-three-actors.js` and `survive-three-scenery.js` hardcode `/images/survive/ronfaure` and `/images/survive/foliage-atlas.png`.
- `survive-world-materials.js` hardcodes `/images/survive/...` texture URLs.
- `VersionedStaticAssetCacheFilter` upgrades only URLs matching `^/[^/]+/(?:(?:css|js|images|vendor)/.+|favicon\.ico)$` to one-year immutable caching.
- PNG normal maps store opaque alpha channels and redundant color/EXIF metadata chunks.

```mermaid
flowchart TD
    Tpl["survive.html (no image version)"] --> JS["Survive JS (hardcoded /images/survive)"]
    JS --> Filter["VersionedStaticAssetCacheFilter (bypassed)"]
    Filter --> Resp["Cache-Control: max-age=3600, public"]
```

### New Architecture
- `templates/survive.html` sets `data-survive-asset-sample` on `<body>` using `th:attr="data-survive-asset-sample=@{/images/survive/foliage-atlas.png}"`.
- `survive-world-materials.js` exports `resolveSurviveAssetBase(documentRoot)`. It checks `body.dataset.assetPrefix` (`/images/survive` or `/<version>/images/survive`, optional trailing `/`), then `body.dataset.surviveAssetSample`, then `link[rel="stylesheet"][href*="/css/survive.css"]`, then `/images/survive`.
- Every candidate version segment must match `^(?!\.\.?$)[A-Za-z0-9._-]+$`, accepting Spring's 20-hex `@staticAssetFingerprint@` and rejecting traversal, backslashes, whitespace, and encoding.
- `survive-three-actors.js`, `survive-three-scenery.js`, and `survive-world-materials.js` compute `assetBase` once per initialization and pass it into their texture and `.glb` loaders.
- Optimized PNG textures use lossless RGB/RGBA IDAT streams with `zlib` level 9 and optimal row filtering.
- `ronfaure/*.jpg` textures drop redundant `APP1`/`APP2` metadata chunks without re-encoding scan data.

```mermaid
flowchart TD
    Tpl["survive.html (data-survive-asset-sample)"] --> Helper["resolveSurviveAssetBase(documentRoot)"]
    Helper --> JS["Three actors, scenery, legacy materials"]
    JS --> Filter["VersionedStaticAssetCacheFilter (matched)"]
    Filter --> Resp["Cache-Control: max-age=31536000, public, immutable"]
```

#### Impact
- Active `/survive` image and `.glb` downloads shrink losslessly and cache immutably for one year.
- Unit tests without DOM metadata continue to receive `/images/survive/...` URLs with no breaking changes.
- No backend Java code, database schema, security rules, or build configuration changes.

## Assumptions
- Baseline commit on `christopherbell-dev` is `13e35c69cb9ecf74195745d2fe00d4b6cef5e49e`.
- Spring `ResourceUrlEncodingFilter` rewrites `th:attr="data-survive-asset-sample=@{/images/survive/foliage-atlas.png}"` because `foliage-atlas.png` is a concrete file under `/images/**`.
- No external image tools (`oxipng`, `pngquant`, `Pillow`, `mozjpeg`) are installed on this host; pure Python stdlib handles lossless PNG/JPG optimization.
- All `ronfaure/*.png` normal maps are decoded with `THREE.NoColorSpace` and diffuse/alpha textures use browser default sRGB matching `THREE.SRGBColorSpace`.

## Risks
- Stripping ICC and metadata chunks from `face-diffuse.png`, `foliage-atlas.png`, `flora-alpha.png`, or `ronfaure/*.jpg` can shift colors subtly; inspect live Playwright screenshots visually.
- `th:attr` can render an unversioned URL under a test profile or if `ResourceUrlEncodingFilter` skips `data-*` attributes; rely on the versioned `/css/survive.css` fallback and live checks.
- An unsafe `data-asset-prefix` or `data-survive-asset-sample` value can redirect asset fetches externally; allow only `""` or one segment matching `^(?!\.\.?$)[A-Za-z0-9._-]+$` before `/images/survive`.
- Removing alpha from a PNG that actually carries transparency would break cutouts; mitigate by checking every alpha byte equals `255` and asserting bit-for-bit pixel equality.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] Candidate is stopped cleanly via `Stop-Candidate.ps1` with zero leftover listeners.
- [x] Durable verification report is saved and validated under `.git/builder-evidence/`.
- [x] `preflight_spoke_pr.py --fetch` passes before opening the pull request.

## Open Questions
- None.

## Implementation Notes
- Initial authority: Performance Item 6 assigned to `mgr-perf-survive-assets` on `2026-12-29` for project `christopherbell-dev`.
- Host inspection confirmed `adventurer.json` (`1,481,722` B), `wolf.json` (`233,096` B), `bear.json` (`162,845` B), and `boar.json` (`159,736` B) are already minified integer arrays with zero floats.
- Host inspection confirmed `foliage.png` (`394,776` B) has zero code references; optimize it losslessly in place.
- Host inspection confirmed `island-materials.jpg` (`439,272` B), `actor-materials.jpg` (`340,830` B), and `authored-actors.jpg` (`226,423` B) have zero metadata segments and are unused by the active Three.js renderer.
- Unowned `survive-world-renderer.js` keeps hardcoded `/images/survive/${kind}.json`; the live `/survive` page uses `survive-three-renderer.js` instead.
- Candidate verification note: Playwright's bundled `chrome-headless-shell` was absent on this host, so `verify_survive_live.py` launched installed Chrome (`channel="chrome"`) with SwiftShader WebGL. Pre-existing minor observation: `fishing-boat.glb` is fetched twice (once by actors, once by scenery), both served with immutable caching.
- Step 2 spec review (`63acf9f1-987a-4f2f-903c-2aed15e226fa`): `ready`, 0 blockers (`9b5a22bee8d7e02f554dada280919a4089d22942efc4ddd2ee81ea6164ec29bd`).
- Step 5 combined review (`96937cc3-2566-4999-b9b6-229f51cc2443`): `ready`, 0 blockers on `071d6da4ac09af1c7fb728d150db7ab1e85d5436` (3 minor non-blocking notes).
- Merged `origin/main` (`7783f39deb3559096c55e5482d36ff07b39f8839`, containing PR #1717 and PR #1718) cleanly into `34caf66ab3c9a42eb54add318210b36f92cac418` with strictly 32 owned files changed vs `origin/main`.
- Step 5 combined re-review (`96937cc3-2566-4999-b9b6-229f51cc2443`): `ready`, 0 blockers on `34caf66ab3c9a42eb54add318210b36f92cac418` (updated `53/53` -> `54/54` per merged test).
- Outcome: PR #1719 (`https://github.com/azurras/christopherbell.dev/pull/1719`) passed CI and merged verified head `34caf66ab3c9a42eb54add318210b36f92cac418` as `f1adb67e3cf1206ec4620918bedab4d257b32bcd`. Production readback confirmed revision `f1adb67`.
