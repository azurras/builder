#!/usr/bin/env python3
"""Validate Builder hub state conventions."""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import tempfile
from pathlib import Path
import re
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from change_spec import validate_spec
from skill_evals import EVAL_CASES_RELATIVE, validate_eval_catalog
from artifact_quality import mask_fenced_code, project_of, validate_implementation_plan_text, validate_test_report_text
from project_memory import PROJECT_LINE_RE
from builder_hub import list_markdown, markdown_links, parse_dated_file, read_text
from spoke_registry import REGISTRY_FILE, ProjectStatus, project_statuses_of


# Historical pre-schema plans remain warnings; all other plans must validate.
LEGACY_PLAN_NAMES = frozenset({
    '2026-07-08-complete-christopherbell-dev-issues-1105-1109.md',
    '2026-07-09-issue-1090-production-jwt-secret-fallback.md',
    '2026-07-09-issue-1091-trusted-client-ip-resolution.md',
    '2026-07-09-issue-1092-request-body-size-enforcement.md',
    '2026-07-09-issue-1093-password-reset-token-logging.md',
    '2026-07-09-issue-1094-generic-controller-exception-fallback.md',
    '2026-07-09-issue-1095-endpoint-aware-rate-limits.md',
    '2026-07-09-issue-1096-bean-validation-request-dto.md',
})


ARTIFACT_DIRS = ("docs/specs", "docs/session-memory", "docs/implementation-plans", "docs/test-reports")
INDEX_FILES = tuple(f"{directory}/index.md" for directory in ARTIFACT_DIRS)
SPECIAL_DOC_NAMES = {"index.md"}


URL_RE = re.compile(r"https?://[^\s'\"`<>)]+")
WINDOWS_USER_PATH_RE = re.compile(
    r"(?i)(?:^|[^A-Za-z0-9_])[A-Za-z]:[\\/]+" + "Users" + r"[\\/]+[^\s'\"`<>]+"
)
POSIX_USER_PATH_RE = re.compile(
    r"(?:^|[^A-Za-z0-9_.:/-])(?:/" + "Users" + r"/|/" + "home" + r"/)[^\s'\"`<>]+"
)
ROOT_DOC_FILES = ("AGENTS.md", "README.md")
REQUIRED_OPENAI_INTERFACE_FIELDS = ("display_name", "short_description", "default_prompt")


def absolute_imports(tree: ast.Module):
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name.split(".")[0], alias.lineno
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.module.split(".")[0], node.lineno


def catches_broadly(exception: ast.expr | None) -> bool:
    if exception is None:
        return True
    if isinstance(exception, ast.Tuple):
        return any(catches_broadly(item) for item in exception.elts)
    broad = {"Exception", "BaseException"}
    if isinstance(exception, ast.Attribute) and isinstance(exception.value, ast.Name):
        return exception.value.id == "builtins" and exception.attr in broad
    return isinstance(exception, ast.Name) and exception.id in broad


def silently_discards(statement: ast.stmt) -> bool:
    if isinstance(statement, ast.Return):
        return statement.value is None or isinstance(statement.value, ast.Constant)
    if isinstance(statement, ast.Expr):
        return isinstance(statement.value, ast.Constant)
    return isinstance(statement, (ast.Pass, ast.Break, ast.Continue))


def imported_os_shell_names(tree: ast.Module) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module == "os":
            for alias in node.names:
                if alias.name in {"system", "popen"}:
                    names.add(alias.asname or alias.name)
    return names


def source_violations(tree: ast.Module):
    os_shell_names = imported_os_shell_names(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            yield node.lineno, "assert disappears under -O. Raise an explicit error for the failed condition."
        elif isinstance(node, ast.arguments):
            for default in (*node.defaults, *node.kw_defaults):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    yield default.lineno, "mutable default. Construct a fresh collection inside the function."
        elif isinstance(node, ast.ExceptHandler) and catches_broadly(node.type):
            if all(silently_discards(line) for line in node.body):
                yield node.lineno, "discarded exception. Catch the expected error and preserve its cause."
        elif isinstance(node, ast.Call):
            for keyword in node.keywords:
                if keyword.arg == "shell" and not (
                    isinstance(keyword.value, ast.Constant) and keyword.value.value is False
                ):
                    yield (
                        keyword.lineno,
                        "unsafe shell execution (shell=True). Pass an explicit argument list without a shell.",
                    )
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr in {"system", "popen"}
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "os"
            ):
                yield (
                    node.lineno,
                    f"unsafe os.{node.func.attr} call. Use subprocess.run with an explicit argument list.",
                )
            elif isinstance(node.func, ast.Name) and node.func.id in os_shell_names:
                yield (
                    node.lineno,
                    f"unsafe os shell call {node.func.id}. Use subprocess.run with an explicit argument list.",
                )


def validate_skill_imports(root: Path, errors: list[str]) -> None:
    agents = root / ".agents"
    skills = agents / "skills"
    scripts = sorted(skills.glob("*/scripts/**/*.py"))
    owners: dict[str, set[str]] = {}
    for script in scripts:
        skill = script.relative_to(skills).parts[0]
        owners.setdefault(script.stem, set()).add(skill)

    for path in [*scripts, *sorted((agents / "lib").rglob("*.py"))]:
        owner = path.relative_to(skills).parts[0] if path.is_relative_to(skills) else None
        try:
            tree = ast.parse(path.read_bytes(), filename=str(path))
        except SyntaxError as error:
            errors.append(f"{path}:{error.lineno}: cannot inspect imports: {error.msg}")
            continue
        for line, repair in source_violations(tree):
            errors.append(f"{path}:{line}: {repair}")
        for module, line in absolute_imports(tree):
            if module in owners and owner not in owners[module]:
                errors.append(
                    f"{path}:{line}: import of skill script {module}. Move shared code to .agents/lib "
                    "or rename the script if its name conflicts with a package."
                )


def validate_skill_frontmatter(root: Path, errors: list[str]) -> None:
    for skill in sorted((root / ".agents" / "skills").glob("*/SKILL.md")):
        content = read_text(skill)
        match = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if not match:
            errors.append(f"{skill}: missing valid frontmatter")
            continue
        fields: dict[str, str] = {}
        for line in match.group(1).splitlines():
            if ":" not in line:
                errors.append(f"{skill}: invalid frontmatter line {line!r}")
                continue
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
        if set(fields) != {"name", "description"}:
            errors.append(f"{skill}: frontmatter must contain only name and description")
        skill_name = fields.get("name", "")
        if not re.match(r"^[a-z0-9-]+$", skill_name):
            errors.append(f"{skill}: invalid skill name")
        elif skill_name != skill.parent.name:
            errors.append(
                f"{skill}: frontmatter name {skill_name!r} does not match directory name {skill.parent.name!r}. "
                "Align the skill folder name and SKILL.md frontmatter name."
            )
        if not fields.get("description"):
            errors.append(f"{skill}: missing description")


def parse_openai_yaml(text: str, path: Path, errors: list[str]) -> dict[str, dict[str, str]]:
    sections: dict[str, dict[str, str]] = {}
    current_section: str | None = None
    for line_number, raw_line in enumerate(text.splitlines(), 1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not raw_line.startswith((" ", "\t")):
            if not stripped.endswith(":"):
                errors.append(f"{path}:{line_number}: expected YAML section header, got {raw_line!r}.")
                current_section = None
                continue
            current_section = stripped[:-1].strip()
            sections.setdefault(current_section, {})
            continue
        if current_section is None or ":" not in stripped:
            errors.append(f"{path}:{line_number}: invalid metadata entry {raw_line!r}.")
            continue
        key, raw_value = stripped.split(":", 1)
        value = raw_value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        sections[current_section][key.strip()] = value
    return sections


def validate_skill_metadata(root: Path, errors: list[str]) -> None:
    """Every skill must pair SKILL.md with aligned agents/openai.yaml metadata."""
    for skill in sorted((root / ".agents" / "skills").glob("*/SKILL.md")):
        skill_name = skill.parent.name
        metadata_path = skill.parent / "agents" / "openai.yaml"
        if not metadata_path.is_file():
            errors.append(
                f"{metadata_path}: missing skill metadata. Add agents/openai.yaml for {skill_name}."
            )
            continue
        sections = parse_openai_yaml(read_text(metadata_path), metadata_path, errors)
        interface = sections.get("interface", {})
        for field in REQUIRED_OPENAI_INTERFACE_FIELDS:
            if not interface.get(field, "").strip():
                errors.append(
                    f"{metadata_path}: missing non-empty interface.{field}. Populate it for {skill_name}."
                )
        default_prompt = interface.get("default_prompt", "")
        if default_prompt and not re.search(rf"\${re.escape(skill_name)}(?![a-z0-9-])", default_prompt):
            errors.append(
                f"{metadata_path}: interface.default_prompt must reference ${skill_name}. "
                f"Include ${skill_name} in default_prompt."
            )
        policy = sections.get("policy", {})
        if policy.get("allow_implicit_invocation") not in {"true", "false"}:
            errors.append(
                f"{metadata_path}: policy.allow_implicit_invocation must be true or false."
            )


def validate_eval_suite(root: Path, errors: list[str]) -> None:
    """Validate .agents/evals/cases.json when the eval directory or catalog is present."""
    evals_dir = root / EVAL_CASES_RELATIVE.parent
    catalog = root / EVAL_CASES_RELATIVE
    if not evals_dir.is_dir() and not catalog.is_file():
        return
    _, catalog_errors = validate_eval_catalog(root, catalog)
    errors.extend(catalog_errors)


def validate_single_root_policy(root: Path, errors: list[str]) -> None:
    """Every major agent reads AGENTS.md directly; forbid redundant CLAUDE.md wrappers."""
    claude_md = root / "CLAUDE.md"
    if claude_md.exists() or claude_md.is_symlink():
        errors.append(
            f"{claude_md}: redundant root instruction file. Remove CLAUDE.md and keep shared instructions in AGENTS.md."
        )


def validate_claude_skills_link(root: Path, errors: list[str]) -> None:
    """Claude Code reads .claude/skills; it must be a link to the one canonical .agents/skills folder."""
    canonical = root / ".agents" / "skills"
    claude_skills = root / ".claude" / "skills"
    if not canonical.is_dir():
        return
    if not claude_skills.is_symlink() or claude_skills.resolve() != canonical.resolve():
        errors.append(
            f"{claude_skills}: must be a symlink to ../.agents/skills so Claude Code and Codex share one skills folder. "
            "On Windows, enable Developer Mode, run `git config --global core.symlinks true`, then "
            "`git checkout -- .claude/skills` (or re-clone)."
        )


def first_link_line(markdown: str, link: str) -> int:
    masked = mask_fenced_code(markdown)
    lines = masked.splitlines()
    for line_number, line in enumerate(lines, 1):
        if f"({link})" in line:
            return line_number
    for line_number, line in enumerate(lines, 1):
        if link in line:
            return line_number
    return 1


def validate_links(path: Path, root: Path, errors: list[str]) -> None:
    content = read_text(path)
    for link in markdown_links(content):
        if "://" in link or link.startswith("#") or link.startswith("mailto:"):
            continue
        target = (path.parent / link.split("#", 1)[0]).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            continue
        if not target.exists():
            line_number = first_link_line(content, link)
            errors.append(
                f"{path}:{line_number}: broken local link {link}. Update or remove the broken target."
            )


def validate_doc_and_skill_links(root: Path, errors: list[str]) -> None:
    """Check local Markdown links in root docs and skill entrypoints/references."""
    candidates = [root / name for name in ROOT_DOC_FILES]
    candidates.extend(sorted((root / ".agents" / "skills").glob("*/SKILL.md")))
    candidates.extend(sorted((root / ".agents" / "skills").glob("*/references/*.md")))
    for path in candidates:
        if path.is_file():
            validate_links(path, root, errors)


def validate_portable_paths(root: Path, errors: list[str]) -> None:
    """Reject hard-coded machine-specific user home paths in tracked Builder files."""
    candidates = [root / name for name in (*ROOT_DOC_FILES, REGISTRY_FILE)]
    candidates.extend(sorted((root / ".agents" / "skills").glob("*/SKILL.md")))
    candidates.extend(sorted((root / ".agents" / "skills").glob("*/references/*.md")))
    candidates.extend(sorted((root / ".agents" / "lib").rglob("*.py")))
    candidates.extend(sorted((root / ".agents" / "skills").glob("*/scripts/**/*.py")))
    for path in candidates:
        if not path.is_file():
            continue
        for line_number, raw_line in enumerate(read_text(path).splitlines(), 1):
            scrubbed = URL_RE.sub("", raw_line)
            match = WINDOWS_USER_PATH_RE.search(scrubbed) or POSIX_USER_PATH_RE.search(scrubbed)
            if match:
                errors.append(
                    f"{path}:{line_number}: hard-coded machine-specific path {match.group(0).strip()!r}. "
                    "Resolve paths from the Builder root, Git, spokes.json or spokes.local.json."
                )


def validate_memory_day(path: Path, project_statuses: dict[str, ProjectStatus] | None, errors: list[str]) -> None:
    """A memory file is named for its date alone, and every entry's Project line names a registered project."""
    if not is_iso_date(path.stem):
        errors.append(f"{path}: memory filename must use YYYY-MM-DD.md")
        return
    if project_statuses is None:
        return
    for project in sorted({match.group("project") for match in PROJECT_LINE_RE.finditer(read_text(path))}):
        if project not in project_statuses:
            errors.append(f"{path}: memory project {project!r} is not builder, "
                          f"a registered spoke or a project in {REGISTRY_FILE}")


def is_iso_date(text: str) -> bool:
    try:
        return dt.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def validate_record_project(path: Path, project: str | None, project_statuses: dict[str, ProjectStatus],
                            errors: list[str]) -> None:
    """A labeled plan or report names a registered project, and its filename carries that project."""
    if project is None:
        return
    if project not in project_statuses:
        errors.append(f"{path}: Project {project!r} is not builder, a registered spoke or a project in {REGISTRY_FILE}")
    dated_file = parse_dated_file(path)
    if dated_file is None:
        return
    if dated_file.slug != project and not dated_file.slug.startswith(f"{project}-"):
        errors.append(f"{path}: filename must start with YYYY-MM-DD-HH-MM-{project}- to match its Project section")


def successful_checks(cache: Path) -> dict[str, str]:
    try:
        checks = json.loads(cache.read_text(encoding="utf-8"))
        return checks if isinstance(checks, dict) else {}
    except (OSError, ValueError):
        return {}


def save_checks(cache: Path, checks: dict[str, str]) -> None:
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=cache.parent, delete=False) as output:
            json.dump(checks, output)
        Path(output.name).replace(cache)
    except OSError as error:
        print(f"Could not cache schema results: {error}", file=sys.stderr)


def validate_schemas(root: Path, previous: dict[str, str], projects: dict[str, ProjectStatus] | None,
                     errors: list[str], warnings: list[str]) -> dict[str, str]:
    rules = hashlib.sha256(sys.version.encode())
    for source in [Path(__file__), *sorted(LIB.glob("*.py"))]:
        rules.update(source.read_bytes())
    current = {}
    reused = 0
    for directory, validate in (("docs/specs", validate_spec),
                                ("docs/implementation-plans", validate_implementation_plan_text),
                                ("docs/test-reports", validate_test_report_text)):
        for path in list_markdown(root, directory):
            if path.name == "index.md":
                continue
            content = read_text(path)
            if projects is not None:
                validate_record_project(path, project_of(content), projects, errors)
            if (directory == "docs/implementation-plans" and path.name in LEGACY_PLAN_NAMES
                    and "#### Code Edit" not in content and "## Plan Format" not in content):
                warnings.append(f"{path}: historical implementation plan predates the quality schema")
                continue
            key = path.relative_to(root).as_posix()
            digest = rules.copy()
            digest.update(content.encode("utf-8"))
            current[key] = digest.hexdigest()
            if previous.get(key) == current[key]:
                reused += 1
            else:
                errors.extend(validate(content, path))
    print(f"Document schemas: {len(current) - reused} checked, {reused} reused.")
    return current


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Builder hub state.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--reuse-schemas", action="store_true")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    errors: list[str] = []
    warnings: list[str] = []
    try:
        project_statuses = project_statuses_of(root)
    except ValueError as error:
        errors.append(f"Project registry: {error}")
        project_statuses = None

    docs = root / "docs"
    allowed = {Path(directory).name for directory in ARTIFACT_DIRS}
    if docs.exists():
        for entry in docs.iterdir():
            if not entry.is_dir() or entry.name not in allowed:
                errors.append(f"Unexpected docs entry: {entry}")
    for index in INDEX_FILES:
        if not (root / index).is_file():
            errors.append(f"Missing index: {index}")

    for directory in ARTIFACT_DIRS:
        for path in list_markdown(root, directory):
            if path.name in SPECIAL_DOC_NAMES:
                continue
            if directory == "docs/session-memory":
                validate_memory_day(path, project_statuses, errors)
            elif not parse_dated_file(path):
                errors.append(f"{path}: filename must use YYYY-MM-DD-HH-MM-title.md")
            validate_links(path, root, errors)

    cache = root / ".git/builder-schema-results.json"
    reuse = args.reuse_schemas and cache.parent.is_dir() and not cache.parent.is_symlink()
    previous = successful_checks(cache) if reuse else {}
    current = validate_schemas(root, previous, project_statuses, errors, warnings)

    validate_single_root_policy(root, errors)
    validate_doc_and_skill_links(root, errors)
    validate_portable_paths(root, errors)
    validate_skill_frontmatter(root, errors)
    validate_skill_metadata(root, errors)
    validate_eval_suite(root, errors)
    validate_skill_imports(root, errors)
    validate_claude_skills_link(root, errors)

    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"- {warning}")
    if errors:
        print("Errors:")
        for error in errors:
            print(f"- {error}")
        return 1
    if reuse:
        save_checks(cache, current)
    print("Hub state validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
