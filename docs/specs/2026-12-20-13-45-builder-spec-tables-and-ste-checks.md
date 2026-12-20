# Enforce Markdown tables and Simplified Technical English in change specs

## Project
builder

## Status
complete

## Problem
Builder change specs currently forbid Markdown table headers and outer pipes in Requirements, Acceptance Criteria, Verification Strategy, and Completion Evidence. Markdown viewers collapse those plain pipe lines into unreadable single paragraphs. In addition, Simplified Technical English is only a prose instruction, so long sentences and vague words pass validation.

## Intended Outcome
Every new Builder change spec renders with clean Markdown tables and passes mechanical Simplified Technical English checks. Offline agents also have a local Simplified Technical English reference inside the repository.

## Goals
Require GitHub Flavored Markdown tables for tabular spec sections (R-1). Enforce mechanical Simplified Technical English checks on new specs (R-2). Keep the four completed legacy specs valid without rewriting history (R-3). Add an offline Simplified Technical English reference and update spec documentation and tests (R-4).

## Non-goals
Rewriting the four completed specs already in docs/specs/. Implementing a full ASD-STE100 dictionary parser. Changing spoke repositories or starting Phase 2 skill evals.

## Current Behavior
At revision cf7756562d244cf949f9706954672740d27d7379, change_spec.py parses Requirements, Acceptance Criteria, Verification Strategy, and Completion Evidence as plain pipe-delimited lines without headers or outer pipes. It runs no Simplified Technical English checks. The write-simplified-technical-english skill depends on fetching upstream GitHub files.

## Proposed Behavior
For every new spec, `change_spec.py` requires GitHub Flavored Markdown tables in Requirements, Acceptance Criteria, Verification Strategy, and Completion Evidence. Each table must include a header row, a separator row, and outer-piped data rows. Validation also rejects prose sentences longer than 25 words and banned vague words outside code blocks and URLs. The four existing completed specs validate through a closed legacy allowlist.

## Current Architecture
```
write-implementation-plan/SKILL.md  (mandates plain pipe lines; prose-only STE note)
write-simplified-technical-english/SKILL.md  (fetches GitHub URL; no local checklist)
        |
        v
.agents/lib/change_spec.py
  - rows_of() -> splits bare lines on "|"; rejects GFM headers and outer pipes
  - validate_spec() -> checks headings, IDs, Review fingerprint; no STE check
        ^
        |
check_spec.py / validate_hub_state.py / spec_fixture.py
```

## Proposed Architecture
```
write-implementation-plan/SKILL.md  (mandates GFM tables and mechanical STE rules)
write-simplified-technical-english/
  ├── SKILL.md                      (uses local checklist when upstream is unavailable)
  └── references/ste-rules.md       (NEW: checked-in offline STE rules)
        |
        v
.agents/lib/change_spec.py
  - LEGACY_ROW_SPEC_NAMES           (closed 4-file set for completed pre-table specs)
  - rows_of(..., allow_legacy_rows) -> enforces GFM table syntax on all new specs
  - validate_ste_prose()            -> enforces <= 25 words/sentence and bans vague words
  - validate_spec()                 -> runs GFM table and STE checks on new specs
        ^
        |
check_spec.py / validate_hub_state.py / spec_fixture.py (updated to GFM tables)
```

## Design
1. **GFM table parser in `change_spec.py` (`rows_of`):**
   - For new specs, require a header row (`| ... |`) and a separator row (`|---|---|` matching `:?-{3,}:?` per column).
   - Require one or more outer-piped data rows with the exact column count.
   - Reject bare pipe lines, missing headers, missing separators, pending cells, or duplicate IDs.
   - Allow legacy bare pipe rows only when `path.name in LEGACY_ROW_SPEC_NAMES` (the four completed specs from 2026-12-20) and `Status == "complete"`.
2. **Mechanical STE validator in `change_spec.py` (`validate_ste_prose`):**
   - Inspect prose sections and table text cells outside fenced code blocks, inline code spans, and URLs.
   - Split text into sentences and reject any sentence with more than 25 words.
   - Reject banned vague words (whole-word, case-insensitive): `should`, `might`, `could`, `etc.`, `utilize`, `utilizes`, `utilized`, `utilizing`, `leverage`, `leverages`, `leveraged`, `leveraging`, `simply`, `just`, `obviously`, `basically`, `various`, `several`.
   - Skip `validate_ste_prose` only for completed specs in `LEGACY_ROW_SPEC_NAMES`.
3. **Offline STE reference:**
   - Create `.agents/skills/write-simplified-technical-english/references/ste-rules.md` with concise writing rules and a review checklist.
   - Update `write-simplified-technical-english/SKILL.md` to reference `references/ste-rules.md` when the upstream URL is unavailable.
4. **Docs and test fixtures:**
   - Update `write-implementation-plan/SKILL.md` to specify GFM tables and mechanical STE checks.
   - Update `spec_fixture.py` to generate valid GFM tables and STE-compliant prose.
   - Expand `test_change_spec.py` to test GFM table enforcement, STE length and word checks, and legacy allowlist boundaries.

## Requirements
| ID | Requirement |
|---|---|
| R-1 | Require GitHub Flavored Markdown tables in Requirements, Acceptance Criteria, Verification Strategy, and Completion Evidence for all new specs. |
| R-2 | Enforce mechanical Simplified Technical English checks (sentence length limit and banned vague words) on all new specs. |
| R-3 | Preserve validation for the four existing completed specs in docs/specs/ through a closed legacy allowlist. |
| R-4 | Add an offline Simplified Technical English reference, update spec docs and fixtures, and verify all tests pass before publication to main. |

## Acceptance Criteria
| ID | Requirement | Acceptance Criterion |
|---|---|---|
| AC-1 | R-1 | validate_spec accepts GFM tables with headers, separators, and outer pipes, and rejects bare pipe lines or malformed tables on new specs. |
| AC-2 | R-2 | validate_spec rejects prose sentences longer than 25 words and banned vague words outside code or URLs, and accepts concise STE prose. |
| AC-3 | R-3 | validate_spec and check_spec.py accept all four completed specs in docs/specs/, and reject legacy bare rows on any non-legacy spec. |
| AC-4 | R-4 | `ste-rules.md` exists, `write-implementation-plan/SKILL.md` documents GFM tables and STE checks, `check_hub.py` passes, and `run_tests.py` passes all tests. |

## Constraints
Modify only Builder files in the primary checkout. Preserve existing function signatures (`validate_spec(text, path=None)`, `contract_id(text, path=None)`). Keep stdlib-only Python and Chris Street Style. Do not alter the four completed legacy specs.

## Design Decisions
Use a closed `LEGACY_ROW_SPEC_NAMES` allowlist so completed history stays intact without weakening table or STE enforcement on future specs. Strip fenced code blocks, inline code, and URLs before STE checks so technical identifiers and commands do not trigger false positives.

## Risks
Sentence splitting on abbreviations or version numbers (such as `check_spec.py` or `0.1`) can miscount words. Mitigate by splitting only on sentence-ending punctuation followed by whitespace or end-of-line, and stripping inline code spans first.

## Verification Strategy
| Criterion | Verification Strategy |
|---|---|
| AC-1 | Add unit tests in test_change_spec.py for valid GFM tables, bare pipe lines, missing header or separator rows, and wrong column counts. |
| AC-2 | Add unit tests in test_change_spec.py for a 26-word sentence, banned words (such as `should` and `utilize`), code-span exemptions, and a valid STE control. |
| AC-3 | Run check_spec.py on all four completed specs in docs/specs/ and add unit tests rejecting bare rows on non-legacy specs. |
| AC-4 | Inspect ste-rules.md and SKILL.md files, run check_hub.py check --root . --seed 42, and run python .agents/run_tests.py. |

## Proof Mode
native | Builder spec validators, fixtures, and skill documents have no standalone server or runtime process; native tests and CLI checks execute the changed code directly.

## Regression Protection
Unit tests in .agents/tests/test_change_spec.py verify GFM table parsing, STE sentence length and word checks, and legacy allowlist boundaries under python .agents/run_tests.py.

## Open Questions
None.

## Revision History
Initial authority: user requested readable Markdown tables for Requirements, Acceptance Criteria, and Verification Strategy and enforced Simplified Technical English for specs on 2026-12-20.

## Review
spec-reviewer-tables-ste | 8ea2c5ce9af994f3e0fadbc13c1c0ac652589405161fdf319899a0070b16bc81

## Candidate
5a055e59e9c063f2c77281f034faf1546e9bc805

## Completion Evidence
| Criterion | Status | Observed Evidence |
|---|---|---|
| AC-1 | PASS | `test_gfm_tables_are_required_for_new_specs` verified valid GFM tables pass while bare pipe lines, missing separators, and wrong column counts fail. |
| AC-2 | PASS | `test_ste_prose_enforces_sentence_length_and_banned_terms_outside_code` verified 26-word sentences and banned words fail while code spans, URLs, and STE prose pass. |
| AC-3 | PASS | `check_spec.py` passed all four completed specs in `docs/specs/`; `test_legacy_row_allowlist_covers_only_completed_legacy_specs` verified non-legacy bare rows fail. |
| AC-4 | PASS | `ste-rules.md` and `SKILL.md` updates pass `check_hub.py --seed 42` (553 schemas); `run_tests.py` passed 21 of 21 files (243 tests in 33s). |

## Outcome
Builder now requires GitHub Flavored Markdown tables and mechanical Simplified Technical English checks on all new change specs. Added `ste-rules.md` for offline writing and updated skill docs and fixtures. Combined reviewer `combined-reviewer-tables-ste` found `5a055e59e9c063f2c77281f034faf1546e9bc805` ready with zero blockers. Non-blocking notes: test space-separated words in inline code and non-separator second rows in a future touch. No application or spoke change.
