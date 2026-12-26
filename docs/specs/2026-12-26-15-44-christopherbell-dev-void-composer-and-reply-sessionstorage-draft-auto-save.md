# Spec: Void composer and reply sessionStorage draft auto-save

- **Status:** `complete`
- **Project:** `christopherbell-dev`
- **Approval:** `void-drafts-spec-reviewer` (`c62de1e2536622f43c364d0138c5e12e8511020abd32d55143728cde9d21a126`)
- **Revision:** `8239bb7e200a9eba6b39d247056630d562000fcb`
- **Last Updated:** `2026-12-26`
- **Source Repo:** `https://github.com/azurras/christopherbell.dev.git`
- **Implementation Plan:** Local working checklist (`C:\Users\Christopher\Developer\christopherbell.dev-worktrees\.scratch\void-drafts\plan.md`)
- **Proof Mode:** `runtime`

## Problem / Motivation
Users in the Void lose unsent post and reply text when they reload a page or navigate away accidentally.

- The `/void` composer in `composer.js` and `home-feed.js` keeps draft text only in memory.
- The `/p/{id}` reply form in `post.js` keeps reply text only in memory.
- No browser draft storage helper exists under `website/src/main/resources/static/js/lib/`.
- Browser storage access must fail silently when private mode or quota limits block `sessionStorage`.

## Goals
- Provide a reusable `sessionStorage` draft helper with safe error handling (`R-1`).
- Add optional `draftKey` support to `initComposer` for restore, save, clear, and failure retention (`R-2`).
- Persist `/void` post drafts under `void:draft:home` (`R-3`).
- Persist `/p/{id}` reply drafts under `void:draft:reply:${postId}` when `postId` is non-empty (`R-4`).
- Prove draft behavior with Node unit tests and isolated local runtime checks (`R-5`).

## Non-Goals
- Do not add Void image or avatar uploads.
- Do not modify Java code, CSS, HTML templates, `index.html`, Canes, WFL, or `docs/specs/`.
- Do not touch `app.js` or increase its static initial byte graph.
- Do not merge the pull request or delete the worker worktree.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Add `website/src/main/resources/static/js/lib/draft-storage.js` exporting `readDraft`, `saveDraft`, and `clearDraft` with `try/catch` guards around `sessionStorage`. Remove the key when draft text is empty or whitespace-only. |
| R-2 | Add optional `draftKey` to `initComposer` in `composer.js`. Restore non-empty saved drafts when the textarea is empty and refresh counter and preview. Save on `input`, clear on successful submit or `reset()`, and keep on failed submit. |
| R-3 | Wire `home-feed.js` to pass `draftKey: 'void:draft:home'` to `initComposer`. |
| R-4 | Wire `post.js` to persist and restore `/p/{id}` reply drafts under `void:draft:reply:${postId}` only when `postId` is non-empty. Clear the draft before reloading after a successful reply, and keep it on failure. |
| R-5 | Add `website/src/test/js/composer-drafts.test.js` covering restore, update, whitespace cleanup, clear on submit or reset, retention on failed submit, and `sessionStorage` errors. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | `draft-storage.js` reads non-empty drafts, ignores empty or whitespace-only values, removes keys on whitespace-only saves, and never throws when `sessionStorage` fails. |
| AC-2 | R-2 | `initComposer` restores empty textareas, updates counter and preview, keeps existing text, and saves on `input`. It clears on submit success or `reset()`, and retains drafts on submit failure. |
| AC-3 | R-3 | On `/void`, typing a draft persists across page reload with an updated character counter, and submitting the post clears the draft across reload. |
| AC-4 | R-4 | On `/p/{id}`, typing a reply draft persists across page reload for that post id only, clears on successful reply, and stays saved on failure. Empty `postId` produces no draft key. |
| AC-5 | R-5 | Node tests (`composer-drafts.test.js`, `app-entry-budget.test.js`, `void-copy-hygiene.test.js`), Gradle checks, and the isolated non-Music runtime feature checks pass on the committed candidate. |

## Verification
Run targeted JS checks, Gradle build verification, isolated candidate runtime checks, and Playwright browser checks against the committed candidate.

| Criterion | Strategy | Status | Observed Evidence |
|---|---|---|---|
| AC-1 | Run `node --test website/src/test/js/composer-drafts.test.js` covering read, save, whitespace removal, clear, and throwing `sessionStorage`. | PASS | `composer-drafts.test.js` passed (19/19 targeted Node tests passed, exit 0 on `8239bb7e`). |
| AC-2 | Run `composer-drafts.test.js` exercising `initComposer` with a fake DOM for restore, non-overwrite, input update, submit clear, reset clear, failed submit retention, and no-key behavior. | PASS | All `initComposer` draft, destroy cleanup, submit failure retention, and throwing-storage cases passed (exit 0 on `8239bb7e`). |
| AC-3 | Run Playwright against the isolated `test` candidate on `/void`: type draft, reload, verify text and counter persist, submit post, reload, verify draft cleared. | PASS | Playwright passed on isolated MongoDB `test` candidate: persist on reload, whitespace cleanup, failed-submit retention, and submit clear. |
| AC-4 | Run unit test for `replyDraftKeyFor` and Playwright on `/p/{id}`: type reply draft, reload, verify draft persists on that post, submit reply, reload, verify cleared. | PASS | `replyDraftKeyFor` unit tests and Playwright `/p/{id}` passed: scoped persist, failed-reply retention, submit clear, and guest sign-in. |
| AC-5 | Run `node --check`, targeted JS tests, `Invoke-Gradle.ps1 :website:check :website:bootBuildInfo :website:bootJar --rerun-tasks`, and all 10 non-Music feature groups (13 cases) via `verify_features.py`. | PASS | Syntax check, 19/19 Node tests, full Gradle check/bootJar (`0`), 10/10 non-Music feature groups (13/13 cases), and Playwright passed. |

## Architecture

### Current Architecture
- `home-feed.js` calls `initComposer` without any draft persistence.
- `post.js` handles `#replyText` and `submitReply` directly without any draft persistence.
- Both pages lose unsent textarea content on page reload.

```mermaid
flowchart TD
    HomeFeed["home-feed.js"] --> Composer["lib/composer.js"]
    Composer --> MemoryOnly["Textarea memory only"]
    PostPage["post.js"] --> ReplyForm["Direct reply handlers"]
    ReplyForm --> ReplyMemory["Textarea memory only"]
```

### New Architecture
- `lib/draft-storage.js` owns guarded `sessionStorage` access for text drafts.
- `lib/composer.js` uses `lib/draft-storage.js` when `draftKey` is supplied.
- `home-feed.js` supplies `void:draft:home`.
- `post.js` uses `lib/draft-storage.js` with `void:draft:reply:${postId}` while keeping logged-out sign-in behavior intact.

```mermaid
flowchart TD
    HomeFeed["home-feed.js"] --> Composer["lib/composer.js"]
    Composer --> DraftStorage["lib/draft-storage.js"]
    PostPage["post.js"] --> DraftStorage
    DraftStorage --> SessionStorage["window.sessionStorage (try/catch)"]
```

#### Impact
- Signed-in users keep unsent Void posts and replies across accidental reloads within the same browser tab.
- Logged-out `/p/{id}` behavior stays unchanged because `post.js` keeps its existing `showReplyComposer` logic.
- `app.js` static import graph size stays unchanged.

## Assumptions
- `sessionStorage` is available in normal browser tabs and can throw in private mode or quota errors.
- Void draft persistence is tab-scoped via `sessionStorage`, not cross-device or server-persisted.
- `/music` is excluded locally because `-MusicMediaToolsRoot` is not available on this host.

## Risks
- Clearing the reply draft after `window.location.reload()` can race navigation; `post.js` clears the draft before triggering reload.
- Restoring whitespace-only values confuses users; `readDraft` and `saveDraft` reject whitespace-only strings and remove the key.
- Calling `initComposer` inside `post.js` would hide `#replyComposer` when logged out; `post.js` uses `draft-storage.js` directly instead.
- Overwriting pre-populated text on init would lose input; `initComposer` and `post.js` restore only when the textarea is empty.

## Definition of Done
- [x] Only the five assigned files are modified or added in the worktree.
- [x] All acceptance criteria pass verification on the committed candidate SHA.
- [x] Playwright verifies `/void` and `/p/{id}` draft persistence and clearing with dark/light desktop and mobile screenshots inspected.
- [x] Isolated candidate stops cleanly with zero leftover listeners.
- [x] Durable verification report is saved under `.git/builder-evidence/`.
- [x] Independent combined review returns `ready` with zero blockers.
- [x] `preflight_spoke_pr.py` passes and the spoke pull request is opened.

## Open Questions
- None.

## Implementation Notes
- Initial authority: staged on `2026-12-26` for `christopherbell-dev` assignment `mgr-void-drafts`.
- Base revision: `ac991340c70fda62b3199dfe6c6b559c8a555922`.
- Independent combined review (`void-drafts-combined-reviewer`): `ready`, `0` blockers.
- Delivery: PR #1691, verified candidate `8239bb7e200a9eba6b39d247056630d562000fcb`, merge SHA `f637e47ffdf07014bc82f2d75e9a34f996194987`, live deployed SHA `f637e47`.
- Verification report: `.git/builder-evidence/2026-12-26-16-03-christopherbell-dev-void-composer-and-reply-sessionstorage-draft-auto-save.md`.
- Reviews: Step 2 `rev-void-drafts-spec` (`09c39f8d`) `ready`, `0` blockers; Step 5 `rev-void-drafts-combined` (`deff9c23`) `ready`, `0` blockers.
