# Phase 1: Enforce Builder hub guardrails mechanically

## Project
builder

## Status
complete

## Problem
Builder still relies on prose in AGENTS.md for four hub invariants: no broken links in root docs or skills, alignment between SKILL.md and agents/openai.yaml metadata, no hard-coded machine-specific user home paths in tracked Builder files, and no shell=True or os.system/os.popen calls in production Python helpers. At revision c75939dc30c382f4e3324c7fd1f21354c2d9022f, validate_hub_state.py checks links only under docs/, does not verify folder-name alignment or agents/openai.yaml, does not scan for machine-specific user home paths, and does not flag unsafe shell execution in source_violations.

## Intended Outcome
Running check_hub.py mechanically rejects broken links in root docs and skills, misaligned skill metadata, hard-coded machine-specific user home paths, and unsafe shell execution in Builder Python helpers with exact file, line and repair diagnostics.

## Goals
Enforce link integrity outside docs/ (R-1), enforce skill folder name and agents/openai.yaml alignment (R-2), prohibit hard-coded machine-specific user paths in tracked Builder files (R-3), prohibit subprocess shell=True and os.system/os.popen in production Python (R-4), and document the enforced checks in publish-builder-changes/SKILL.md with full unit test coverage (R-5).

## Non-goals
Spoke repository changes (christopherbell.dev already enforces Checkstyle, Spring Modulith and ArchUnit; x-spam-sieve is not cloned in this checkout), behavioral skill evals (Phase 2), parallel worktree orchestration (Phase 3), Chief of Staff workflows (Phase 4), and delivery telemetry (Phase 5).

## Current Behavior
At revision c75939dc30c382f4e3324c7fd1f21354c2d9022f, validate_hub_state.py validates local links only inside docs/*, validates SKILL.md frontmatter without comparing name to directory name or checking agents/openai.yaml, does not check for hard-coded user paths, and checks source_violations only for assert, mutable defaults and silent broad exception handlers.

## Proposed Behavior
validate_hub_state.py reports exact file, line (where applicable) and repair guidance when: a local Markdown link in AGENTS.md, CLAUDE.md, README.md or .agents/skills/**/(SKILL.md|references/*.md) is broken; a skill folder name differs from SKILL.md frontmatter name or agents/openai.yaml is missing required fields or its $<skill-name> prompt reference; tracked Builder policy, registry, skill Markdown or production Python contains a hard-coded user home path (Windows drive:\Users\..., /Users/..., /home/...); or production Python under .agents/lib or .agents/skills/*/scripts uses shell=True (or non-False shell=...), os.system or os.popen (including direct imports from os). Valid Builder files pass with zero errors or new warnings.

## Current Architecture
```
check_hub.py (check | refresh)
  ├── quality_checks.check_quality(seed)
  ├── update_hub_indexes.py
  └── validate_hub_state.py
        ├── validate_links(docs/*)               [no line number; root docs & skills unchecked]
        ├── validate_schemas(docs/*)
        ├── validate_skill_frontmatter()         [no dir-name match; no agents/openai.yaml check]
        ├── validate_skill_imports()
        │     └── source_violations(ast)         [assert, mutable defaults, silent broad except]
        └── validate_claude_skills_link()
```
No portable-path check runs on tracked Builder files.

## Proposed Architecture
```
check_hub.py (check | refresh)
  ├── quality_checks.check_quality(seed)
  ├── update_hub_indexes.py
  └── validate_hub_state.py
        ├── validate_links(docs/*)               [+ line number and repair guidance]
        ├── validate_doc_and_skill_links()       [NEW: AGENTS.md, CLAUDE.md, README.md, skills/**]
        ├── validate_portable_paths()            [NEW: root docs, spokes.json, skills/**, lib & scripts]
        ├── validate_schemas(docs/*)
        ├── validate_skill_frontmatter()         [+ frontmatter name == directory name]
        ├── validate_skill_metadata()            [NEW: agents/openai.yaml fields & $skill-name boundary]
        ├── validate_skill_imports()
        │     └── source_violations(ast)         [+ shell!=False, os.system, os.popen, from os import]
        └── validate_claude_skills_link()
```

## Design
1. **Link validation (`validate_links`, `validate_doc_and_skill_links`):**
   - Add `first_link_line(markdown, link)` so broken links report `{path}:{line}: broken local link {link}. Update or remove the broken target.`
   - `validate_doc_and_skill_links(root, errors)` runs `validate_links` on `AGENTS.md`, `CLAUDE.md`, `README.md`, `.agents/skills/*/SKILL.md`, and `.agents/skills/*/references/*.md`.
2. **Skill metadata alignment (`validate_skill_frontmatter`, `parse_openai_yaml`, `validate_skill_metadata`):**
   - `validate_skill_frontmatter` verifies `fields["name"] == skill.parent.name`.
   - `parse_openai_yaml` parses section headers (`interface:`, `policy:`) and `key: value` lines using Python stdlib only.
   - `validate_skill_metadata` requires `<skill>/agents/openai.yaml` with non-empty `interface.display_name`, `interface.short_description`, `interface.default_prompt` matching `rf"\${re.escape(skill_name)}(?![a-z0-9-])"`, and `policy.allow_implicit_invocation` equal to `"true"` or `"false"`.
3. **Portable path guard (`validate_portable_paths`):**
   - Scans explicit tracked Builder targets directly under `root` (`AGENTS.md`, `CLAUDE.md`, `README.md`, `spokes.json`, `.agents/skills/*/SKILL.md`, `.agents/skills/*/references/*.md`, `.agents/lib/**/*.py`, `.agents/skills/*/scripts/**/*.py`), never touching `spokes.local.json`.
   - Strips HTTP/HTTPS URLs (`URL_RE`) before matching `WINDOWS_USER_PATH_RE` (case-insensitive drive + Users) or `POSIX_USER_PATH_RE` (case-sensitive `/Users/` or `/home/` so lowercase API paths like `/users/123` do not false-positive).
   - Regex patterns are constructed without embedding literal user paths so `validate_hub_state.py` never trips its own check.
4. **Unsafe shell execution guard (`imported_os_shell_names`, `source_violations`):**
   - Flags any `ast.Call` keyword `shell=...` unless its value is the literal constant `False`.
   - Flags `os.system(...)`, `os.popen(...)`, and direct calls to `system` / `popen` imported via `from os import ...` (including aliases).
5. **Documentation (`publish-builder-changes/SKILL.md`):**
   - Update Hub Check and Local quality checks sections to list the newly enforced checks.

## Requirements
R-1 | Validate local Markdown links in AGENTS.md, CLAUDE.md, README.md and all skill SKILL.md and references/*.md files with line numbers and repair guidance.
R-2 | Validate that each skill's SKILL.md frontmatter name matches its directory name and that its agents/openai.yaml exists with display_name, short_description, default_prompt referencing $<skill-name> at a token boundary, and boolean allow_implicit_invocation.
R-3 | Reject hard-coded machine-specific user home paths (Windows drive:\Users\..., /Users/..., /home/...) in tracked Builder policy, registry, skill Markdown, and production Python under .agents/lib and .agents/skills/*/scripts while ignoring URLs and lowercase API routes.
R-4 | Reject subprocess shell!=False and os.system or os.popen calls (including direct imports from os) in production Python under .agents/lib and .agents/skills/*/scripts via source_violations.
R-5 | Update publish-builder-changes/SKILL.md to document the newly enforced hub checks and deliver the completed change through Builder publication to main.

## Acceptance Criteria
AC-1 | R-1 | validate_doc_and_skill_links reports broken local links with file, line and repair guidance in AGENTS.md, CLAUDE.md, README.md, SKILL.md and skill references, and passes on valid links.
AC-2 | R-2 | validate_skill_frontmatter and validate_skill_metadata report mismatched SKILL.md names, missing agents/openai.yaml, missing required fields, prefix-only $skill-name references, and invalid allow_implicit_invocation values, and pass on aligned metadata.
AC-3 | R-3 | validate_portable_paths reports hard-coded Windows, macOS and Linux user home paths in policy, registry, skill Markdown and production Python with file and line diagnostics, and allows portable paths, URLs containing /users/ or /home/, and lowercase /users/ API paths.
AC-4 | R-4 | source_violations reports shell=True, dynamic shell=flag, os.system, os.popen and direct from-os imports with line numbers and repair guidance, and allows subprocess.run([...]) and subprocess.run([...], shell=False).
AC-5 | R-5 | publish-builder-changes/SKILL.md documents the new mechanical checks, check_hub.py check --root . --seed 42 passes on the repository, and python .agents/run_tests.py passes all existing and new unit tests.

## Constraints
Modify only Builder files in the primary checkout. Preserve existing function signatures (`source_violations`, `validate_skill_imports`, `validate_skill_frontmatter`, `validate_links`) and legacy plan warnings. Keep stdlib-only Python, Chris Street Style, and Simplified Technical English. Publish once to Builder main after verification and independent combined review.

## Design Decisions
Place all four checks in validate_hub_state.py so check_hub.py enforces them automatically in both check and refresh modes. Use a small stdlib YAML line parser instead of adding PyYAML to keep Builder zero-dependency. Scan explicit Builder paths from root rather than shelling out to git ls-files so isolated temp-directory unit tests need no git init and spokes.local.json is never scanned.

## Risks
False positives on legitimate URLs, lowercase API routes, or regex literals inside validate_hub_state.py. Mitigate with explicit URL stripping, case-sensitive POSIX path matching, constructed regex strings, and unit tests plus real-repo check_hub.py verification.

## Verification Strategy
AC-1 | Add unit tests in .agents/tests/test_hub_guardrails.py with broken links in AGENTS.md, CLAUDE.md, README.md, SKILL.md and references/*.md plus valid controls; assert file, line and repair guidance on failure.
AC-2 | Add unit tests in .agents/tests/test_hub_guardrails.py for mismatched directory name, missing openai.yaml, empty fields, prefix-only $skill-name, non-boolean allow_implicit_invocation, and aligned control.
AC-3 | Add unit tests in .agents/tests/test_hub_guardrails.py for Windows, macOS and Linux user paths across policy, registry, skill Markdown and Python scripts, plus URL (/users/, /home/) and lowercase /users/ valid controls.
AC-4 | Add unit tests in .agents/tests/test_quality_checks.py for shell=True, dynamic shell=flag, os.system, os.popen, from-os imports, and safe subprocess.run controls (default and shell=False).
AC-5 | Inspect publish-builder-changes/SKILL.md, run check_hub.py check --root . --seed 42, and run python .agents/run_tests.py.

## Proof Mode
native | Builder hub validation scripts and skill documentation have no standalone runtime server or application process; native unit tests and check_hub.py directly execute the changed validators.

## Regression Protection
Unit tests in .agents/tests/test_hub_guardrails.py and .agents/tests/test_quality_checks.py run under python .agents/run_tests.py, and check_hub.py enforces all four guardrails on every Builder validation and publication.

## Open Questions
None.

## Revision History
Initial authority: user approved upgrading Builder's spec schema first and then delivering Phase 1 mechanical guardrails on 2026-12-20.

## Review
spec-reviewer-phase1-v2 | 4c6714966121f1f185e789ba81b3538c5ae67551f109afb4eb8dcc700eccc384

## Candidate
8ef4d282c1f3cc1c121db86aaaa32173e10ed9f0

## Completion Evidence
AC-1 | PASS | test_doc_and_skill_links_detect_broken_targets_with_line_and_repair in test_hub_guardrails.py verified broken links report file, line (skipping fenced code blocks) and repair guidance across AGENTS.md, CLAUDE.md, README.md, SKILL.md and references, while valid links pass.
AC-2 | PASS | test_skill_frontmatter_and_openai_metadata_enforce_alignment verified folder-name mismatches, missing openai.yaml, empty quoted fields, prefix-only $skill-name references and invalid allow_implicit_invocation values fail, while aligned metadata passes.
AC-3 | PASS | test_portable_paths_rejects_user_homes_and_allows_urls_and_local_overrides verified Windows, macOS and Linux user paths fail across policy, registry, skill Markdown and Python scripts, while URLs, lowercase /users/ paths and spokes.local.json pass.
AC-4 | PASS | test_unsafe_shell_execution_is_flagged_while_list_subprocess_is_allowed in test_quality_checks.py verified shell=True, dynamic shell=flag, os.system, os.popen and direct from-os imports fail with line numbers and repair guidance, while list-argument subprocess calls pass.
AC-5 | PASS | publish-builder-changes/SKILL.md documents all four checks; check_hub.py check --root . --seed 42 passed 128 fragments, 63 states, 630 transitions and 552 document schemas (only docs/specs/index.md awaiting refresh); python .agents/run_tests.py passed 21 of 21 test files (240 tests in 29s).

## Outcome
Enforced four Builder hub guardrails mechanically in validate_hub_state.py (root and skill link validation with line numbers, skill folder and agents/openai.yaml alignment, portable-path enforcement, and unsafe shell execution detection) and updated publish-builder-changes/SKILL.md and unit tests. Combined reviewer combined-reviewer-phase1 found 8ef4d282c1f3cc1c121db86aaaa32173e10ed9f0 ready with zero blockers (non-blocking notes: refine first_link_line fallback, tighten URL_RE on minified lines, and generalize dynamic shell diagnostic wording in a future touch). No application or spoke change.
