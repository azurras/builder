"""Local gitignored dispatch board ledger with write-scope collision guards."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import tempfile

from hub_locks import acquire_file_lock, git_directory_of
from spoke_registry import require_active_project

VALID_ROLES = ("manager", "worker", "reviewer", "researcher")
VALID_ACCESS = ("write", "read-only")
VALID_STATUSES = (
    "queued",
    "active",
    "review",
    "publish_ready",
    "blocked",
    "complete",
    "failed",
)
ACTIVE_STATUSES = frozenset({"queued", "active", "review", "publish_ready", "blocked"})
READ_ONLY_DEFAULT_ROLES = frozenset({"reviewer", "researcher"})
ROOT_PARENT_ID = "chief-of-staff"
ASSIGNMENT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
WINDOWS_DRIVE_PREFIX_RE = re.compile(r"^[A-Za-z]:")
SUMMARY_MAX_LENGTH = 240
DISPATCH_LOCK_TIMEOUT_SECONDS = 5.0
WHOLE_TREE_MARKERS = frozenset({"", ".", "*"})
LEDGER_FILENAME = "builder-dispatch.json"
DISPATCH_LOCK_FILENAME = "builder-dispatch.lock"
LEDGER_VERSION = 1


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _resolve_timestamp(now_iso: str | None) -> str:
    if now_iso is None:
        return _utc_now_iso()
    if not isinstance(now_iso, str) or not now_iso.strip():
        raise ValueError("Timestamp now_iso must be a non-empty ISO-8601 string.")
    return now_iso.strip()


def validate_assignment_id(raw_id: object) -> str:
    if not isinstance(raw_id, str):
        raise ValueError("Assignment id must be a string.")
    assignment_id = raw_id.strip()
    if not ASSIGNMENT_ID_RE.fullmatch(assignment_id):
        raise ValueError(
            f"Invalid assignment id {raw_id!r}: must match {ASSIGNMENT_ID_RE.pattern}."
        )
    return assignment_id


def validate_parent_id(raw_parent_id: object) -> str | None:
    if raw_parent_id is None:
        return None
    if not isinstance(raw_parent_id, str):
        raise ValueError("Parent id must be a string or null.")
    parent_id = raw_parent_id.strip()
    if not parent_id:
        return None
    if parent_id != ROOT_PARENT_ID and not ASSIGNMENT_ID_RE.fullmatch(parent_id):
        raise ValueError(
            f"Invalid parent id {raw_parent_id!r}: must be {ROOT_PARENT_ID!r} or match "
            f"{ASSIGNMENT_ID_RE.pattern}."
        )
    return parent_id


def validate_role(raw_role: object) -> str:
    if not isinstance(raw_role, str) or raw_role not in VALID_ROLES:
        allowed = ", ".join(VALID_ROLES)
        raise ValueError(f"Invalid role {raw_role!r}: must be one of {allowed}.")
    return raw_role


def validate_access(raw_access: object, *, role: str) -> str:
    if raw_access is None:
        return "read-only" if role in READ_ONLY_DEFAULT_ROLES else "write"
    if not isinstance(raw_access, str) or raw_access not in VALID_ACCESS:
        allowed = ", ".join(VALID_ACCESS)
        raise ValueError(f"Invalid access {raw_access!r}: must be one of {allowed}.")
    return raw_access


def validate_status(raw_status: object) -> str:
    if not isinstance(raw_status, str) or raw_status not in VALID_STATUSES:
        allowed = ", ".join(VALID_STATUSES)
        raise ValueError(f"Invalid status {raw_status!r}: must be one of {allowed}.")
    return raw_status


def validate_summary(raw_summary: object) -> str:
    if not isinstance(raw_summary, str):
        raise ValueError("Summary must be a string.")
    summary = raw_summary.strip()
    if len(summary) > SUMMARY_MAX_LENGTH:
        raise ValueError(
            f"Summary exceeds {SUMMARY_MAX_LENGTH} characters ({len(summary)} provided)."
        )
    return summary


def _validate_text_field(raw_value: object, field_name: str) -> str:
    if not isinstance(raw_value, str):
        raise ValueError(f"Field {field_name!r} must be a string.")
    return raw_value.strip()


def normalize_worktree_path(raw_path: object) -> str:
    if not isinstance(raw_path, str):
        raise ValueError("Worktree path must be a string.")
    stripped = raw_path.strip()
    if not stripped:
        return ""
    return os.path.normcase(str(Path(stripped).expanduser().resolve()))


def normalize_owned_path(raw_path: object) -> str:
    if not isinstance(raw_path, str):
        raise ValueError("Owned path entry must be a string.")
    cleaned = raw_path.strip().replace("\\", "/")
    if cleaned in WHOLE_TREE_MARKERS:
        return "*" if cleaned == "*" else "."
    if cleaned.startswith("/") or WINDOWS_DRIVE_PREFIX_RE.match(cleaned):
        raise ValueError(f"Owned path must be relative, not absolute: {raw_path!r}")
    parts = [segment for segment in cleaned.split("/") if segment and segment != "."]
    if ".." in parts:
        raise ValueError(f"Owned path must not contain '..': {raw_path!r}")
    if not parts:
        return "."
    if parts == ["*"]:
        return "*"
    return "/".join(parts)


def normalize_owned_paths(raw_paths: Iterable[object]) -> tuple[str, ...]:
    normalized: list[str] = []
    seen: set[str] = set()
    for raw_entry in raw_paths:
        entry = normalize_owned_path(raw_entry)
        if entry not in seen:
            seen.add(entry)
            normalized.append(entry)
    return tuple(normalized)


def paths_overlap(left: Iterable[str], right: Iterable[str]) -> bool:
    """Return True when two owned path sets overlap or either owns the whole tree."""
    left_paths = normalize_owned_paths(left)
    right_paths = normalize_owned_paths(right)
    if not left_paths or not right_paths:
        return True
    if any(path in WHOLE_TREE_MARKERS for path in left_paths):
        return True
    if any(path in WHOLE_TREE_MARKERS for path in right_paths):
        return True
    for left_path in left_paths:
        left_prefix = f"{left_path}/"
        for right_path in right_paths:
            if (
                left_path == right_path
                or right_path.startswith(left_prefix)
                or left_path.startswith(f"{right_path}/")
            ):
                return True
    return False


@dataclass(frozen=True)
class DispatchAssignment:
    assignment_id: str
    role: str
    access: str
    parent_id: str | None
    project: str
    spec_path: str
    worktree_path: str
    branch: str
    owned_paths: tuple[str, ...]
    status: str
    candidate_sha: str
    pr_url: str
    summary: str
    updated_at: str

    def __post_init__(self) -> None:
        validate_assignment_id(self.assignment_id)
        if self.assignment_id != self.assignment_id.strip():
            raise ValueError(f"Assignment id must not contain surrounding whitespace: {self.assignment_id!r}")
        validate_role(self.role)
        validate_access(self.access, role=self.role)
        validated_parent = validate_parent_id(self.parent_id)
        if self.parent_id is not None and validated_parent != self.parent_id:
            raise ValueError(f"Parent id must be normalized: {self.parent_id!r}")
        if self.parent_id == self.assignment_id:
            raise ValueError(f"Assignment {self.assignment_id!r} cannot be its own parent.")
        if not isinstance(self.project, str) or not self.project.strip():
            raise ValueError("Project must be a non-empty string.")
        for field_name, value in (
            ("spec_path", self.spec_path),
            ("worktree_path", self.worktree_path),
            ("branch", self.branch),
            ("candidate_sha", self.candidate_sha),
            ("pr_url", self.pr_url),
        ):
            if not isinstance(value, str):
                raise ValueError(f"Field {field_name!r} must be a string.")
        if not isinstance(self.owned_paths, tuple):
            raise ValueError("Field 'owned_paths' must be a tuple of strings.")
        normalize_owned_paths(self.owned_paths)
        validate_status(self.status)
        validate_summary(self.summary)
        if not isinstance(self.updated_at, str) or not self.updated_at.strip():
            raise ValueError("Field 'updated_at' must be a non-empty string.")

    def as_dict(self) -> dict[str, object]:
        return {
            "assignment_id": self.assignment_id,
            "role": self.role,
            "access": self.access,
            "parent_id": self.parent_id,
            "project": self.project,
            "spec_path": self.spec_path,
            "worktree_path": self.worktree_path,
            "branch": self.branch,
            "owned_paths": list(self.owned_paths),
            "status": self.status,
            "candidate_sha": self.candidate_sha,
            "pr_url": self.pr_url,
            "summary": self.summary,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, raw: object) -> DispatchAssignment:
        if not isinstance(raw, dict):
            raise ValueError("Dispatch assignment entry must be a JSON object.")
        required_keys = (
            "assignment_id",
            "role",
            "access",
            "parent_id",
            "project",
            "spec_path",
            "worktree_path",
            "branch",
            "owned_paths",
            "status",
            "candidate_sha",
            "pr_url",
            "summary",
            "updated_at",
        )
        missing = [key for key in required_keys if key not in raw]
        if missing:
            raise ValueError(f"Dispatch assignment missing required field(s): {', '.join(missing)}")

        role = validate_role(raw["role"])
        raw_owned = raw["owned_paths"]
        if not isinstance(raw_owned, (list, tuple)):
            raise ValueError("Field 'owned_paths' must be a list of strings.")
        project = _validate_text_field(raw["project"], "project")
        if not project:
            raise ValueError("Field 'project' must not be blank.")
        updated_at = _validate_text_field(raw["updated_at"], "updated_at")
        if not updated_at:
            raise ValueError("Field 'updated_at' must not be blank.")

        return cls(
            assignment_id=validate_assignment_id(raw["assignment_id"]),
            role=role,
            access=validate_access(raw["access"], role=role),
            parent_id=validate_parent_id(raw["parent_id"]),
            project=project,
            spec_path=_validate_text_field(raw["spec_path"], "spec_path"),
            worktree_path=normalize_worktree_path(raw["worktree_path"]),
            branch=_validate_text_field(raw["branch"], "branch"),
            owned_paths=normalize_owned_paths(raw_owned),
            status=validate_status(raw["status"]),
            candidate_sha=_validate_text_field(raw["candidate_sha"], "candidate_sha"),
            pr_url=_validate_text_field(raw["pr_url"], "pr_url"),
            summary=validate_summary(raw["summary"]),
            updated_at=updated_at,
        )


def dispatch_ledger_path(builder_root: Path) -> Path:
    return git_directory_of(builder_root) / LEDGER_FILENAME


def dispatch_lock_path(builder_root: Path) -> Path:
    return git_directory_of(builder_root) / "builder-locks" / DISPATCH_LOCK_FILENAME


def _parse_ledger_document(raw_text: str, ledger_path: Path) -> list[DispatchAssignment]:
    try:
        decoded = json.loads(raw_text)
    except json.JSONDecodeError as cause:
        raise ValueError(f"Dispatch ledger {ledger_path} is not valid JSON: {cause}") from cause
    if not isinstance(decoded, dict):
        raise ValueError(f"Dispatch ledger {ledger_path} must contain a JSON object.")
    version = decoded.get("version")
    if version is not None and (isinstance(version, bool) or version != LEDGER_VERSION):
        raise ValueError(f"Dispatch ledger {ledger_path} has unsupported version {version!r}.")
    raw_assignments = decoded.get("assignments")
    if not isinstance(raw_assignments, list):
        raise ValueError(f"Dispatch ledger {ledger_path} must contain an 'assignments' list.")

    assignments: list[DispatchAssignment] = []
    seen_ids: set[str] = set()
    for index, raw_entry in enumerate(raw_assignments):
        try:
            assignment = DispatchAssignment.from_dict(raw_entry)
        except ValueError as cause:
            raise ValueError(
                f"Dispatch ledger {ledger_path} assignments[{index}] is invalid: {cause}"
            ) from cause
        if assignment.assignment_id in seen_ids:
            raise ValueError(
                f"Dispatch ledger {ledger_path} contains duplicate assignment_id "
                f"{assignment.assignment_id!r}."
            )
        seen_ids.add(assignment.assignment_id)
        assignments.append(assignment)
    return assignments


def load_dispatch_assignments(builder_root: Path) -> list[DispatchAssignment]:
    """Read dispatch assignments strictly read-only without creating .git or any files."""
    resolved_root = builder_root.expanduser().resolve()
    git_dir = resolved_root / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        return []
    ledger_path = git_dir / LEDGER_FILENAME
    try:
        raw_text = ledger_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return []
    return _parse_ledger_document(raw_text, ledger_path)


def _write_dispatch_ledger(ledger_path: Path, assignments: list[DispatchAssignment]) -> None:
    payload = {
        "version": LEDGER_VERSION,
        "assignments": [assignment.as_dict() for assignment in assignments],
    }
    serialized = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=ledger_path.parent,
            prefix=".builder-dispatch.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write(serialized)
            temp_file.flush()
        os.replace(temp_path, ledger_path)
    except OSError:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()
        raise


def _is_direct_parent_with_distinct_worktrees(
    first: DispatchAssignment,
    second: DispatchAssignment,
    first_worktree: str,
    second_worktree: str,
) -> bool:
    is_parent_child = (
        first.parent_id == second.assignment_id
        or second.parent_id == first.assignment_id
    )
    if not is_parent_child:
        return False
    return bool(first_worktree) and bool(second_worktree) and first_worktree != second_worktree


def assignments_collide(
    candidate: DispatchAssignment,
    existing: DispatchAssignment,
) -> str | None:
    """Return a diagnostic message if two assignments have colliding active write scopes."""
    if candidate.status not in ACTIVE_STATUSES or existing.status not in ACTIVE_STATUSES:
        return None
    if candidate.access != "write" or existing.access != "write":
        return None
    if not paths_overlap(candidate.owned_paths, existing.owned_paths):
        return None

    candidate_worktree = normalize_worktree_path(candidate.worktree_path)
    existing_worktree = normalize_worktree_path(existing.worktree_path)
    if candidate_worktree and existing_worktree and candidate_worktree == existing_worktree:
        return (
            f"Write scope collision with active assignment {existing.assignment_id!r}: "
            f"shared worktree {candidate_worktree!r} with overlapping owned paths."
        )

    if candidate.project != existing.project:
        return None

    has_distinct_branches = bool(candidate.branch) and bool(existing.branch) and candidate.branch != existing.branch
    has_distinct_worktrees = (
        bool(candidate_worktree)
        and bool(existing_worktree)
        and candidate_worktree != existing_worktree
    )
    if has_distinct_branches:
        return None
    if has_distinct_worktrees and _is_direct_parent_with_distinct_worktrees(
        candidate,
        existing,
        candidate_worktree,
        existing_worktree,
    ):
        return None

    if candidate.branch and existing.branch and candidate.branch == existing.branch:
        return (
            f"Write scope collision with active assignment {existing.assignment_id!r}: "
            f"shared project/branch ({candidate.project!r}, {candidate.branch!r}) "
            f"with overlapping owned paths."
        )
    return (
        f"Write scope collision with active assignment {existing.assignment_id!r}: "
        f"shared project {candidate.project!r} without distinct worktrees or branches "
        f"and overlapping owned paths."
    )


def assign_work(
    builder_root: Path,
    *,
    assignment_id: str,
    role: str,
    project: str,
    parent_id: str | None = None,
    access: str | None = None,
    spec_path: str = "",
    worktree_path: str = "",
    branch: str = "",
    owned_paths: Iterable[str] = (),
    status: str = "active",
    candidate_sha: str = "",
    pr_url: str = "",
    summary: str = "",
    now_iso: str | None = None,
    lock_timeout_seconds: float = DISPATCH_LOCK_TIMEOUT_SECONDS,
) -> DispatchAssignment:
    """Validate and record a new dispatch assignment under builder-dispatch.lock."""
    resolved_root = builder_root.expanduser().resolve()
    validated_id = validate_assignment_id(assignment_id)
    validated_role = validate_role(role)
    validated_access = validate_access(access, role=validated_role)
    validated_parent = validate_parent_id(parent_id)
    validated_status = validate_status(status)
    validated_project = _validate_text_field(project, "project")
    require_active_project(resolved_root, validated_project)

    new_assignment = DispatchAssignment(
        assignment_id=validated_id,
        role=validated_role,
        access=validated_access,
        parent_id=validated_parent,
        project=validated_project,
        spec_path=_validate_text_field(spec_path, "spec_path"),
        worktree_path=normalize_worktree_path(worktree_path),
        branch=_validate_text_field(branch, "branch"),
        owned_paths=normalize_owned_paths(owned_paths),
        status=validated_status,
        candidate_sha=_validate_text_field(candidate_sha, "candidate_sha"),
        pr_url=_validate_text_field(pr_url, "pr_url"),
        summary=validate_summary(summary),
        updated_at=_resolve_timestamp(now_iso),
    )

    ledger_path = dispatch_ledger_path(resolved_root)
    lock_path = dispatch_lock_path(resolved_root)
    with acquire_file_lock(
        lock_path,
        owner=f"dispatch-board:{validated_id}",
        timeout_seconds=lock_timeout_seconds,
    ):
        existing_assignments = load_dispatch_assignments(resolved_root)
        for existing in existing_assignments:
            if existing.assignment_id == new_assignment.assignment_id:
                raise ValueError(
                    f"Duplicate assignment id {new_assignment.assignment_id!r} already exists in ledger."
                )
            collision_reason = assignments_collide(new_assignment, existing)
            if collision_reason is not None:
                raise ValueError(collision_reason)
        updated_assignments = [*existing_assignments, new_assignment]
        _write_dispatch_ledger(ledger_path, updated_assignments)
    return new_assignment


def update_assignment(
    builder_root: Path,
    assignment_id: str,
    *,
    status: str | None = None,
    candidate_sha: str | None = None,
    pr_url: str | None = None,
    spec_path: str | None = None,
    worktree_path: str | None = None,
    branch: str | None = None,
    summary: str | None = None,
    now_iso: str | None = None,
    lock_timeout_seconds: float = DISPATCH_LOCK_TIMEOUT_SECONDS,
) -> DispatchAssignment:
    """Update fields on an existing dispatch assignment under builder-dispatch.lock."""
    resolved_root = builder_root.expanduser().resolve()
    validated_id = validate_assignment_id(assignment_id)
    validated_status = validate_status(status) if status is not None else None
    validated_candidate = _validate_text_field(candidate_sha, "candidate_sha") if candidate_sha is not None else None
    validated_pr_url = _validate_text_field(pr_url, "pr_url") if pr_url is not None else None
    validated_spec = _validate_text_field(spec_path, "spec_path") if spec_path is not None else None
    validated_worktree = normalize_worktree_path(worktree_path) if worktree_path is not None else None
    validated_branch = _validate_text_field(branch, "branch") if branch is not None else None
    validated_summary = validate_summary(summary) if summary is not None else None
    timestamp = _resolve_timestamp(now_iso)

    ledger_path = dispatch_ledger_path(resolved_root)
    lock_path = dispatch_lock_path(resolved_root)
    with acquire_file_lock(
        lock_path,
        owner=f"dispatch-board:{validated_id}",
        timeout_seconds=lock_timeout_seconds,
    ):
        existing_assignments = load_dispatch_assignments(resolved_root)
        target_index: int | None = None
        for index, current in enumerate(existing_assignments):
            if current.assignment_id == validated_id:
                target_index = index
                break
        if target_index is None:
            raise ValueError(f"Unknown assignment id {validated_id!r}.")

        current = existing_assignments[target_index]
        revised = DispatchAssignment(
            assignment_id=current.assignment_id,
            role=current.role,
            access=current.access,
            parent_id=current.parent_id,
            project=current.project,
            spec_path=validated_spec if validated_spec is not None else current.spec_path,
            worktree_path=validated_worktree if validated_worktree is not None else current.worktree_path,
            branch=validated_branch if validated_branch is not None else current.branch,
            owned_paths=current.owned_paths,
            status=validated_status if validated_status is not None else current.status,
            candidate_sha=validated_candidate if validated_candidate is not None else current.candidate_sha,
            pr_url=validated_pr_url if validated_pr_url is not None else current.pr_url,
            summary=validated_summary if validated_summary is not None else current.summary,
            updated_at=timestamp,
        )
        for index, peer in enumerate(existing_assignments):
            if index == target_index:
                continue
            collision_reason = assignments_collide(revised, peer)
            if collision_reason is not None:
                raise ValueError(collision_reason)

        updated_assignments = list(existing_assignments)
        updated_assignments[target_index] = revised
        _write_dispatch_ledger(ledger_path, updated_assignments)
    return revised


def clear_finished_assignments(
    builder_root: Path,
    *,
    lock_timeout_seconds: float = DISPATCH_LOCK_TIMEOUT_SECONDS,
) -> list[DispatchAssignment]:
    """Remove complete and failed assignments from the ledger and return removed entries."""
    resolved_root = builder_root.expanduser().resolve()
    ledger_path = dispatch_ledger_path(resolved_root)
    lock_path = dispatch_lock_path(resolved_root)
    with acquire_file_lock(
        lock_path,
        owner="dispatch-board:clear-finished",
        timeout_seconds=lock_timeout_seconds,
    ):
        existing_assignments = load_dispatch_assignments(resolved_root)
        active_assignments = [
            assignment
            for assignment in existing_assignments
            if assignment.status in ACTIVE_STATUSES
        ]
        removed_assignments = [
            assignment
            for assignment in existing_assignments
            if assignment.status not in ACTIVE_STATUSES
        ]
        if removed_assignments:
            _write_dispatch_ledger(ledger_path, active_assignments)
    return removed_assignments
