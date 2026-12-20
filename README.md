# Builder

Builder is the AI workflow hub. All work starts here; the repositories it coordinates are spokes.

## The Model

Builder keeps one record for every project, so any agent on any computer can pick up any of them: change specs, historical plans, runtime evidence, dated session memory, shared skills, evals, and helpers. A spoke keeps only its own code and its own build, run, and deployment instructions; its specs, reports, and memory live here, never in the spoke. Builder code goes straight to `main`; spoke code goes through a pull request, required CI, and a pinned merge.

Every record belongs to one project. Valid project slugs are `builder`, each spoke, and each entry under `projects` in [spokes.json](spokes.json). The save helpers and hub validation refuse any other slug.

## Start on Any Computer

1. Clone Builder anywhere. On Windows, enable Developer Mode and run `git config --global core.symlinks true` so `.claude/skills` checks out as a real symlink to `.agents/skills`.
2. List spokes and clone any that are missing (by default they go beside the Builder folder):

   ```bash
   python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py list
   python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py clone --spoke christopherbell-dev
   ```

3. Override spoke paths with `BUILDER_SPOKES_ROOT` or an ignored `spokes.local.json`.
4. Open Builder in Claude Code, Codex, Cursor, or Antigravity. Use `python3` where `python` is unavailable.

| Spoke | Repository |
|---|---|
| `christopherbell-dev` | [azurras/christopherbell.dev](https://github.com/azurras/christopherbell.dev) |
| `x-spam-sieve` | [azurras/x-spam-sieve](https://github.com/azurras/x-spam-sieve) |

Register a new spoke in [spokes.json](spokes.json) with `manage_spoke_repositories.py register --spoke <slug> --name <name> --repository <url> --description <text>`.

## Agents

[AGENTS.md](AGENTS.md) is the single shared policy file read directly by Claude Code, Codex, Cursor, ChatGPT, and Antigravity. Skills live in one folder, `.agents/skills`. `.claude/skills` is a symlink to it, so Claude Code and other agents read the same files; `check_hub.py` enforces both the symlink and the absence of redundant `CLAUDE.md` wrappers.

## Day-to-Day Commands

- **Validate everything locally:** `python .agents/check_all.py --seed 42`
- **Scaffold a new Spec v2 draft:** `python .agents/skills/write-implementation-plan/scripts/new_spec.py --project <slug> --title "<title>" --mode native --reason "<reason>"`
- **Chief of Staff daily digest:** `python .agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py --root .`
- **Delivery telemetry report:** `python .agents/skills/chief-of-staff/scripts/report_delivery_telemetry.py --root .`
- **Provision a parallel spoke worker:** `python .agents/skills/deliver-change/scripts/manage_spoke_repositories.py create-worktree --spoke <slug> --worker <worker-slug>`
- **Show skill prompts:** `python .agents/evals/run_evals.py list --prompts`
- **Grade responses:** `python .agents/check_all.py --responses responses.json`

The standard check runs grader controls without calling a model. Capture answers separately in a local JSON object that maps every case ID to one string. For action prompts return only the selected names in order, separated by spaces. Read the prompt options again after a catalog update. Version 2 replaces eight free-text answers with decision sequences.

The grader checks selected actions, omissions and order. It never executes submitted text. A pattern screen still needs semantic review. Use `python .agents/evals/run_evals.py blind-ab --case EVAL-09 --a first.txt --b second.txt` to prepare a blind comparison. A passing simulation cannot establish that a worker ran a real candidate.

## Documents

| Documents | Contents |
|---|---|
| [Change specs](docs/specs/index.md) | Authoritative Spec v2 contracts and verification evidence, in `YYYY-MM-DD-HH-MM-project-title.md` files |
| [Implementation plans](docs/implementation-plans/index.md) | Historical implementation plans |
| [Test reports](docs/test-reports/index.md) | Requested durable runtime test reports |
| [Session memory](docs/session-memory/index.md) | Work and cross-change discoveries in one `YYYY-MM-DD.md` file per date |

## Shared Skills

| Skill | Role |
|---|---|
| [chief-of-staff](.agents/skills/chief-of-staff/SKILL.md) | Read-only macro triage, daily digests, delivery telemetry, and Manager/Worker dispatch |
| [deliver-change (dev loop)](.agents/skills/deliver-change/SKILL.md) | Six-step delivery from spec through verification, combined independent review, and publication |
| [write-implementation-plan](.agents/skills/write-implementation-plan/SKILL.md) | Author and review Spec v2 contracts (`new_spec.py`) and local working plans |
| [write-simplified-technical-english](.agents/skills/write-simplified-technical-english/SKILL.md) | Write clear technical prose with checked-in offline STE rules |
| [save-session-memory](.agents/skills/save-session-memory/SKILL.md) | Dated cross-change discoveries |
| [write-test-report](.agents/skills/write-test-report/SKILL.md) | Save or validate runtime evidence |
| [verify-local-app](.agents/skills/verify-local-app/SKILL.md) | Local candidate execution, feature maps, and authorized deployment |
| [write-chris-street-style-code](.agents/skills/write-chris-street-style-code/SKILL.md) | Implementation standards and read-only code review |
| [review-code-quality](.agents/skills/review-code-quality/SKILL.md) | Maintainability and simplicity review |
| [review-pull-request](.agents/skills/review-pull-request/SKILL.md) | Revision-pinned PR diff and evidence review |
| [publish-builder-changes](.agents/skills/publish-builder-changes/SKILL.md) | Hub validation, index refresh, and selected-file publication to `main` |
| [publish-spoke-changes](.agents/skills/publish-spoke-changes/SKILL.md) | Spoke branch, preflight, PR, required CI, pinned merge, and readback |

The completed historical consolidation has a [read-only audit](.agents/skills/save-session-memory/references/migration-audit.md); archived instructions are not current policy.
