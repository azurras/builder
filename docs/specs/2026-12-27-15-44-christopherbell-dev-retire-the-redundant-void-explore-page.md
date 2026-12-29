# Spec: Retire the redundant Void Explore page

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `explore-plan-review` (`163a3062e2c7771e97b186a6f9b8d17a0606a4970b70970af26102d57b2518c9`)
- **Revision:** `23ed97144edec3136e2eeb56191eb56bbac0f48e`
- **Last Updated:** `2026-12-28`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`scratch/retire-void-explore/plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Void now offers inline search, active topics and people suggestions. A second discovery page adds an unnecessary choice.

- Navigation, the command palette, topic links and the sitemap still promote Explore.
- Visitors can have old bookmarks for the duplicate page.

## Goals
- Use Void as the single discovery destination (R-1).
- Keep old links usable without retaining a second page (R-2).
- Preserve topic navigation and discovery on the feed (R-3).

## Non-Goals
- Do not change public discovery APIs, authentication, data or unrelated pages.
- Keep the Survive Explore action and existing homepage descriptions.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Remove the Explore template, exclusive styles and script logic, menu entries, command and sitemap entry. |
| R-2 | Redirect public requests for `/void/explore` permanently to `/void`. Retain the first `q` value only when nonblank. Drop other parameters. |
| R-3 | Return from topics to Void and highlight Void on topics. Preserve the feed, its inline search, topics and people discovery. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | Neither guest nor signed-in navigation offers Explore. The keyboard palette and sitemap omit it. No dedicated page or page-only assets remain. |
| AC-2 | R-2 | Old bookmarks receive a 308 to the feed. Encoded searches round-trip safely. Blank queries and unrelated parameters cannot change the destination. |
| AC-3 | R-3 | A topic links back to the active Void destination. Feed search and topic posts work on desktop and mobile. Discovery and posting remain available. |

## Verification
Check the committed candidate with native tests and a disposable test runtime. Compare old links with direct feed visits.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Inspect references and test both menu states, palette and sitemap. Check browser navigation at desktop and phone widths. | PASS | Chrome confirmed guest and admin menus and the palette omit Explore at 390 and 1440 pixels. The sitemap retained Void only. |
| AC-2 | Test public redirects, repeated and encoded queries, empty input and unrelated parameters. Follow a search link in the browser. | PASS | Chrome and controller tests confirmed 308 responses, no-store, query encoding and duplicate handling. A Unicode search reached the feed. |
| AC-3 | Run topic, feed and accessibility checks. Exercise search, posting, topic links and the return path in the browser. | PASS | Chrome showed topic posts, search, people and return links on both widths. Posting and a simulated second-page retry passed. |

## Architecture

### Current Architecture
- The controller renders separate discovery and feed pages. Topic and Explore pages share client code.

```mermaid
flowchart TD
    Links --> Explore
    Explore --> Discovery
    Feed --> Discovery
    Topic --> Explore
```

### New Architecture
- The controller redirects old links. The topic page retains its post loader. The feed owns discovery.

```mermaid
flowchart TD
    Bookmark --> Redirect
    Redirect --> Feed
    Topic --> Feed
    Feed --> Discovery
```

#### Impact
- Existing links need one redirect. No stored data changes.

## Assumptions
- The owner means the standalone Void Explore page. The feed already supports the search parameter.

## Risks
- Query delimiters can corrupt redirects. Encode the first search value as a single parameter.
- Shared styles and scripts support topics. Verify that topic pages still load posts and navigate correctly.

## Definition of Done
- [x] All criteria pass on one verified commit.
- [x] An independent reviewer accepts the implementation and evidence with zero blockers.
- [x] Confirm the merge and automatic deployment.

## Open Questions
- None.

## Implementation Notes
- The previous Explore form searched in memory. Retain optional search links for compatibility with the feed.
- The independent reviewer approved the plan with zero blockers. The refresh to `684ba5f1` preserved the agreement.
- Four tests failed before the change. The final candidate passed 451 JavaScript tests, 79 Java tests and six workflow tests.
- The replay driver rejected a long case label. A later posting check ran before composer initialization. The revised check waits for the active filter.
- Six browser checks passed in 21170 ms with seeds 194 and 327. Two isolated runtimes released four ports.
- Topic paging retained the first post after a simulated 503. Retry reused the cursor and cleared the error.
- Stream disconnects during navigation generated server log entries. The feed returned to Live in both themes.
- Rapid navigation exhausted the five stream slots during the first palette test. The test profile disables scheduled cleanup.
- An isolated replay on the same build retained all limits. Three stream requests returned 200.
- Independent reviewer combined accepted the integrated candidate with zero blockers.
- PR #1708 (`https://github.com/azurras/christopherbell.dev/pull/1708`) passed CI and merged verified head `23ed97144edec3136e2eeb56191eb56bbac0f48e` as `808a0c8e581294f6339e5cae604972fa6fb46cee`.
- Production readback confirmed revision `808a0c8`. Reviewers `explore-impl-review` and `8c49bd11-b100-4ede-9ec2-eca98c6eb279` returned `ready` with zero blockers.
