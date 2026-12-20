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
from artifact_quality import project_of, validate_implementation_plan_text, validate_test_report_text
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


def source_violations(tree: ast.Module):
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
        if not re.match(r"^[a-z0-9-]+$", fields.get("name", "")):
            errors.append(f"{skill}: invalid skill name")
        if not fields.get("description"):
            errors.append(f"{skill}: missing description")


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


def validate_links(path: Path, root: Path, errors: list[str]) -> None:
    for link in markdown_links(read_text(path)):
        if "://" in link or link.startswith("#") or link.startswith("mailto:"):
            continue
        target = (path.parent / link.split("#", 1)[0]).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            continue
        if not target.exists():
            errors.append(f"{path}: broken local link {link}")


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

    validate_skill_frontmatter(root, errors)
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
