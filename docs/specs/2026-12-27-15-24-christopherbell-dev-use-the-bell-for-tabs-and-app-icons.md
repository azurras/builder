# Spec: Use the bell for tabs and app icons

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `icons-specreview` (`68d6ef91eaa4c3ba0bb492ebfb4a6c76a9f7648a94e576740e5e4e190cb34ce4`)
- **Revision:** `04db65282daf3f5c781f99a721dadaa23d1870f7`
- **Last Updated:** `2026-12-27`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/bell-icons-quiet/plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
The live site uses a bell in navigation, but its tab and app icon show teal initials.

- The SVG draws a dark tile with CB text. The manifest has no raster choice.
- A separate ICO fallback can retain the old identity.

## Goals
- Give tabs the navigation bell with a transparent background and a vermilion clapper (R-1).
- Carry the same identity into installed apps and fallback formats (R-2).

## Non-Goals
- Do not change navigation, application behavior, authentication, CSP, site theme settings or dependencies.
- Do not modify other active changes or existing user installations.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Serve a transparent bell at the existing SVG URL. Adapt the fine outline and vermilion clapper to light and dark browser preferences. |
| R-2 | Replace the ICO fallback and provide matching manifest artwork, PNG choices and a shared Apple touch link. Preserve public paths and application identity. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | The homepage, topic and error pages reference the versioned SVG. The bell stays legible at 16 and 32 pixels in both schemes without initials. |
| AC-2 | R-2 | Public ICO frames and app icons decode as bells. The manifest offers SVG and 192 and 512 pixel PNGs. Shared pages link a 180 pixel touch icon. |

## Verification
Exercise the committed build in an isolated local runtime. Check public assets again after the verified merge.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run regression tests and inspect browser links, rendered light and dark pixels, transparency and small previews under the served policy. | PASS | Chrome confirmed all three versioned links and transparent bell renders at 16, 32, 48 and 96 pixels in both schemes. |
| AC-2 | Validate asset declarations, HTTP responses, decoded dimensions and rendered fallback and app images. Check the manifest through the browser. | PASS | Chrome parsed the manifest and decoded both app PNGs, the touch icon and three ICO frames. |

## Architecture

### Current Architecture
- Templates link a versioned monogram. The manifest references its direct URL. Legacy clients can request an ICO separately.

```mermaid
flowchart TD
    Page --> Monogram
    Manifest --> Monogram
    Legacy --> ICO
```

### New Architecture
- The existing icon path serves a self-contained adaptive SVG. The manifest and shared metadata offer local raster alternatives.

```mermaid
flowchart TD
    Page --> BellSVG
    Manifest --> BellSVG
    Manifest --> BellPNG
    Page --> TouchPNG
    Legacy --> BellICO
```

#### Impact
- The build fingerprints updated images. Fallback formats use fixed colors and retain edge contrast on varied backgrounds.

## Assumptions
- Browser preferences control the SVG. Installed launchers manage their own refresh schedules.

## Risks
- Small strokes can disappear. Inspect actual raster output and both browser schemes.
- Cached icons can persist. Check the versioned asset and direct public paths after deployment.

## Definition of Done
- [x] Verify both criteria on one committed candidate and obtain independent combined review with zero blockers.
- [x] Confirm CI, merge and automatic deployment.

## Open Questions
- None.

## Implementation Notes
- The owner requested the approved navigation bell in browser tabs and installed apps.
- Independent spec review found zero blockers. The three regression tests failed on the old assets and passed on this candidate.
- The Gradle build, fingerprint verification, 434 JavaScript tests and 82 targeted Java tests passed.
- Both local browser cases passed with seeds 329 and 888 in 3063 ms. The disposable test runtime released both ports.
- Chrome checked raster and adaptive assets. Physical device installation and launcher refresh timing remain outside this proof.
- Independent reviewer combined found zero blockers on 04db65282daf3f5c781f99a721dadaa23d1870f7 after checking the full change and both criteria.
- [PR #1703](https://github.com/azurras/christopherbell.dev/pull/1703) passed seven PR checks. Merge `47e6f9560169e9820e9c47dc0a263b07de008df6` has the same tree as the verified candidate.
- Main CI, publication and CodeQL passed. The automatic deployment reached both public hostnames with readiness UP at `47e6f956`.
- The fingerprinted SVG, Apple touch image, manifest, both app PNGs and ICO matched the verified candidate.
- Cloudflare still served the old direct SVG from cache at age 1195 seconds. Its one-hour cache and existing shortcuts can delay refresh.
- The direct SVG with a fresh query returned the bell. The public tab uses the new fingerprinted URL.
