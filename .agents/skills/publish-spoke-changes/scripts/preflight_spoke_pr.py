#!/usr/bin/env python3
"""Verify a spoke candidate against its reviewed spec and local evidence before a PR."""
import argparse
from dataclasses import dataclass
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from change_spec import branch_revision, contract_id, report_errors, spec_metadata, validate_spec
from spoke_registry import Spoke, find_spoke, resolve_spoke_location
from spoke_state import git, origin_mismatch

SPEC_FOLDERS = frozenset({PurePosixPath("docs/specs"), PurePosixPath(".git/builder-staging")})
REPORT_FOLDER = PurePosixPath("docs/verification-reports")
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


def builder_spec_path_of(raw_spec: str) -> PurePosixPath:
    normalized = raw_spec.replace("\\", "/")
    spec_path = PurePosixPath(normalized)
    if (
        not raw_spec.strip()
        or spec_path.is_absolute()
        or PureWindowsPath(raw_spec).drive
        or normalized.startswith("/")
        or ".." in spec_path.parts
        or spec_path.parent not in SPEC_FOLDERS
        or spec_path.suffix != ".md"
        or spec_path.name == "index.md"
    ):
        raise ValueError(
            "--spec must name a direct .md file under docs/specs or .git/builder-staging, relative to the Builder root"
        )
    return spec_path


def resolved_spec_path_of(builder_root: Path, spec_path: PurePosixPath) -> Path:
    root_resolved = builder_root.resolve()
    expected_parent = root_resolved / spec_path.parent
    resolved_parent = expected_parent.resolve()
    if resolved_parent != expected_parent:
        raise ValueError(f"--spec folder {spec_path.parent} resolves outside Builder")
    candidate = expected_parent / spec_path.name
    if candidate.is_symlink():
        raise ValueError(f"--spec {spec_path} must not be a symlink")
    resolved_spec = candidate.resolve()
    if resolved_spec.parent != resolved_parent:
        raise ValueError(f"--spec {spec_path} resolves outside {spec_path.parent}")
    if not resolved_spec.is_file():
        raise ValueError(f"--spec {spec_path} does not exist or is not a file")
    return resolved_spec


def builder_report_path_of(raw_report: str) -> PurePosixPath:
    report_path = PurePosixPath(raw_report.replace("\\", "/"))
    if report_path.parent not in {REPORT_FOLDER, PurePosixPath(".git/builder-evidence")} or report_path.suffix != ".md" or report_path.name == "index.md":
        raise ValueError(f"--report must be a report under .git/builder-evidence or {REPORT_FOLDER}, relative to the Builder root")
    return report_path


def check_evidence(root: Path, spoke: Spoke, candidate: str, spec: str,
                   report_path: PurePosixPath | None) -> list[Check]:
    problems = validate_spec(spec)
    meta = spec_metadata(spec)
    if meta["Project"] != spoke.slug or meta["Status"] != "verified":
        problems.append(f"Require a verified spec for {spoke.slug}")
    if meta["Candidate"] != candidate:
        problems.append("Spec candidate differs from HEAD")
    if problems:
        return [Check("spec", False, "; ".join(problems))]
    checks = [Check("spec", True, contract_id(spec))]
    if meta["Proof Mode"] != "runtime":
        return checks + [Check("native proof", report_path is None, meta["Proof Reason"] or meta["Proof Mode"])]
    if report_path is None:
        return checks + [Check("report", False, "Runtime proof requires --report")]
    report_file = root / report_path
    report = report_file.read_text(encoding="utf-8")
    errors = report_errors(spec, report)
    checks.append(Check("report", not errors, "; ".join(errors) or "Complete coverage for " + spoke.slug))
    return checks


def fetch_origin(repository: Path) -> None:
    """Updates origin/* refs; the only network step, and only when --fetch asks for it."""
    completed = subprocess.run(["git", "fetch", "--quiet", "origin"], cwd=repository, capture_output=True, text=True,
                               encoding="utf-8", env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
                               timeout=FETCH_TIMEOUT_SECONDS, check=False)
    if completed.returncode:
        raise ValueError(f"git fetch origin failed in {repository}: {completed.stderr.strip()}")


def preflight(builder_root: Path, spoke: Spoke, checkout: Path, spec: str,
              report_path: PurePosixPath | None) -> tuple[list[Check], str]:
    checkout_check = check_checkout(spoke, checkout)
    if not checkout_check.passed:
        return [checkout_check], ""
    candidate_commit = git(checkout, "rev-parse", "HEAD")
    evidence_checks = check_evidence(builder_root, spoke, candidate_commit, spec, report_path)
    checks = [checkout_check, check_branch(spoke, checkout), check_tracked_changes(checkout),
              check_commits_ahead(spoke, checkout), *evidence_checks]
    return checks, candidate_commit


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spoke", required=True, help="Registered spoke slug from spokes.json")
    parser.add_argument("--path", type=Path, help="Spoke checkout or linked worktree; defaults to the resolved spoke")
    parser.add_argument("--spec", required=True, help="Reviewed spec under docs/specs or .git/builder-staging, relative to Builder")
    parser.add_argument("--report", help="Local runtime report under .git/builder-evidence")
    parser.add_argument("--root", default=".", help="Builder root containing spokes.json")
    parser.add_argument("--fetch", action="store_true", help="Fetch origin in the spoke and Builder before checking")
    args = parser.parse_args()
    builder_root = Path(args.root).expanduser().resolve()
    try:
        report_path = builder_report_path_of(args.report) if args.report else None
        spec_path = builder_spec_path_of(args.spec)
        spec_file = resolved_spec_path_of(builder_root, spec_path)
        spec = spec_file.read_text(encoding="utf-8")
        spoke = find_spoke(builder_root, args.spoke)
        checkout = args.path.expanduser().resolve() if args.path else resolve_spoke_location(builder_root, spoke).path
        if args.fetch:
            fetch_origin(checkout)
            fetch_origin(builder_root)
        checks, candidate_commit = preflight(builder_root, spoke, checkout, spec, report_path)
    except GIT_FAILURES as error:
        print(str(error), file=sys.stderr)
        return 2
    for check in checks:
        print(f"[{'pass' if check.passed else 'FAIL'}] {check.name}: {check.detail}")
    if not all(check.passed for check in checks):
        print("Preflight failed; do not push or open the pull request until every check passes.")
        return 1
    print(f"Candidate {candidate_commit} is ready. Include this evidence in the pull request:")
    print(f"## Local Verification\nSpec {contract_id(spec)} at {candidate_commit}")
    print(spec_metadata(spec)["Evidence Table"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
