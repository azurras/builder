"""Read-only Chief of Staff triage and digest helpers for the Builder hub."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess

from builder_hub import first_heading, list_markdown, read_text
from change_spec import spec_metadata
from dispatch_board import ACTIVE_STATUSES, load_dispatch_assignments
from hub_locks import list_staged_specs
from spoke_registry import load_spokes, resolve_spoke_location
from spoke_worktrees import list_worker_worktrees

STATUS_PRIORITY = {
    "blocked": 0,
    "verified": 1,
    "reviewed": 2,
    "draft": 3,
    "complete": 4,
}


@dataclass(frozen=True)
class SpecSummary:
    filename: str
    title: str
    project: str
    status: str
    candidate: str
    proof_mode: str

    def as_dict(self) -> dict[str, str]:
        return {
            "filename": self.filename,
            "title": self.title,
            "project": self.project,
            "status": self.status,
            "candidate": self.candidate,
            "proof_mode": self.proof_mode,
        }


def collect_specs(root: Path) -> list[SpecSummary]:
    summaries: list[SpecSummary] = []
    for path in list_markdown(root, "docs/specs"):
        if path.name == "index.md":
            continue
        text = read_text(path)
        meta = spec_metadata(text, path)
        summaries.append(
            SpecSummary(
                filename=path.name,
                title=first_heading(path),
                project=meta["Project"] or "unknown",
                status=meta["Status"] or "unknown",
                candidate=meta["Candidate"],
                proof_mode=meta["Proof Mode"] or "unknown",
            )
        )
    summaries.sort(key=lambda item: (STATUS_PRIORITY.get(item.status, 99), item.filename))
    return summaries


def collect_spokes_and_worktrees(root: Path) -> list[dict[str, object]]:
    spoke_rows: list[dict[str, object]] = []
    for spoke in load_spokes(root):
        location = resolve_spoke_location(root, spoke)
        if not location.path.is_dir():
            spoke_rows.append({
                "slug": spoke.slug,
                "name": spoke.name,
                "state": "missing",
                "worktrees": [],
                "error": "",
            })
            continue
        try:
            active = list_worker_worktrees(location.path)
            spoke_rows.append({
                "slug": spoke.slug,
                "name": spoke.name,
                "state": "present",
                "worktrees": [
                    {
                        "name": wt.path.name,
                        "branch": wt.branch or "detached",
                        "head": wt.head[:12],
                        "locked": wt.is_locked,
                    }
                    for wt in active
                ],
                "error": "",
            })
        except (ValueError, OSError, subprocess.TimeoutExpired) as error:
            spoke_rows.append({
                "slug": spoke.slug,
                "name": spoke.name,
                "state": "error",
                "worktrees": [],
                "error": str(error),
            })
    return spoke_rows


def collect_dispatch_state(root: Path) -> dict[str, object]:
    """Read active dispatch assignments, publish queue, and staged specs without mutating .git."""
    resolved = root.expanduser().resolve()
    staged_specs = [path.name for path in list_staged_specs(resolved)]
    try:
        assignments = load_dispatch_assignments(resolved)
    except (ValueError, OSError) as error:
        return {
            "active_assignments": [],
            "publish_queue": [],
            "staged_specs": staged_specs,
            "dispatch_error": str(error),
        }
    active_assignments = [
        item.as_dict()
        for item in assignments
        if item.status in ACTIVE_STATUSES
    ]
    publish_queue = [
        item.as_dict()
        for item in assignments
        if item.status == "publish_ready"
    ]
    return {
        "active_assignments": active_assignments,
        "publish_queue": publish_queue,
        "staged_specs": staged_specs,
        "dispatch_error": "",
    }


def _escape_table_cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def build_digest_data(root: Path) -> dict[str, object]:
    resolved = root.expanduser().resolve()
    all_specs = collect_specs(resolved)
    active_specs = [spec.as_dict() for spec in all_specs if spec.status != "complete"]
    completed_specs = [spec.as_dict() for spec in all_specs if spec.status == "complete"]
    spokes = collect_spokes_and_worktrees(resolved)
    dispatch_state = collect_dispatch_state(resolved)
    return {
        "active_queue": active_specs,
        "active_assignments": dispatch_state["active_assignments"],
        "publish_queue": dispatch_state["publish_queue"],
        "staged_specs": dispatch_state["staged_specs"],
        "dispatch_error": dispatch_state["dispatch_error"],
        "completed_count": len(completed_specs),
        "recent_completed": completed_specs[-5:],
        "spokes": spokes,
    }


def render_digest_markdown(data: dict[str, object]) -> str:
    lines = ["# Chief of Staff Daily Digest", ""]
    active_queue = data["active_queue"]
    lines.append("## Active Queue (Prioritized)")
    if not active_queue:
        lines.append("- No active or blocked specs.")
    else:
        lines.extend(["| Status | Project | Spec | Candidate |", "| --- | --- | --- | --- |"])
        for spec in active_queue:
            cand = spec["candidate"][:12] if spec["candidate"] else "Pending"
            lines.append(f"| `{spec['status']}` | `{spec['project']}` | `{spec['filename']}` | `{cand}` |")
    lines.append("")

    lines.append("## Active Dispatch Board")
    dispatch_error = data.get("dispatch_error", "")
    active_assignments = data.get("active_assignments", [])
    if dispatch_error:
        lines.append(f"- Dispatch ledger error: {dispatch_error}")
    elif not active_assignments:
        lines.append("- No active dispatch assignments.")
    else:
        lines.extend([
            "| ID | Role | Access | Parent | Project | Status | Branch | Summary |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ])
        for item in active_assignments:
            parent = item["parent_id"] or "-"
            branch = _escape_table_cell(item["branch"]) if item["branch"] else "-"
            summary = _escape_table_cell(item["summary"]) if item["summary"] else "-"
            lines.append(
                f"| `{item['assignment_id']}` | `{item['role']}` | `{item['access']}` "
                f"| `{parent}` | `{item['project']}` | `{item['status']}` "
                f"| `{branch}` | {summary} |"
            )
    lines.append("")

    lines.append("## Hub Publish Queue")
    publish_queue = data.get("publish_queue", [])
    if not publish_queue:
        lines.append("- No assignments waiting for hub publication.")
    else:
        lines.extend([
            "| ID | Project | Spec | Candidate | PR |",
            "| --- | --- | --- | --- | --- |",
        ])
        for item in publish_queue:
            spec_label = _escape_table_cell(item["spec_path"]) if item["spec_path"] else "Pending"
            cand = item["candidate_sha"][:12] if item["candidate_sha"] else "Pending"
            pr_label = _escape_table_cell(item["pr_url"]) if item["pr_url"] else "-"
            lines.append(
                f"| `{item['assignment_id']}` | `{item['project']}` "
                f"| `{spec_label}` | `{cand}` | {pr_label} |"
            )
    lines.append("")

    lines.append("## Staged Specs")
    staged_specs = data.get("staged_specs", [])
    if not staged_specs:
        lines.append("- No staged specs.")
    else:
        for filename in staged_specs:
            lines.append(f"- `{filename}`")
    lines.append("")

    lines.append("## Spokes & Active Worktrees")
    spokes = data["spokes"]
    if not spokes:
        lines.append("- No registered spokes.")
    else:
        for spoke in spokes:
            if spoke["state"] == "missing":
                lines.append(f"- `{spoke['slug']}`: missing locally")
            elif spoke["state"] == "error":
                lines.append(f"- `{spoke['slug']}`: inspection error ({spoke['error']})")
            elif not spoke["worktrees"]:
                lines.append(f"- `{spoke['slug']}`: present, 0 active worker worktrees")
            else:
                wt_desc = ", ".join(f"{wt['name']} ({wt['branch']})" for wt in spoke["worktrees"])
                lines.append(f"- `{spoke['slug']}`: present, {len(spoke['worktrees'])} worktree(s): {wt_desc}")
    lines.append("")

    lines.append("## Completed Specs")
    lines.append(f"- Total completed specs: {data['completed_count']}")
    for spec in data["recent_completed"]:
        lines.append(f"- `{spec['project']}`: `{spec['filename']}` — {spec['title']}")
    return "\n".join(lines).rstrip() + "\n"
