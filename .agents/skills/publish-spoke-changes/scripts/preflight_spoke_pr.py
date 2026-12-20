#!/usr/bin/env python3
"""Check that a spoke branch is ready to become a pull request backed by published runtime evidence,
or by a published plan that records why runtime proof does not apply.

It never writes, pushes or calls GitHub. Pass --fetch to fetch origin in the spoke and Builder first, so
the origin/<branch> refs it reads are current; without it, the checks read the refs as they are.
"""
import argparse
from dataclasses import dataclass
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from artifact_quality import (compact_criteria, markdown_section_headings, markdown_sections,
                              plan_acceptance_criteria_of, project_of, validate_case_coverage,
                              validate_test_report_text)
from spoke_registry import Spoke, find_spoke, normalize_remote, resolve_spoke_location
from spoke_state import git, origin_mismatch

REPORT_FOLDER = PurePosixPath("docs/test-reports")
PLAN_FOLDER = PurePosixPath("docs/implementation-plans")
NO_RUNTIME_REASON_RE = re.compile(r"\*\*Runtime proof not applicable:\*\*[ \t]*(?P<reason>\S[^\n]*)")
BUILDER_PUBLISHED_REF = "origin/main"
SHORT_SHA_LENGTH = 7
BRANCH_LINE = re.compile(r"`[^`\r\n]+` at (?:candidate )?`([0-9a-f]{7,64})`")
GIT_FAILURES = (ValueError, OSError, subprocess.TimeoutExpired)
FETCH_TIMEOUT_SECONDS = 300


@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str


def check_checkout(spoke: Spoke, checkout: Path) -> Check:
    try:
        top_level = Path(git(checkout, "rev-parse", "--show-toplevel")).resolve()
    except GIT_FAILURES as error:
        return Check("checkout", False, f"{checkout} is not a Git checkout: {error}")
    if top_level != checkout.resolve():
        return Check("checkout", False, f"{checkout} is inside {top_level}; pass the checkout root")
    mismatch = origin_mismatch(spoke, checkout)
    if mismatch:
        return Check("checkout", False, mismatch)
    return Check("checkout", True, f"{checkout} with origin matching {spoke.repository}")


def check_branch(spoke: Spoke, checkout: Path) -> Check:
    branch = git(checkout, "branch", "--show-current")
    if not branch:
        return Check("branch", False, "HEAD is detached; switch to a work branch")
    if branch == spoke.default_branch:
        return Check("branch", False, f"on default branch {branch}; commit the change on a work branch")
    return Check("branch", True, branch)


def check_tracked_changes(checkout: Path) -> Check:
    tracked_changes = git(checkout, "status", "--porcelain", "--untracked-files=no")
    if tracked_changes:
        return Check("committed candidate", False,
                     "tracked files are modified or staged, so HEAD is not the verified candidate:\n" + tracked_changes)
    return Check("committed candidate", True, "no modified or staged tracked files")


def check_commits_ahead(spoke: Spoke, checkout: Path) -> Check:
    base_ref = f"origin/{spoke.default_branch}"
    try:
        commits_ahead = int(git(checkout, "rev-list", "--count", f"{base_ref}..HEAD"))
    except GIT_FAILURES as error:
        return Check("commits ahead", False, f"cannot compare with {base_ref}; fetch origin first: {error}")
    if commits_ahead == 0:
        return Check("commits ahead", False, f"HEAD has no commits ahead of {base_ref}")
    return Check("commits ahead", True, f"{commits_ahead} commit(s) ahead of {base_ref}")


def builder_report_path_of(raw_report: str) -> PurePosixPath:
    report_path = PurePosixPath(raw_report.replace("\\", "/"))
    if report_path.parent != REPORT_FOLDER or report_path.suffix != ".md" or report_path.name == "index.md":
        raise ValueError(f"--report must be a dated report under {REPORT_FOLDER}, relative to the Builder root")
    return report_path


def check_report_project(spoke: Spoke, report_text: str) -> Check:
    report_project = project_of(report_text)
    if report_project is None:
        return Check("report project", True, "report predates the Project section")
    return Check("report project", report_project == spoke.slug,
                 f"report Project is {report_project}" if report_project == spoke.slug
                 else f"report Project is {report_project}, not spoke {spoke.slug}")


def branch_revision(report: str) -> str | None:
    headings = [match["heading"].strip() for match in markdown_section_headings(report)]
    if headings.count("Branch") != 1:
        return None
    identity = BRANCH_LINE.fullmatch(markdown_sections(report)["Branch"])
    return identity.group(1) if identity else None


def check_report(builder_root: Path, spoke: Spoke, report_path: PurePosixPath, candidate_commit: str) -> list[Check]:
    report_file = builder_root / report_path
    try:
        report_text = report_file.read_text(encoding="utf-8")
    except OSError as error:
        return [Check("report", False, f"cannot read {report_path}: {error}")]
    report_errors = validate_test_report_text(report_text, report_file)
    status_lines = markdown_sections(report_text).get("Document Status", "").splitlines() or [""]
    status = status_lines[0].strip().lstrip("-* ").strip("`").lower()
    if status != "complete":
        report_errors.append(f"Document Status is {status or 'missing'}, not complete")
    checks = [Check("report", not report_errors, "; ".join(report_errors) or f"{report_path} is a complete report"),
              check_report_project(spoke, report_text)]
    try:
        published_text = git(builder_root, "show", f"{BUILDER_PUBLISHED_REF}:{report_path}")
    except GIT_FAILURES:
        published_text = None
    if published_text is None:
        checks.append(Check("report published", False, f"{report_path} is not on Builder {BUILDER_PUBLISHED_REF}"))
    elif published_text.replace("\r\n", "\n").strip() != report_text.replace("\r\n", "\n").strip():
        checks.append(Check("report published", False,
                            f"local {report_path} differs from Builder {BUILDER_PUBLISHED_REF}; publish it first"))
    else:
        checks.append(Check("report published", True, f"identical on Builder {BUILDER_PUBLISHED_REF}"))
    revision = branch_revision(report_text)
    matches = revision is not None and candidate_commit.startswith(revision)
    checks.append(Check("report names candidate", matches, f"report names {revision}" if matches else
                        f"report does not name candidate {candidate_commit[:SHORT_SHA_LENGTH]} "
                        "in one Branch section. Use `branch` at `commit`."))
    return checks


def builder_plan_path_of(raw_plan: str, *, flag_name: str = "--no-runtime-plan") -> PurePosixPath:
    plan_path = PurePosixPath(raw_plan.replace("\\", "/"))
    if plan_path.parent != PLAN_FOLDER or plan_path.suffix != ".md" or plan_path.name == "index.md":
        raise ValueError(f"{flag_name} must be a dated plan under {PLAN_FOLDER}, relative to the Builder root")
    return plan_path


def check_report_covers_plan(
    builder_root: Path,
    spoke: Spoke,
    report_path: PurePosixPath,
    plan_path: PurePosixPath,
) -> Check:
    try:
        plan_text = (builder_root / plan_path).read_text(encoding="utf-8")
    except OSError as error:
        return Check("report covers plan", False, f"cannot read {plan_path}: {error}")
    plan_project = project_of(plan_text)
    if plan_project is not None and plan_project != spoke.slug:
        return Check("report covers plan", False, f"plan Project is {plan_project}, not spoke {spoke.slug}")
    try:
        report_text = (builder_root / report_path).read_text(encoding="utf-8")
    except OSError as error:
        return Check("report covers plan", False, f"cannot read {report_path}: {error}")
    try:
        published = git(builder_root, "show", f"{BUILDER_PUBLISHED_REF}:{plan_path}")
    except GIT_FAILURES:
        return Check("report covers plan", False, f"Publish {plan_path} before preflight.")
    required = plan_acceptance_criteria_of(plan_text)
    if required != plan_acceptance_criteria_of(published) or project_of(published) != plan_project:
        return Check("report covers plan", False, "The project or criteria differ from the published plan.")
    coverage_errors = validate_case_coverage(report_text, required, str(plan_path))
    if coverage_errors:
        return Check("report covers plan", False, "; ".join(coverage_errors))
    return Check("report covers plan", True, f"report covers all acceptance criteria in {plan_path}")


def no_runtime_reason_of(plan_text: str) -> str | None:
    match = NO_RUNTIME_REASON_RE.search(plan_text)
    return match.group("reason").strip() if match else None


def check_no_runtime_plan(builder_root: Path, spoke: Spoke, plan_path: PurePosixPath) -> list[Check]:
    """For a change with nothing runnable, the published plan must say why runtime proof does not apply."""
    try:
        plan_text = (builder_root / plan_path).read_text(encoding="utf-8")
    except OSError as error:
        return [Check("no-runtime plan", False, f"cannot read {plan_path}: {error}")]
    problems = []
    plan_project = project_of(plan_text)
    if plan_project != spoke.slug:
        problems.append(f"Project is {plan_project or 'missing'}, not spoke {spoke.slug}")
    reason = no_runtime_reason_of(plan_text)
    if not reason:
        problems.append("plan has no '**Runtime proof not applicable:** <reason>' line")
    checks = [Check("no-runtime plan", not problems, "; ".join(problems) or f"{plan_path}: {reason}")]
    try:
        published_text = git(builder_root, "show", f"{BUILDER_PUBLISHED_REF}:{plan_path}")
    except GIT_FAILURES:
        published_text = None
    if published_text is None:
        checks.append(Check("no-runtime plan published", False, f"{plan_path} is not on Builder {BUILDER_PUBLISHED_REF}"))
    elif published_text.replace("\r\n", "\n").strip() != plan_text.replace("\r\n", "\n").strip():
        checks.append(Check("no-runtime plan published", False,
                            f"local {plan_path} differs from Builder {BUILDER_PUBLISHED_REF}; publish it first"))
    else:
        checks.append(Check("no-runtime plan published", True, f"identical on Builder {BUILDER_PUBLISHED_REF}"))
    return checks


def fetch_origin(repository: Path) -> None:
    """Updates origin/* refs; the only network step, and only when --fetch asks for it."""
    completed = subprocess.run(["git", "fetch", "--quiet", "origin"], cwd=repository, capture_output=True, text=True,
                               encoding="utf-8", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
                               timeout=FETCH_TIMEOUT_SECONDS, check=False)
    if completed.returncode:
        raise ValueError(f"git fetch origin failed in {repository}: {completed.stderr.strip()}")


def report_url_of(builder_root: Path, report_path: PurePosixPath) -> str:
    builder_remote = normalize_remote(git(builder_root, "remote", "get-url", "origin"))
    return f"https://{builder_remote}/blob/main/{report_path}"


def preflight(builder_root: Path, spoke: Spoke, checkout: Path, report_path: PurePosixPath | None,
              no_runtime_plan_path: PurePosixPath | None = None,
              plan_path: PurePosixPath | None = None,
              criteria_count: int | None = None) -> tuple[list[Check], str]:
    checkout_check = check_checkout(spoke, checkout)
    if not checkout_check.passed:
        return [checkout_check], ""
    candidate_commit = git(checkout, "rev-parse", "HEAD")
    if no_runtime_plan_path is not None:
        evidence_checks = check_no_runtime_plan(builder_root, spoke, no_runtime_plan_path)
    else:
        evidence_checks = check_report(builder_root, spoke, report_path, candidate_commit)
        if plan_path is not None:
            evidence_checks.append(check_report_covers_plan(builder_root, spoke, report_path, plan_path))
        elif criteria_count is not None:
            report = (builder_root / report_path).read_text(encoding="utf-8")
            errors = validate_case_coverage(report, compact_criteria(criteria_count))
            evidence_checks.append(Check("compact coverage", not errors, "; ".join(errors) or "all criteria passed"))
        else:
            raise ValueError("Use --plan or --criteria-count with --report.")
    checks = [checkout_check, check_branch(spoke, checkout), check_tracked_changes(checkout),
              check_commits_ahead(spoke, checkout), *evidence_checks]
    return checks, candidate_commit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spoke", required=True, help="Registered spoke slug from spokes.json")
    parser.add_argument("--path", type=Path, help="Spoke checkout or linked worktree; defaults to the resolved spoke")
    evidence = parser.add_mutually_exclusive_group(required=True)
    evidence.add_argument("--report", help="Builder test report, e.g. docs/test-reports/<date>-<title>.md")
    evidence.add_argument("--no-runtime-plan",
                          help="Published Builder plan whose '**Runtime proof not applicable:** <reason>' line explains "
                               "why the change has nothing runnable, e.g. a workflow-only or docs-only change")
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--plan", help="Published plan whose criteria the report must cover")
    scope.add_argument("--criteria-count", type=int, help="Fast track only. Check AC-1 through AC-N")
    parser.add_argument("--root", default=".", help="Builder root containing spokes.json")
    parser.add_argument("--fetch", action="store_true", help="Fetch origin in the spoke and Builder before checking")
    args = parser.parse_args()
    if args.plan and args.no_runtime_plan:
        print("--plan cannot be combined with --no-runtime-plan", file=sys.stderr)
        return 2
    if args.report and not args.plan and args.criteria_count is None:
        parser.error("--report requires --plan or --criteria-count")
    if args.criteria_count is not None and (not args.report or not 1 <= args.criteria_count <= 1000):
        parser.error("--criteria-count requires --report and an integer from 1 to 1000")
    builder_root = Path(args.root).expanduser().resolve()
    try:
        report_path = builder_report_path_of(args.report) if args.report else None
        no_runtime_plan_path = builder_plan_path_of(args.no_runtime_plan) if args.no_runtime_plan else None
        plan_path = builder_plan_path_of(args.plan, flag_name="--plan") if args.plan else None
        spoke = find_spoke(builder_root, args.spoke)
        checkout = args.path.expanduser().resolve() if args.path else resolve_spoke_location(builder_root, spoke).path
        if args.fetch:
            fetch_origin(checkout)
            fetch_origin(builder_root)
        checks, candidate_commit = preflight(builder_root, spoke, checkout, report_path, no_runtime_plan_path, plan_path, args.criteria_count)
    except GIT_FAILURES as error:
        print(str(error), file=sys.stderr)
        return 2
    for check in checks:
        print(f"[{'pass' if check.passed else 'FAIL'}] {check.name}: {check.detail}")
    if not all(check.passed for check in checks):
        print("Preflight failed; do not push or open the pull request until every check passes.")
        return 1
    if no_runtime_plan_path is not None:
        reason = no_runtime_reason_of((builder_root / no_runtime_plan_path).read_text(encoding="utf-8"))
        print(f"\nCandidate {candidate_commit} is ready. Add to the pull request body:\n\n"
              f"## Local Verification\nRuntime proof not applicable: {reason} "
              f"({report_url_of(builder_root, no_runtime_plan_path)})")
        return 0
    print(f"\nCandidate {candidate_commit} is ready. Add to the pull request body:\n\n"
          f"## Local Verification\nRuntime report for candidate `{candidate_commit[:SHORT_SHA_LENGTH]}`: "
          f"{report_url_of(builder_root, report_path)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
