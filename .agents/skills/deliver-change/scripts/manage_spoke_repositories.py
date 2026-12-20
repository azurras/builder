#!/usr/bin/env python3
"""List, register, locate, clone or inspect spoke repositories, prune their stale worktrees, or snapshot to memory."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "lib"))
from project_memory import append_entry, memory_day_path, project_entries
from spoke_registry import (Spoke, find_spoke, load_spokes, register_spoke, require_active_project,
                            resolve_spoke_location)
from spoke_state import inspect_repository, origin_mismatch
from spoke_worktrees import (create_worker_worktree, github_repository_of, list_worker_worktrees,
                             merged_heads_of, pull_request_summary, pull_requests_by_branch,
                             remove_worktree, stale_worktree_decisions)


def list_spokes(builder_root: Path) -> int:
    for spoke in load_spokes(builder_root):
        location = resolve_spoke_location(builder_root, spoke)
        state = "present" if location.path.is_dir() else "missing"
        print(f"{spoke.slug}\t{spoke.name}\t{spoke.repository}\t{location.path} ({location.source}, {state})")
    return 0


def locate_spoke(builder_root: Path, spoke: Spoke) -> int:
    location = resolve_spoke_location(builder_root, spoke)
    print(f"- Spoke: `{spoke.slug}` ({spoke.name})\n- Repository: `{spoke.repository}`\n"
          f"- Default branch: `{spoke.default_branch}`\n- Path: `{location.path}` (from {location.source})")
    if not location.path.is_dir():
        print("- State: missing; run clone to create it")
        return 1
    mismatch = origin_mismatch(spoke, location.path)
    print(f"- Origin: {mismatch or 'matches registry'}")
    return 1 if mismatch else 0


def clone_spoke(builder_root: Path, spoke: Spoke) -> int:
    location = resolve_spoke_location(builder_root, spoke)
    if location.path.exists():
        print(f"Refusing to clone into existing path: {location.path}", file=sys.stderr)
        return 1
    location.path.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(["git", "clone", "--branch", spoke.default_branch, spoke.repository, str(location.path)],
                            check=False)
    if result.returncode == 0:
        print(location.path)
    return result.returncode


def register_new_spoke(builder_root: Path, arguments: argparse.Namespace) -> int:
    new_spoke = register_spoke(builder_root, slug=arguments.spoke, name=arguments.name,
                               repository=arguments.repository, default_branch=arguments.default_branch,
                               description=arguments.description)
    location = resolve_spoke_location(builder_root, new_spoke)
    print(f"Registered `{new_spoke.slug}` ({new_spoke.name}) from {new_spoke.repository} in spokes.json.\n"
          f"Clone it to {location.path} with: clone --spoke {new_spoke.slug}")
    return 0


def verified_spoke_checkout(builder_root: Path, spoke: Spoke) -> Path:
    checkout = resolve_spoke_location(builder_root, spoke).path
    if not checkout.exists():
        raise ValueError(f"Spoke '{spoke.slug}' is not cloned at {checkout}")
    mismatch = origin_mismatch(spoke, checkout)
    if mismatch:
        raise ValueError(mismatch)
    return checkout


def create_spoke_worktree(builder_root: Path, spoke: Spoke, worker_name: str, *,
                          branch: str | None = None, base_ref: str | None = None) -> int:
    checkout = verified_spoke_checkout(builder_root, spoke)
    slot = create_worker_worktree(checkout, worker_name, spoke.default_branch, base_ref=base_ref, branch=branch)
    print(json.dumps(slot.as_dict(), indent=2, sort_keys=True))
    return 0


def list_spoke_worktrees(builder_root: Path, spoke: Spoke) -> int:
    checkout = verified_spoke_checkout(builder_root, spoke)
    worktrees = list_worker_worktrees(checkout)
    if not worktrees:
        print(f"No linked worker worktrees for '{spoke.slug}'.")
        return 0
    for worktree in worktrees:
        lock_note = " [locked]" if worktree.is_locked else ""
        branch_note = worktree.branch or "detached"
        print(f"{worktree.path.name}\t{branch_note}\t{worktree.head[:12]}\t{worktree.path}{lock_note}")
    return 0


def prune_spoke_worktrees(builder_root: Path, spoke: Spoke, *, minimum_age_days: float, dry_run: bool,
                          use_pull_requests: bool) -> int:
    checkout = resolve_spoke_location(builder_root, spoke).path
    mismatch = origin_mismatch(spoke, checkout)
    if mismatch:
        print(mismatch, file=sys.stderr)
        return 1
    pull_requests = pull_requests_by_branch(github_repository_of(spoke.repository)) if use_pull_requests else {}
    decisions = stale_worktree_decisions(checkout, spoke.default_branch, minimum_age_days,
                                         merged_pull_request_heads=merged_heads_of(pull_requests))
    stale_decisions = [decision for decision in decisions if decision.is_stale]
    for decision in decisions:
        if not decision.is_stale:
            pull_request_note = (f"; {pull_request_summary(decision.worktree, pull_requests)}"
                                 if use_pull_requests and decision.worktree.branch else "")
            print(f"[keep] {decision.worktree.path}: {decision.reason}{pull_request_note}")
    failures = 0
    for decision in stale_decisions:
        if dry_run:
            print(f"[would remove] {decision.worktree.path}: {decision.reason}")
            continue
        try:
            print(f"[removed] {decision.worktree.path}: {remove_worktree(checkout, decision.worktree, spoke.default_branch)}")
        except (ValueError, OSError, subprocess.TimeoutExpired) as error:
            failures += 1
            print(f"[FAIL] {decision.worktree.path}: {error}")
    verb = "would remove" if dry_run else "removed"
    print(f"{len(stale_decisions) - failures} {verb}, {len(decisions) - len(stale_decisions)} kept, {failures} failed. "
          f"Fetch origin first so origin/{spoke.default_branch} is current.")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "mode",
        nargs="?",
        choices=(
            "inspect", "snapshot", "list", "register", "locate", "clone",
            "create-worktree", "list-worktrees", "prune-worktrees",
        ),
        default="inspect",
    )
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--spoke", help="Registered spoke slug from spokes.json; for register, the new slug")
    target.add_argument("--path", help="Verified repository path when the repository is not a registered spoke")
    parser.add_argument("--root", default=".", help="Builder root containing spokes.json")
    parser.add_argument("--project", help="Memory project slug for snapshot; defaults to the spoke slug")
    parser.add_argument("--name", help="register: display name, usually the repository name")
    parser.add_argument("--repository", help="register: https, ssh or user@host:path remote")
    parser.add_argument("--description", help="register: one sentence; say which instructions own build and run")
    parser.add_argument("--default-branch", default="main", help="register: default branch (default: main)")
    parser.add_argument("--worker", help="create-worktree: worker slug (lowercase letters, digits, hyphens)")
    parser.add_argument("--branch", help="create-worktree: optional branch name (default: work/<worker>)")
    parser.add_argument("--base", help="create-worktree: optional base revision (default: origin/<default-branch>)")
    parser.add_argument("--dry-run", action="store_true", help="prune-worktrees: report without removing")
    parser.add_argument("--min-age-days", type=float, default=7.0,
                        help="prune-worktrees: keep worktrees Git touched more recently (default: 7)")
    parser.add_argument("--pull-requests", action="store_true",
                        help="prune-worktrees: also treat a HEAD that is a merged PR's head as merged, and report "
                             "each kept branch's PR state (needs gh)")
    args = parser.parse_args()
    builder_root = Path(args.root).expanduser().resolve()
    try:
        if args.mode == "list":
            return list_spokes(builder_root)
        if args.mode == "register":
            missing = [option for option, value in (("--spoke", args.spoke), ("--name", args.name),
                                                    ("--repository", args.repository),
                                                    ("--description", args.description)) if not value]
            if missing or args.path:
                parser.error("register requires --spoke, --name, --repository and --description, and not --path")
            return register_new_spoke(builder_root, args)
        spoke = find_spoke(builder_root, args.spoke) if args.spoke else None
        if args.mode in {"locate", "clone", "create-worktree", "list-worktrees", "prune-worktrees"}:
            if spoke is None:
                parser.error(f"{args.mode} requires --spoke")
            if args.mode == "create-worktree":
                if not args.worker:
                    parser.error("create-worktree requires --worker")
                return create_spoke_worktree(builder_root, spoke, args.worker, branch=args.branch, base_ref=args.base)
            if args.mode == "list-worktrees":
                return list_spoke_worktrees(builder_root, spoke)
            if args.mode == "prune-worktrees":
                return prune_spoke_worktrees(builder_root, spoke, minimum_age_days=args.min_age_days,
                                             dry_run=args.dry_run, use_pull_requests=args.pull_requests)
            return locate_spoke(builder_root, spoke) if args.mode == "locate" else clone_spoke(builder_root, spoke)
        if spoke is None and not args.path:
            parser.error(f"{args.mode} requires --spoke or --path")
        checkout = resolve_spoke_location(builder_root, spoke).path if spoke else Path(args.path)
        project = args.project or (spoke.slug if spoke else "")
        day = dt.date.today().isoformat()
        memory_path = None
        if args.mode == "snapshot":
            memory_path = memory_day_path(builder_root, day)
            require_active_project(builder_root, project)
        content, failed = inspect_repository(checkout)
        if spoke and not failed:
            mismatch = origin_mismatch(spoke, checkout)
            if mismatch:
                content += f"- Registry mismatch: {mismatch}\n"
                failed = True
        print(content, end="")
        if memory_path:
            digest = hashlib.sha256(content.encode()).hexdigest()
            day_text = memory_path.read_text(encoding="utf-8") if memory_path.exists() else ""
            project_text = "".join(project_entries(day_text, project))
            snapshots = re.findall(r"<!-- git-snapshot: ([a-f0-9]+) -->", project_text)
            if not snapshots or snapshots[-1] != digest:
                append_entry(builder_root, project, "Repository inspection",
                             f"<!-- git-snapshot: {digest} -->\n" + content, date=day)
            print(memory_path)
        return 1 if failed else 0
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
