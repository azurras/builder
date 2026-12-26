# Spec: What's For Lunch minimalist copy, layout, and theme polish

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `wfl-minimalist-spec-reviewer` (`1bfa556212bb00ce1817af20bdfaa88cc11f16c271fa71605dbf97cce49e6f75`)
- **Revision:** `e3f8b47d2202193b12c7496a88db2a6cd689a0db`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\wfl-minimalist\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
What's For Lunch routes (`/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}`) mix legacy green styles, hardcoded dark hex fallbacks, heavy shadows, and extra header chrome with the minimalist `--cb-*` theme.

- `wfl-list.html` renders a `.home-kicker` eyebrow and a tall `site-hero-lunch` banner that diverges from `/wfl` and `/wfl/restaurants/{id}`.
- `whats-for-lunch.css` uses hardcoded green accents (`#4f7d4d`, `rgba(79, 125, 77, 0.38)`), drop shadows (`box-shadow: 0 0.75rem 1.5rem rgba(0, 0, 0, 0.35)`), and dark-only hex fallbacks (`#1e232b`, `#374151`, `#f3f4f6`, `#262c36`).
- Legacy `.wfl-secondary-nav` and `.lunch-pick` styles on list pages use green success accents, fixed non-wrapping headers, and `800` font weights instead of flat `--cb-*` minimalist styling.
- Narrow viewports (`390×844`) need verified zero horizontal overflow and readable contrast in both dark and light themes across `/wfl` and `/wfl/top-liked`.

## Goals
- Remove the `.home-kicker` eyebrow and flatten the `site-hero-lunch` header in `wfl-list.html` (`R-1`).
- Replace hardcoded colors, dark-only fallbacks, and card shadows in `whats-for-lunch.css` with `--cb-*` tokens and flat borders (`R-2`).
- Tighten copy, typography weight, and spacing across owned WFL templates and scripts while preserving all existing test and accessibility contracts (`R-3`).
- Confirm zero horizontal overflow on `390×844` mobile and crisp dark/light theme rendering across `/wfl`, `/wfl/top-liked`, and local feature suites (`R-4`).

## Non-Goals
- Do not edit `ViewControllerTest.java`, `main.css`, `tools.css`, `index.html`, Canes, Void, or `docs/specs/`.
- Do not add Void or Survive image uploads.
- Do not modify backend controllers, services, API paths, or database schemas.
- Do not run `/music` local verification (`-MusicMediaToolsRoot` is unavailable on this host).
- Do not merge the pull request or remove the worktree.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove the `.home-kicker` eyebrow from `wfl-list.html` and flatten `.site-hero-lunch` styling in `whats-for-lunch.css` to match `/wfl` while keeping all `ViewControllerTest` assertions. |
| R-2 | Audit and update `whats-for-lunch.css` to replace hardcoded green accents, unnecessary box shadows, and dark-only hex fallbacks with `--cb-*` tokens, consistent accent focus rings, and flat borders. |
| R-3 | Tighten copy and spacing in owned WFL files without breaking `a11y-markup.test.js`, `feature-stylesheets.test.js`, `wfl-thumbs-contract.test.js`, `whats-for-lunch-copy.test.js`, `wfl-list.test.js`, or `wfl-ui.test.js`. |
| R-4 | Prevent horizontal overflow on `390×844` mobile viewports and verify dark and light theme contrast, console cleanliness, and candidate cleanup on `/wfl` and `/wfl/top-liked`. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `wfl-list.html` omits `.home-kicker`, renders a flat compact `.site-hero-lunch` header, and passes `ViewControllerTest` for `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}`. |
| AC-2 | R-2 | `whats-for-lunch.css` contains zero `#4f7d4d` or `rgba(79, 125, 77` green accents, zero `0.75rem 1.5rem` card shadows, and consumes `--cb-*` tokens without hardcoded dark fallback hex colors. |
| AC-3 | R-3 | All JS tests (`:website:jsTest`), `node --check` on touched JS files, `ViewControllerTest`, and `:website:check` pass with zero broken accessibility, focus, or thumb vote contracts. |
| AC-4 | R-4 | Playwright checks pass on `/wfl` and `/wfl/top-liked` with zero `390×844` overflow, zero console or 5xx errors, inspected dark/light screenshots, 10 passing feature groups, and zero leftover listeners. |

## Verification
Run targeted static, unit, build, feature-map, and real-browser checks on the committed candidate SHA.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect `wfl-list.html` diff, run `ViewControllerTest`, and verify `/wfl/top-liked` header visually in Playwright. | PASS | `.home-kicker` removed; `ViewControllerTest` passed; `/wfl/top-liked` header is flat (`border-bottom: 0px`, `20px`/`16px` top padding). |
| AC-2 | Search `whats-for-lunch.css` for `#4f7d4d`, `rgba(79, 125, 77`, `box-shadow`, and dark fallback hex values, plus inspect rendered dark and light screenshots. | PASS | Static audit passed with zero `#4f7d4d`, zero `rgba(`, zero card shadows, and only `#f9fafb` button text on `--cb-accent-fill`. |
| AC-3 | Run `node --check` on touched JS files, `:website:jsTest`, `ViewControllerTest`, and full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` via `record_run.py`. | PASS | `node --check`, targeted `:website:jsTest`, `ViewControllerTest`, and full `:website:check :website:bootBuildInfo :website:bootJar --rerun-tasks` passed on `e3f8b47d`. |
| AC-4 | Start isolated MongoDB `test` candidate and run all 10 non-Music feature groups. Capture dark, light, and `390×844` Playwright screenshots and verify zero listeners after `Stop-Candidate.ps1`. | PASS | 13/13 non-Music feature cases passed; 10/10 Playwright checks passed with zero overflow or errors; visually inspected; 0 leftover listeners. |

## Architecture

### Current Architecture
- `whatsforlunch.html` and `restaurant.html` use `.lunch-void-page` rules in `whats-for-lunch.css`.
- `wfl-list.html` renders a `.home-kicker` eyebrow and tall `.site-hero-lunch` header and uses legacy green `.lunch-pick` and `.wfl-secondary-nav` styles.
- `whats-for-lunch.css` mixes `--cb-*` tokens with dark-only hex fallbacks, green accents, and hover drop shadows.

```mermaid
flowchart TD
    Templates["WFL Templates (whatsforlunch, wfl-list, restaurant)"] --> Legacy["Legacy green styles + home-kicker + shadows"]
    Templates --> VoidStyles["lunch-void-page styles with dark hex fallbacks"]
    Legacy --> Browser["Rendered WFL Pages"]
    VoidStyles --> Browser
```

### New Architecture
- All three WFL templates use a flat, compact header with no `.home-kicker` eyebrow.
- `whats-for-lunch.css` consumes shared `--cb-*` tokens directly so dark and light themes switch consistently.
- Flat borders, `--cb-accent` focus rings, wrapping card headers, and `min-width: 0` grid tracks eliminate overflow on `390×844` mobile.

```mermaid
flowchart TD
    Tokens["main.css --cb-* Tokens (Dark & Light)"] --> WflCss["whats-for-lunch.css (Flat, Tokenized, Responsive)"]
    Templates["WFL Templates (No home-kicker)"] --> WflCss
    Scripts["WFL Scripts (Preserved Contracts)"] --> Templates
    WflCss --> Browser["Accessible Dark/Light & Mobile WFL Pages"]
```

#### Impact
- Visual polish only across `/wfl`, `/wfl/top-liked`, `/wfl/favorites`, and `/wfl/restaurants/{id}`.
- Zero API, database, security, or cross-feature stylesheet regressions; `main.css` remains unchanged.

## Assumptions
- Primary theme tokens (`--cb-*`) live in `main.css` and are loaded before `whats-for-lunch.css` on every WFL template.
- Local verification uses an isolated loopback MongoDB `test` database managed by `Start-Candidate.ps1` and `Stop-Candidate.ps1`.
- The `/music` feature group is excluded locally because `-MusicMediaToolsRoot` is unavailable on this host.

## Risks
- Risk: CSS edits break strict regex assertions in `a11y-markup.test.js` or `feature-stylesheets.test.js`. Mitigation: preserve every required selector, `var(--lunch-void-teal)` on `.lunch-vote-summary`, `aria-pressed="true"` background rule, `prefers-reduced-motion` block, and `white-space: normal; overflow-wrap: anywhere` on `.restaurant-vote-value`; run `:website:jsTest`.
- Risk: Copy edits break `wfl-thumbs-contract.test.js` or `whats-for-lunch-copy.test.js`. Mitigation: retain asserted strings including `Top 10 Liked`, `WFL restaurants with the highest member approval.`, and `Member approval influences the draw. Every eligible restaurant stays in the mix.`
- Risk: Light theme contrast degrades when removing dark fallback hex values. Mitigation: verify light and dark screenshots visually in Playwright on `/wfl` and `/wfl/top-liked` after rendering with `main.css` light tokens.

## Definition of Done
- [x] All acceptance criteria pass verification on the committed candidate.
- [x] All 10 non-Music feature groups and Playwright dark, light, and `390×844` checks pass with zero leftover listeners.
- [x] Durable verification report is saved in `.git/builder-evidence/`.
- [x] Independent spec review and combined review return `ready` with zero blockers.
- [x] `preflight_spoke_pr.py` passes and the pull request is opened (not merged).

## Open Questions
- None.

## Implementation Notes
- Initial authority: scaffolded on `2026-12-26` for project `christopherbell-dev` at base commit `ac991340c70fda62b3199dfe6c6b559c8a555922`.
- Scope keeps edits strictly inside owned files: `whatsforlunch.html`, `wfl-list.html`, `restaurant.html`, `whats-for-lunch.css`, `whats-for-lunch.js`, `wfl-list.js`, `lib/wfl-ui.js`, `wfl-ui.test.js`, and `wfl-list.test.js`.
- Prevent recurrence: Playwright mobile overflow assertions and existing CSS/copy contract tests guard against returning shadows, eyebrows, or hardcoded accents.
- Independent combined review (`wfl-minimalist-combined-reviewer`): `ready`, `0` blockers.
- Branch updated with `origin/main` (`f637e47`, PR #1691 Void drafts) to `e3f8b47d2202193b12c7496a88db2a6cd689a0db`; all 16/16 checks re-verified.
- Delivery: PR #1692, verified candidate `e3f8b47d2202193b12c7496a88db2a6cd689a0db`, merge SHA `4c4001cb97ff180db1e689cb7863c03b0f480ad2`, live deployed SHA `4c4001c`.
- Verification report: `.git/builder-evidence/2026-12-26-16-04-christopherbell-dev-what-s-for-lunch-minimalist-copy-layout-and-theme-polish.md`.
- Reviews: Step 2 `rev-wfl-minimalist-spec` (`30e7bed8`) `ready`, `0` blockers; Step 5 `rev-wfl-minimalist-combined` (`f6047043`) and `rev-wfl-minimalist-combined-r2` (`a7ee441c`) `ready`, `0` blockers on `e3f8b47d`.
