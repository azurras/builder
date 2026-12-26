"""Find and remove a spoke's stale linked worktrees whose work is already on the default branch.

A worktree is stale only when every condition holds, so live or unmerged work is never touched:
it sits in the checkout's own `<checkout>-worktrees` or `<checkout>.worktrees` folder, it is not
locked, its HEAD is already contained in origin/<default>, it has no tracked change beyond line
endings and no untracked file Git does not ignore, and Git has recorded no activity in it for the
minimum age. Ignored files such as build output are discarded with the worktree.

With pull request heads supplied, a worktree whose HEAD is exactly the head of a merged pull request
also counts as contained, because its content reached the default branch through that merge.
"""
from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import time

from hub_locks import acquire_file_lock
from spoke_registry import normalize_remote
from spoke_state import git

REMOVE_TIMEOUT_SECONDS = 600
SECONDS_PER_DAY = 86_400
PORT_BLOCK_SIZE = 4
PORT_SCAN_START = 18000
PORT_SCAN_END = 58000
SLOT_LOCK_TIMEOUT_SECONDS = 5.0
WORKER_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,47}$")
NON_COMPOSE_CHAR_RE = re.compile(r"[^a-z0-9-]+")
MULTI_HYPHEN_RE = re.compile(r"-+")


@dataclass(frozen=True)
class WorkerSlot:
    name: str
    path: Path
    branch: str
    base_ref: str
    port: int
    scratch_dir: Path
    aux_ports: tuple[int, ...] = ()
    compose_project: str = ""
    env_file: Path | None = None

    def as_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "path": str(self.path),
            "branch": self.branch,
            "base_ref": self.base_ref,
            "port": self.port,
            "aux_ports": list(self.aux_ports),
            "scratch_dir": str(self.scratch_dir),
            "compose_project": self.compose_project,
            "env_file": str(self.env_file) if self.env_file is not None else "",
        }


@dataclass(frozen=True)
class LinkedWorktree:
    path: Path
    head: str
    branch: str | None
    is_locked: bool


@dataclass(frozen=True)
class PullRequestHead:
    number: int
    state: str
    head_commit: str
    url: str


@dataclass(frozen=True)
class WorktreeDecision:
    worktree: LinkedWorktree
    is_stale: bool
    reason: str


def git_succeeds(repo: Path, *args: str) -> bool:
    completed = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8",
                               env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"}, timeout=120, check=False)
    return completed.returncode == 0


def owned_worktree_folders(checkout: Path) -> list[Path]:
    return [checkout.parent / f"{checkout.name}-worktrees", checkout.parent / f"{checkout.name}.worktrees"]


def linked_worktrees_of(checkout: Path) -> list[LinkedWorktree]:
    """Parses `git worktree list --porcelain`, leaving out the primary checkout."""
    worktrees = []
    for record in git(checkout, "worktree", "list", "--porcelain").replace("\r\n", "\n").split("\n\n"):
        fields = [line.split(" ", 1) for line in record.splitlines() if line]
        values = {field[0]: (field[1] if len(field) > 1 else "") for field in fields}
        if "worktree" not in values or "bare" in values:
            continue
        path = Path(values["worktree"]).resolve()
        if path == checkout.resolve():
            continue
        branch = values.get("branch", "").removeprefix("refs/heads/") or None
        worktrees.append(LinkedWorktree(path, values.get("HEAD", ""), branch, "locked" in values))
    return worktrees


def is_contained_in(checkout: Path, commit: str, base_ref: str) -> bool:
    """True when the commit is an ancestor of base_ref, or merging it into base_ref changes nothing (squash merges)."""
    if git_succeeds(checkout, "merge-base", "--is-ancestor", commit, base_ref):
        return True
    try:
        merged_tree = git(checkout, "merge-tree", "--write-tree", base_ref, commit)
    except ValueError:
        return False
    return merged_tree.splitlines()[0] == git(checkout, "rev-parse", f"{base_ref}^{{tree}}")


def github_repository_of(repository_url: str) -> str:
    """owner/name for a github.com remote; other hosts have no pull requests to read."""
    host, _, path = normalize_remote(repository_url).partition("/")
    if host != "github.com" or path.count("/") != 1:
        raise ValueError(f"{repository_url} is not a github.com repository")
    return path


def pull_requests_by_branch(repository: str, limit: int = 1000) -> dict[str, list[PullRequestHead]]:
    """Every pull request of the repository, newest first, keyed by head branch name."""
    completed = subprocess.run(["gh", "pr", "list", "--repo", repository, "--state", "all", "--limit", str(limit),
                                "--json", "number,state,headRefName,headRefOid,url"],
                               capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)
    if completed.returncode:
        raise ValueError(f"gh pr list failed: {completed.stderr.strip()}")
    pull_requests: dict[str, list[PullRequestHead]] = {}
    for entry in json.loads(completed.stdout):
        pull_requests.setdefault(entry["headRefName"], []).append(
            PullRequestHead(int(entry["number"]), str(entry["state"]).upper(), entry["headRefOid"], entry["url"]))
    return pull_requests


def merged_heads_of(pull_requests: dict[str, list[PullRequestHead]]) -> frozenset[str]:
    return frozenset(head.head_commit for heads in pull_requests.values() for head in heads if head.state == "MERGED")


def pull_request_summary(worktree: LinkedWorktree, pull_requests: dict[str, list[PullRequestHead]]) -> str:
    """What GitHub knows about the worktree's branch, for a person deciding whether to keep it."""
    heads = pull_requests.get(worktree.branch or "", [])
    if not heads:
        return "no pull request: never published"
    newest = heads[0]
    if newest.state == "MERGED" and newest.head_commit != worktree.head:
        return f"PR #{newest.number} merged, but the worktree has commits after it"
    if newest.state == "CLOSED":
        return f"PR #{newest.number} closed without merging"
    return f"PR #{newest.number} {newest.state.lower()}"


def days_since_last_activity(worktree_path: Path, now_seconds: float) -> float:
    git_folder = Path(git(worktree_path, "rev-parse", "--absolute-git-dir"))
    activity_times = [(git_folder / name).stat().st_mtime for name in ("HEAD", "index", "logs/HEAD")
                      if (git_folder / name).exists()]
    return (now_seconds - max(activity_times, default=0.0)) / SECONDS_PER_DAY


def decide(checkout: Path, worktree: LinkedWorktree, base_ref: str, minimum_age_days: float,
           now_seconds: float, merged_pull_request_heads: frozenset[str] = frozenset()) -> WorktreeDecision:
    if not any(worktree.path.is_relative_to(folder.resolve()) for folder in owned_worktree_folders(checkout)):
        return WorktreeDecision(worktree, False, "outside the checkout's worktree folders")
    if worktree.is_locked:
        return WorktreeDecision(worktree, False, "locked")
    if not worktree.path.is_dir():
        return WorktreeDecision(worktree, False, "folder is missing; git worktree prune clears it")
    merged_by_pull_request = worktree.head in merged_pull_request_heads
    if not merged_by_pull_request and not is_contained_in(checkout, worktree.head, base_ref):
        return WorktreeDecision(worktree, False, f"HEAD {worktree.head[:7]} is not on {base_ref}")
    status_lines = git(worktree.path, "status", "--porcelain", "--untracked-files=all").splitlines()
    untracked_files = [line[3:] for line in status_lines if line.startswith("??")]
    if untracked_files:
        return WorktreeDecision(worktree, False, f"{len(untracked_files)} untracked file(s), e.g. {untracked_files[0]}")
    if git(worktree.path, "diff", "HEAD", "--ignore-cr-at-eol", "--name-only"):
        return WorktreeDecision(worktree, False, "tracked changes")
    idle_days = days_since_last_activity(worktree.path, now_seconds)
    if idle_days < minimum_age_days:
        return WorktreeDecision(worktree, False, f"active {idle_days:.1f} day(s) ago")
    merge_route = "by a merged pull request" if merged_by_pull_request else f"into {base_ref}"
    return WorktreeDecision(worktree, True, f"merged {merge_route}, clean, idle {idle_days:.0f} day(s)")


def require_primary_checkout(checkout: Path) -> Path:
    resolved = checkout.resolve()
    if Path(git(resolved, "rev-parse", "--show-toplevel")).resolve() != resolved:
        raise ValueError(f"{resolved} is not a repository root")
    if Path(git(resolved, "rev-parse", "--absolute-git-dir")).resolve() != (resolved / ".git").resolve():
        raise ValueError(f"{resolved} is a linked worktree; pass the primary checkout")
    return resolved


def allocate_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def slots_registry_path(worktrees_root: Path) -> Path:
    return worktrees_root / ".slots.json"


def slots_lock_path(worktrees_root: Path) -> Path:
    return worktrees_root / ".slots.lock"


def sanitize_compose_project(repo_name: str, worker_name: str) -> str:
    raw_name = f"{repo_name}-{worker_name}".lower()
    cleaned = MULTI_HYPHEN_RE.sub("-", NON_COMPOSE_CHAR_RE.sub("-", raw_name)).strip("-")
    return cleaned or worker_name


def _validate_worker_name(worker_name: str) -> None:
    if not WORKER_SLUG_RE.fullmatch(worker_name):
        raise ValueError(
            f"Invalid worker name {worker_name!r}; use 1-48 lowercase letters, digits, or hyphens starting with a letter or digit."
        )


def _resolve_default_base_ref(primary: Path, default_branch: str) -> str:
    origin_ref = f"origin/{default_branch}"
    if git_succeeds(primary, "rev-parse", "--verify", "--quiet", origin_ref):
        return origin_ref
    return default_branch


def _load_slot_leases(registry_path: Path) -> dict[str, dict[str, object]]:
    try:
        raw_text = registry_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}
    if not raw_text.strip():
        return {}
    try:
        decoded = json.loads(raw_text)
    except json.JSONDecodeError as cause:
        raise ValueError(f"Slot registry {registry_path} is not valid JSON") from cause
    if not isinstance(decoded, dict):
        raise ValueError(f"Slot registry {registry_path} must contain a JSON object")
    raw_slots = decoded.get("slots", {})
    if not isinstance(raw_slots, dict):
        raise ValueError(f"Slot registry {registry_path} field 'slots' must be a JSON object")
    return {
        name: dict(entry)
        for name, entry in raw_slots.items()
        if isinstance(name, str) and isinstance(entry, dict)
    }


def _save_slot_leases(registry_path: Path, leases: dict[str, dict[str, object]]) -> None:
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = registry_path.with_name(f".slots.tmp.{os.getpid()}.{secrets.token_hex(6)}")
    payload = json.dumps({"slots": leases}, indent=2, sort_keys=True) + "\n"
    try:
        with open(temp_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
            handle.flush()
        os.replace(temp_path, registry_path)
    except OSError:
        if temp_path.exists():
            temp_path.unlink()
        raise


def _reconcile_slot_leases(
    primary: Path,
    leases: dict[str, dict[str, object]],
) -> dict[str, dict[str, object]]:
    active_paths = {
        os.path.normcase(str(worktree.path.resolve()))
        for worktree in linked_worktrees_of(primary)
        if worktree.path.is_dir()
    }
    reconciled: dict[str, dict[str, object]] = {}
    for name, entry in leases.items():
        raw_path = entry.get("path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            continue
        normalized_path = os.path.normcase(str(Path(raw_path).resolve()))
        if normalized_path in active_paths:
            reconciled[name] = entry
    return reconciled


def _leased_ports(leases: dict[str, dict[str, object]]) -> set[int]:
    reserved: set[int] = set()
    for entry in leases.values():
        primary_port = entry.get("port")
        if isinstance(primary_port, int) and not isinstance(primary_port, bool):
            reserved.add(primary_port)
        aux_ports = entry.get("aux_ports")
        if isinstance(aux_ports, list):
            for aux_port in aux_ports:
                if isinstance(aux_port, int) and not isinstance(aux_port, bool):
                    reserved.add(aux_port)
    return reserved


def _allocate_port_block(
    reserved_ports: set[int],
    *,
    block_size: int = PORT_BLOCK_SIZE,
    scan_start: int = PORT_SCAN_START,
    scan_end: int = PORT_SCAN_END,
) -> tuple[int, tuple[int, ...]]:
    if block_size < 1:
        raise ValueError("block_size must be at least 1")
    max_start = scan_end - block_size + 1
    candidate = scan_start
    while candidate <= max_start:
        block = tuple(range(candidate, candidate + block_size))
        overlapping = [port for port in block if port in reserved_ports]
        if overlapping:
            candidate = max(overlapping) + 1
            continue
        probes: list[socket.socket] = []
        failed_port: int | None = None
        try:
            for port in block:
                probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                probes.append(probe)
                try:
                    probe.bind(("127.0.0.1", port))
                except OSError:
                    failed_port = port
                    break
        finally:
            for probe in probes:
                probe.close()
        if failed_port is None:
            return block[0], block[1:]
        candidate = failed_port + 1
    raise OSError(f"No free contiguous block of {block_size} ports in {scan_start}..{scan_end}")


def _write_slot_env(
    env_file: Path,
    *,
    port: int,
    aux_ports: tuple[int, ...],
    scratch_dir: Path,
    data_dir: Path,
    compose_project: str,
    worktree_path: Path,
    branch_name: str,
) -> None:
    lines = [f"PORT={port}"]
    for index, aux_port in enumerate(aux_ports, start=1):
        lines.append(f"AUX_PORT_{index}={aux_port}")
    lines.extend([
        f"SCRATCH_DIR={scratch_dir}",
        f"DATA_DIR={data_dir}",
        f"COMPOSE_PROJECT_NAME={compose_project}",
        f"WORKTREE_PATH={worktree_path}",
        f"WORKTREE_BRANCH={branch_name}",
    ])
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def _release_slot_lease(worktrees_root: Path, worktree_path: Path, worker_name: str) -> None:
    registry_path = slots_registry_path(worktrees_root)
    if not registry_path.exists():
        return
    target_path = os.path.normcase(str(worktree_path.resolve()))
    lock_path = slots_lock_path(worktrees_root)
    with acquire_file_lock(
        lock_path,
        owner=f"release-slot:{worker_name}",
        timeout_seconds=SLOT_LOCK_TIMEOUT_SECONDS,
    ):
        if not registry_path.exists():
            return
        leases = _load_slot_leases(registry_path)
        updated = {
            name: entry
            for name, entry in leases.items()
            if name != worker_name
            and not (
                isinstance(entry.get("path"), str)
                and os.path.normcase(str(Path(entry["path"]).resolve())) == target_path
            )
        }
        if len(updated) != len(leases):
            _save_slot_leases(registry_path, updated)


def list_worker_worktrees(checkout: Path) -> list[LinkedWorktree]:
    primary = require_primary_checkout(checkout)
    owned = [folder.resolve() for folder in owned_worktree_folders(primary)]
    return [
        worktree
        for worktree in linked_worktrees_of(primary)
        if any(worktree.path.is_relative_to(folder) for folder in owned)
    ]


def create_worker_worktree(
    checkout: Path,
    worker_name: str,
    default_branch: str,
    *,
    base_ref: str | None = None,
    branch: str | None = None,
) -> WorkerSlot:
    """Provision an isolated linked worktree, branch, port block, env bundle, and slot lease."""
    primary = require_primary_checkout(checkout)
    _validate_worker_name(worker_name)
    worktrees_root = owned_worktree_folders(primary)[0]
    registry_path = slots_registry_path(worktrees_root)
    lock_path = slots_lock_path(worktrees_root)

    with acquire_file_lock(
        lock_path,
        owner=f"create-worktree:{worker_name}",
        timeout_seconds=SLOT_LOCK_TIMEOUT_SECONDS,
    ):
        worktree_path = worktrees_root / worker_name
        if worktree_path.exists():
            raise ValueError(f"Worktree path already exists: {worktree_path}")

        branch_name = branch or f"work/{worker_name}"
        if git_succeeds(primary, "show-ref", "--verify", "--quiet", f"refs/heads/{branch_name}"):
            raise ValueError(f"Local branch already exists: {branch_name}")

        if base_ref is None:
            resolved_base = _resolve_default_base_ref(primary, default_branch)
        elif not git_succeeds(primary, "rev-parse", "--verify", "--quiet", base_ref):
            raise ValueError(f"Base revision does not exist: {base_ref}")
        else:
            resolved_base = base_ref

        leases = _reconcile_slot_leases(primary, _load_slot_leases(registry_path))
        port, aux_ports = _allocate_port_block(_leased_ports(leases))

        worktrees_root.mkdir(parents=True, exist_ok=True)
        git(primary, "worktree", "add", "-b", branch_name, str(worktree_path), resolved_base)
        scratch_dir = worktrees_root / ".scratch" / worker_name
        data_dir = scratch_dir / "data"
        data_dir.mkdir(parents=True, exist_ok=True)

        resolved_worktree = worktree_path.resolve()
        resolved_scratch = scratch_dir.resolve()
        resolved_data = data_dir.resolve()
        compose_project = sanitize_compose_project(primary.name, worker_name)
        env_file = resolved_scratch / "slot.env"
        _write_slot_env(
            env_file,
            port=port,
            aux_ports=aux_ports,
            scratch_dir=resolved_scratch,
            data_dir=resolved_data,
            compose_project=compose_project,
            worktree_path=resolved_worktree,
            branch_name=branch_name,
        )

        slot = WorkerSlot(
            name=worker_name,
            path=resolved_worktree,
            branch=branch_name,
            base_ref=resolved_base,
            port=port,
            scratch_dir=resolved_scratch,
            aux_ports=aux_ports,
            compose_project=compose_project,
            env_file=env_file,
        )
        leases[worker_name] = slot.as_dict()
        _save_slot_leases(registry_path, leases)
        return slot


def stale_worktree_decisions(checkout: Path, default_branch: str, minimum_age_days: float,
                             now_seconds: float | None = None,
                             merged_pull_request_heads: frozenset[str] = frozenset()) -> list[WorktreeDecision]:
    checkout = require_primary_checkout(checkout)
    now_seconds = time.time() if now_seconds is None else now_seconds
    base_ref = f"origin/{default_branch}"
    return [decide(checkout, worktree, base_ref, minimum_age_days, now_seconds, merged_pull_request_heads)
            for worktree in linked_worktrees_of(checkout)]


def remove_worktree(checkout: Path, worktree: LinkedWorktree, default_branch: str) -> str:
    """Removes one stale worktree, its scratch folder, slot lease, and local branch; returns what was done."""
    removal = subprocess.run(["git", "worktree", "remove", "--force", str(worktree.path)], cwd=checkout,
                             capture_output=True, text=True, encoding="utf-8", timeout=REMOVE_TIMEOUT_SECONDS,
                             check=False)
    if removal.returncode and worktree.path.exists():
        long_path = f"\\\\?\\{worktree.path}" if os.name == "nt" else str(worktree.path)
        shutil.rmtree(long_path)
    git(checkout, "worktree", "prune")
    scratch_dir = worktree.path.parent / ".scratch" / worktree.path.name
    if scratch_dir.exists():
        shutil.rmtree(scratch_dir, ignore_errors=True)
    _release_slot_lease(worktree.path.parent, worktree.path, worktree.path.name)
    if worktree.branch and worktree.branch != default_branch:
        git(checkout, "branch", "-D", worktree.branch)
        return f"removed worktree and branch {worktree.branch}"
    return "removed worktree"


def remove_worker_worktree(
    checkout: Path,
    worker_name: str,
    default_branch: str,
    *,
    force: bool = False,
) -> str:
    """Remove a named worker worktree after verifying it is clean and merged unless forced."""
    primary = require_primary_checkout(checkout)
    _validate_worker_name(worker_name)
    worktrees = list_worker_worktrees(primary)
    worktree = next((item for item in worktrees if item.path.name == worker_name), None)
    if worktree is None:
        raise ValueError(f"Worker worktree not found: {worker_name}")

    if not force:
        if worktree.is_locked:
            raise ValueError(
                f"Refusing to remove locked worktree '{worker_name}'; pass --force to unlock and remove."
            )
        if worktree.path.is_dir():
            status_lines = git(worktree.path, "status", "--porcelain", "--untracked-files=all").splitlines()
            untracked_files = [line[3:] for line in status_lines if line.startswith("??")]
            if untracked_files:
                raise ValueError(
                    f"Refusing to remove worktree '{worker_name}': {len(untracked_files)} untracked file(s), "
                    f"e.g. {untracked_files[0]}"
                )
            if (
                git(worktree.path, "diff", "HEAD", "--ignore-cr-at-eol", "--name-only")
                or git(worktree.path, "diff", "--cached", "--ignore-cr-at-eol", "--name-only")
            ):
                raise ValueError(f"Refusing to remove worktree '{worker_name}': tracked changes present")
        base_ref = _resolve_default_base_ref(primary, default_branch)
        if not is_contained_in(primary, worktree.head, base_ref):
            raise ValueError(
                f"Refusing to remove worktree '{worker_name}': HEAD {worktree.head[:7]} is not merged into {base_ref}"
            )
    elif worktree.is_locked:
        git(primary, "worktree", "unlock", str(worktree.path))

    return remove_worktree(primary, worktree, default_branch)
