"""Read-only Chief of Staff triage and digest helpers for the Builder hub."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import subprocess

from builder_hub import first_heading, list_markdown, read_text
from change_spec import spec_metadata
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


def build_digest_data(root: Path) -> dict[str, object]:
    resolved = root.expanduser().resolve()
    all_specs = collect_specs(resolved)
    active_specs = [spec.as_dict() for spec in all_specs if spec.status != "complete"]
    completed_specs = [spec.as_dict() for spec in all_specs if spec.status == "complete"]
    spokes = collect_spokes_and_worktrees(resolved)
    return {
        "active_queue": active_specs,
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
