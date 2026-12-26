#!/usr/bin/env python3
"""Manage the local gitignored Builder Chief of Staff dispatch board."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

LIB = Path(__file__).resolve().parents[3] / "lib"
sys.path.insert(0, str(LIB))

from dispatch_board import (
    ACTIVE_STATUSES,
    VALID_ACCESS,
    VALID_ROLES,
    VALID_STATUSES,
    DispatchAssignment,
    assign_work,
    clear_finished_assignments,
    load_dispatch_assignments,
    update_assignment,
)
from hub_locks import HubLockError


def _escape_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def _render_status_markdown(assignments: list[DispatchAssignment]) -> str:
    lines = ["# Chief of Staff Dispatch Board", ""]
    if not assignments:
        lines.append("- No dispatch assignments.")
        return "\n".join(lines) + "\n"
    lines.extend([
        "| ID | Role | Access | Parent | Project | Status | Branch | Owned Paths | Summary |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ])
    for item in assignments:
        parent = item.parent_id or "-"
        branch = item.branch or "-"
        owned = ", ".join(item.owned_paths) if item.owned_paths else "*"
        summary = _escape_cell(item.summary) if item.summary else "-"
        lines.append(
            f"| `{item.assignment_id}` | `{item.role}` | `{item.access}` | `{parent}` "
            f"| `{item.project}` | `{item.status}` | `{_escape_cell(branch)}` "
            f"| `{_escape_cell(owned)}` | {summary} |"
        )
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    root_parent = argparse.ArgumentParser(add_help=False)
    root_parent.add_argument(
        "--root",
        type=Path,
        default=argparse.SUPPRESS,
        help="Builder repository root (default: current directory)",
    )

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Builder repository root (default: current directory)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    assign_parser = subparsers.add_parser(
        "assign",
        parents=[root_parent],
        help="Register a new dispatch assignment.",
    )
    assign_parser.add_argument("--id", required=True, dest="assignment_id", help="Unique assignment ID")
    assign_parser.add_argument("--role", required=True, choices=VALID_ROLES, help="Assigned role")
    assign_parser.add_argument("--project", required=True, help="Active project slug")
    assign_parser.add_argument("--parent", default=None, dest="parent_id", help="Parent assignment ID or chief-of-staff")
    assign_parser.add_argument("--access", default=None, choices=VALID_ACCESS, help="Write or read-only access")
    assign_parser.add_argument("--spec", default="", dest="spec_path", help="Associated spec path")
    assign_parser.add_argument("--worktree", default="", dest="worktree_path", help="Worktree path")
    assign_parser.add_argument("--branch", default="", help="Git branch name")
    assign_parser.add_argument(
        "--own",
        nargs="+",
        action="extend",
        default=None,
        dest="owned_paths",
        help="Owned relative file or directory path(s)",
    )
    assign_parser.add_argument("--status", default="active", choices=VALID_STATUSES, help="Initial status")
    assign_parser.add_argument("--summary", default="", help="Short summary (max 240 characters)")

    update_parser = subparsers.add_parser(
        "update",
        parents=[root_parent],
        help="Update an existing dispatch assignment.",
    )
    update_parser.add_argument("--id", required=True, dest="assignment_id", help="Assignment ID to update")
    update_parser.add_argument("--status", default=None, choices=VALID_STATUSES, help="Updated status")
    update_parser.add_argument("--candidate", default=None, dest="candidate_sha", help="Candidate commit SHA")
    update_parser.add_argument("--pr-url", default=None, dest="pr_url", help="Pull request URL")
    update_parser.add_argument("--spec", default=None, dest="spec_path", help="Associated spec path")
    update_parser.add_argument("--worktree", default=None, dest="worktree_path", help="Assigned worktree path")
    update_parser.add_argument("--branch", default=None, help="Assigned Git branch name")
    update_parser.add_argument("--summary", default=None, help="Updated summary (max 240 characters)")

    complete_parser = subparsers.add_parser(
        "complete",
        parents=[root_parent],
        help="Mark an assignment complete.",
    )
    complete_parser.add_argument("--id", required=True, dest="assignment_id", help="Assignment ID to complete")
    complete_parser.add_argument("--candidate", default=None, dest="candidate_sha", help="Candidate commit SHA")
    complete_parser.add_argument("--pr-url", default=None, dest="pr_url", help="Pull request URL")
    complete_parser.add_argument("--summary", default=None, help="Completion summary")

    fail_parser = subparsers.add_parser(
        "fail",
        parents=[root_parent],
        help="Mark an assignment failed.",
    )
    fail_parser.add_argument("--id", required=True, dest="assignment_id", help="Assignment ID to mark failed")
    fail_parser.add_argument("--summary", default=None, help="Failure summary")

    subparsers.add_parser(
        "clear-finished",
        parents=[root_parent],
        help="Remove complete and failed assignments from the ledger.",
    )

    status_parser = subparsers.add_parser(
        "status",
        parents=[root_parent],
        help="Display dispatch board state read-only.",
    )
    status_parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit structured JSON instead of Markdown",
    )
    status_parser.add_argument("--project", default=None, help="Filter assignments by project slug")
    status_parser.add_argument(
        "--active-only",
        action="store_true",
        help="Show only active (non-complete, non-failed) assignments",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    builder_root = args.root if getattr(args, "root", None) is not None else Path(".")

    try:
        if args.command == "assign":
            assignment = assign_work(
                builder_root,
                assignment_id=args.assignment_id,
                role=args.role,
                project=args.project,
                parent_id=args.parent_id,
                access=args.access,
                spec_path=args.spec_path,
                worktree_path=args.worktree_path,
                branch=args.branch,
                owned_paths=args.owned_paths or (),
                status=args.status,
                summary=args.summary,
            )
            print(
                f"Assigned {assignment.assignment_id} "
                f"({assignment.role}, {assignment.access}, status={assignment.status}) "
                f"for {assignment.project}."
            )
            return 0

        if args.command == "update":
            assignment = update_assignment(
                builder_root,
                args.assignment_id,
                status=args.status,
                candidate_sha=args.candidate_sha,
                pr_url=args.pr_url,
                spec_path=args.spec_path,
                worktree_path=args.worktree_path,
                branch=args.branch,
                summary=args.summary,
            )
            print(f"Updated {assignment.assignment_id} (status={assignment.status}).")
            return 0

        if args.command == "complete":
            assignment = update_assignment(
                builder_root,
                args.assignment_id,
                status="complete",
                candidate_sha=args.candidate_sha,
                pr_url=args.pr_url,
                summary=args.summary,
            )
            print(f"Completed {assignment.assignment_id}.")
            return 0

        if args.command == "fail":
            assignment = update_assignment(
                builder_root,
                args.assignment_id,
                status="failed",
                summary=args.summary,
            )
            print(f"Marked {assignment.assignment_id} failed.")
            return 0

        if args.command == "clear-finished":
            removed = clear_finished_assignments(builder_root)
            print(f"Cleared {len(removed)} finished assignment(s).")
            return 0

        if args.command == "status":
            assignments = load_dispatch_assignments(builder_root)
            if args.project is not None:
                assignments = [item for item in assignments if item.project == args.project]
            if args.active_only:
                assignments = [item for item in assignments if item.status in ACTIVE_STATUSES]
            if args.as_json:
                payload = {"assignments": [item.as_dict() for item in assignments]}
                print(json.dumps(payload, indent=2, sort_keys=True))
            else:
                print(_render_status_markdown(assignments), end="")
            return 0

        raise ValueError(f"Unsupported command: {args.command!r}")
    except (ValueError, OSError, HubLockError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
