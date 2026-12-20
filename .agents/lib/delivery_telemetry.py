"""Read-only delivery telemetry across Builder specs, skill evals, and Git revert history."""
from __future__ import annotations

from pathlib import Path
import re
import subprocess

from builder_hub import list_markdown, read_text
from change_spec import criteria_of, spec_metadata
from skill_evals import EVAL_CASES_RELATIVE, validate_eval_catalog

REVERT_SUBJECT_RE = re.compile(r"(?i)^revert(?:\s+\"|\s*:|\s+)")


def git_revert_metrics(root: Path) -> tuple[int, int, float]:
    """Count total and revert commits read-only; returns (0, 0, 0.0) outside a Git checkout."""
    try:
        completed = subprocess.run(
            ["git", "log", "--format=%s"],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return 0, 0, 0.0
    if completed.returncode != 0:
        return 0, 0, 0.0
    subjects = [line.strip() for line in completed.stdout.splitlines() if line.strip()]
    total = len(subjects)
    reverts = sum(1 for subject in subjects if REVERT_SUBJECT_RE.match(subject))
    rate = round(reverts / total, 4) if total else 0.0
    return total, reverts, rate


def collect_telemetry(root: Path) -> dict[str, object]:
    resolved = root.expanduser().resolve()
    by_status: dict[str, int] = {}
    by_project: dict[str, dict[str, int]] = {}
    by_proof_mode: dict[str, int] = {}
    total_specs = 0
    completed_specs = 0
    total_ac = 0

    for path in list_markdown(resolved, "docs/specs"):
        if path.name == "index.md":
            continue
        total_specs += 1
        text = read_text(path)
        meta = spec_metadata(text, path)
        status = meta["Status"] or "unknown"
        project = meta["Project"] or "unknown"
        proof_mode = meta["Proof Mode"] or "unknown"

        by_status[status] = by_status.get(status, 0) + 1
        by_proof_mode[proof_mode] = by_proof_mode.get(proof_mode, 0) + 1
        project_bucket = by_project.setdefault(project, {"total": 0, "complete": 0})
        project_bucket["total"] += 1
        if status == "complete":
            completed_specs += 1
            project_bucket["complete"] += 1
        total_ac += len(criteria_of(text, path))

    eval_cases_total = 0
    eval_skills_covered = 0
    eval_catalog = resolved / EVAL_CASES_RELATIVE
    if eval_catalog.is_file():
        cases, errors = validate_eval_catalog(resolved, eval_catalog)
        if not errors:
            eval_cases_total = len(cases)
            eval_skills_covered = len({case.skill for case in cases})

    git_commits_total, git_revert_commits, revert_rate = git_revert_metrics(resolved)
    completion_rate = round(completed_specs / total_specs, 4) if total_specs else 0.0

    return {
        "total_specs": total_specs,
        "completed_specs": completed_specs,
        "completion_rate": completion_rate,
        "by_status": by_status,
        "by_project": by_project,
        "by_proof_mode": by_proof_mode,
        "total_acceptance_criteria": total_ac,
        "eval_cases_total": eval_cases_total,
        "eval_skills_covered": eval_skills_covered,
        "git_commits_total": git_commits_total,
        "git_revert_commits": git_revert_commits,
        "revert_rate": revert_rate,
    }


def render_telemetry_markdown(metrics: dict[str, object]) -> str:
    lines = [
        "# Builder Delivery Telemetry",
        "",
        "## Summary",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Total Specs | {metrics['total_specs']} |",
        f"| Completed Specs | {metrics['completed_specs']} ({metrics['completion_rate'] * 100:.1f}%) |",
        f"| Total Acceptance Criteria | {metrics['total_acceptance_criteria']} |",
        f"| Behavioral Eval Coverage | {metrics['eval_cases_total']} cases across {metrics['eval_skills_covered']} skills |",
        f"| Git Commits / Reverts | {metrics['git_commits_total']} commits, {metrics['git_revert_commits']} reverts ({metrics['revert_rate'] * 100:.2f}%) |",
        "",
        "## Specs by Project",
    ]
    by_project = metrics["by_project"]
    if not by_project:
        lines.append("- No specs recorded.")
    else:
        lines.extend(["| Project | Total | Complete |", "| --- | --- | --- |"])
        for project in sorted(by_project):
            counts = by_project[project]
            lines.append(f"| `{project}` | {counts['total']} | {counts['complete']} |")
    lines.append("")
    lines.append("## Specs by Proof Mode")
    by_mode = metrics["by_proof_mode"]
    if not by_mode:
        lines.append("- None.")
    else:
        for mode in sorted(by_mode):
            lines.append(f"- `{mode}`: {by_mode[mode]}")
    return "\n".join(lines).rstrip() + "\n"
