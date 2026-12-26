"""Cross-platform atomic lockfiles and gitignored spec staging for Builder."""
from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
from pathlib import Path
import secrets
import time

from builder_hub import parse_dated_file
from change_spec import spec_metadata, validate_spec
from spoke_registry import require_active_project

DEFAULT_STALE_LOCK_SECONDS = 300.0
DEFAULT_POLL_INTERVAL_SECONDS = 0.05
TRANSIENT_READ_ATTEMPTS = 4
TRANSIENT_READ_DELAY_SECONDS = 0.015


class HubLockError(RuntimeError):
    """Raised when an atomic Builder lock cannot be acquired."""


@dataclass(frozen=True)
class LockRecord:
    owner: str
    pid: int
    token: str
    acquired_at: float

    def as_dict(self) -> dict[str, object]:
        return {
            "owner": self.owner,
            "pid": self.pid,
            "token": self.token,
            "acquired_at": self.acquired_at,
        }


def validate_lock_owner(raw_owner: str) -> str:
    owner = raw_owner.strip()
    if not owner:
        raise ValueError("Lock owner must not be blank.")
    return owner


def _parse_lock_record(raw_text: str) -> LockRecord | None:
    if not raw_text.strip():
        return None
    try:
        decoded = json.loads(raw_text)
    except json.JSONDecodeError:
        return None
    if not isinstance(decoded, dict):
        return None
    owner = decoded.get("owner")
    pid = decoded.get("pid")
    token = decoded.get("token")
    acquired_at = decoded.get("acquired_at")
    if (
        not isinstance(owner, str)
        or not owner.strip()
        or isinstance(pid, bool)
        or not isinstance(pid, int)
        or not isinstance(token, str)
        or not token.strip()
        or isinstance(acquired_at, bool)
        or not isinstance(acquired_at, (int, float))
    ):
        return None
    return LockRecord(
        owner=owner.strip(),
        pid=pid,
        token=token.strip(),
        acquired_at=float(acquired_at),
    )


def read_lock_record(
    lock_path: Path,
    *,
    sleeper: Callable[[float], None] = time.sleep,
) -> LockRecord | None:
    """Read lock metadata, retrying brief Windows sharing or half-write windows."""
    for attempt in range(TRANSIENT_READ_ATTEMPTS):
        try:
            raw_text = lock_path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return None
        except PermissionError:
            if attempt + 1 < TRANSIENT_READ_ATTEMPTS:
                sleeper(TRANSIENT_READ_DELAY_SECONDS)
                continue
            return None
        record = _parse_lock_record(raw_text)
        if record is not None:
            return record
        if attempt + 1 < TRANSIENT_READ_ATTEMPTS:
            sleeper(TRANSIENT_READ_DELAY_SECONDS)
    return None


def _lock_mtime_or_none(lock_path: Path) -> float | None:
    try:
        return lock_path.stat().st_mtime
    except FileNotFoundError:
        return None


def _unlink_with_retries(
    path: Path,
    *,
    sleeper: Callable[[float], None] = time.sleep,
) -> None:
    """Unlink a lockfile while tolerating brief Windows sharing PermissionError windows."""
    for attempt in range(TRANSIENT_READ_ATTEMPTS):
        try:
            path.unlink()
            return
        except FileNotFoundError:
            return
        except PermissionError:
            if attempt + 1 < TRANSIENT_READ_ATTEMPTS:
                sleeper(TRANSIENT_READ_DELAY_SECONDS)
                continue
            raise


def _reclaim_stale_lock(
    lock_path: Path,
    *,
    expected_token: str | None,
    stale_after_seconds: float,
    clock: Callable[[], float] = time.time,
    sleeper: Callable[[float], None] = time.sleep,
) -> bool:
    """Serialize stale-lock reclamation behind a guard file and verify token/age before moving it aside."""
    guard_path = lock_path.with_name(f"{lock_path.name}.reclaim")
    guard_descriptor: int | None = None
    for _ in range(2):
        try:
            guard_descriptor = os.open(str(guard_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            break
        except FileExistsError:
            guard_mtime = _lock_mtime_or_none(guard_path)
            if guard_mtime is not None and max(0.0, clock() - guard_mtime) >= stale_after_seconds:
                try:
                    _unlink_with_retries(guard_path, sleeper=sleeper)
                except PermissionError:
                    return False
                continue
            return False
    if guard_descriptor is None:
        return False

    try:
        os.close(guard_descriptor)
        current_record = read_lock_record(lock_path, sleeper=sleeper)
        current_mtime = _lock_mtime_or_none(lock_path)
        if current_record is None and current_mtime is None:
            return False
        if expected_token is not None:
            if current_record is None or current_record.token != expected_token:
                return False
        else:
            if current_record is not None:
                return False
            if current_mtime is None or max(0.0, clock() - current_mtime) < stale_after_seconds:
                return False

        reclaimed_path = lock_path.with_name(f"{lock_path.name}.stale.{os.getpid()}.{secrets.token_hex(6)}")
        try:
            os.replace(lock_path, reclaimed_path)
        except (FileNotFoundError, PermissionError):
            return False
        try:
            _unlink_with_retries(reclaimed_path, sleeper=sleeper)
        except PermissionError:
            return True
        return True
    finally:
        try:
            _unlink_with_retries(guard_path, sleeper=sleeper)
        except PermissionError:
            return False


def _release_lock_if_owned(
    lock_path: Path,
    expected_token: str,
    *,
    sleeper: Callable[[float], None] = time.sleep,
) -> None:
    record = read_lock_record(lock_path, sleeper=sleeper)
    if record is None or record.token != expected_token:
        return
    _unlink_with_retries(lock_path, sleeper=sleeper)


def _format_holder(record: LockRecord | None) -> str:
    if record is None:
        return "unknown owner (unreadable or initializing lockfile)"
    return f"owner={record.owner!r}, pid={record.pid}, acquired_at={record.acquired_at:.3f}"


@contextmanager
def acquire_file_lock(
    lock_path: Path,
    owner: str,
    *,
    timeout_seconds: float = 0.0,
    stale_after_seconds: float = DEFAULT_STALE_LOCK_SECONDS,
    poll_interval_seconds: float = DEFAULT_POLL_INTERVAL_SECONDS,
    clock: Callable[[], float] = time.time,
    sleeper: Callable[[float], None] = time.sleep,
) -> Iterator[LockRecord]:
    """Acquire an exclusive atomic lockfile and release it only if our token still owns it."""
    validated_owner = validate_lock_owner(owner)
    if timeout_seconds < 0:
        raise ValueError("timeout_seconds must be zero or positive.")
    if stale_after_seconds <= 0:
        raise ValueError("stale_after_seconds must be positive.")
    if poll_interval_seconds <= 0:
        raise ValueError("poll_interval_seconds must be positive.")

    resolved_lock = lock_path.expanduser().resolve()
    resolved_lock.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(16)
    deadline = clock() + timeout_seconds

    while True:
        now = clock()
        record = LockRecord(owner=validated_owner, pid=os.getpid(), token=token, acquired_at=now)
        try:
            descriptor = os.open(str(resolved_lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            existing = read_lock_record(resolved_lock, sleeper=sleeper)
            mtime = _lock_mtime_or_none(resolved_lock)
            if existing is None and mtime is None:
                continue
            reference_time = existing.acquired_at if existing is not None else (mtime if mtime is not None else now)
            age_seconds = max(0.0, now - reference_time)
            if age_seconds >= stale_after_seconds and _reclaim_stale_lock(
                resolved_lock,
                expected_token=existing.token if existing is not None else None,
                stale_after_seconds=stale_after_seconds,
                clock=clock,
                sleeper=sleeper,
            ):
                continue
            remaining = deadline - clock()
            if remaining <= 0:
                raise HubLockError(
                    f"Lock {resolved_lock} is already held ({_format_holder(existing)})."
                )
            sleeper(min(poll_interval_seconds, remaining))
            continue

        lock_written = False
        try:
            try:
                lock_file = os.fdopen(descriptor, "w", encoding="utf-8")
            except OSError:
                os.close(descriptor)
                raise
            with lock_file:
                lock_file.write(json.dumps(record.as_dict(), sort_keys=True) + "\n")
                lock_file.flush()
            lock_written = True
            yield record
            return
        finally:
            if lock_written:
                _release_lock_if_owned(resolved_lock, token, sleeper=sleeper)
            else:
                _unlink_with_retries(resolved_lock, sleeper=sleeper)


def git_directory_of(builder_root: Path) -> Path:
    """Return the primary repository's .git directory; refuse missing or linked roots."""
    resolved_root = builder_root.expanduser().resolve()
    git_dir = resolved_root / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        raise ValueError(f"Primary Builder .git directory not found at {git_dir}")
    return git_dir


def hub_publish_lock_path(builder_root: Path) -> Path:
    return git_directory_of(builder_root) / "builder-locks" / "hub-publish.lock"


def staging_directory_of(builder_root: Path) -> Path:
    return git_directory_of(builder_root) / "builder-staging"


def list_staged_specs(builder_root: Path) -> list[Path]:
    """List staged spec Markdown files read-only without creating .git or staging folders."""
    resolved_root = builder_root.expanduser().resolve()
    git_dir = resolved_root / ".git"
    if git_dir.is_symlink() or not git_dir.is_dir():
        return []
    staging_dir = git_dir / "builder-staging"
    if not staging_dir.is_dir():
        return []
    return sorted(path for path in staging_dir.iterdir() if path.is_file() and path.suffix == ".md")


def promote_staged_spec(
    builder_root: Path,
    staged_path: Path,
    *,
    owner: str = "spec-promoter",
    timeout_seconds: float = 0.0,
) -> Path:
    """Validate a staged spec inside .git/builder-staging/ and move it into docs/specs/ under lock."""
    resolved_root = builder_root.expanduser().resolve()
    staging_dir = staging_directory_of(resolved_root).resolve()
    raw_staged = staged_path.expanduser()
    candidate_staged = raw_staged if raw_staged.is_absolute() else (resolved_root / raw_staged)
    if candidate_staged.is_symlink():
        raise ValueError(f"Refusing symlinked staged spec: {candidate_staged}")
    resolved_staged = candidate_staged.resolve()
    if not resolved_staged.is_relative_to(staging_dir) or resolved_staged.parent != staging_dir:
        raise ValueError(f"Staged spec must live directly inside {staging_dir}: {staged_path}")
    if not resolved_staged.is_file():
        raise ValueError(f"Staged spec does not exist: {resolved_staged}")

    specs_dir = resolved_root / "docs" / "specs"
    target_path = specs_dir / resolved_staged.name
    dated = parse_dated_file(target_path)
    if dated is None:
        raise ValueError(f"Staged spec filename does not match dated spec naming: {resolved_staged.name}")

    spec_text = resolved_staged.read_text(encoding="utf-8")
    validation_errors = validate_spec(spec_text, target_path)
    if validation_errors:
        raise ValueError("\n".join(validation_errors))

    metadata = spec_metadata(spec_text, target_path)
    project_slug = metadata["Project"]
    require_active_project(resolved_root, project_slug)
    expected_prefix = f"{project_slug}-"
    if not dated.slug.startswith(expected_prefix):
        raise ValueError(
            f"Staged spec filename slug {dated.slug!r} must start with project prefix {expected_prefix!r}."
        )

    lock_path = hub_publish_lock_path(resolved_root)
    with acquire_file_lock(lock_path, owner=owner, timeout_seconds=timeout_seconds):
        specs_dir.mkdir(parents=True, exist_ok=True)
        try:
            descriptor = os.open(str(target_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError as cause:
            raise ValueError(f"Refusing to overwrite existing spec: {target_path}") from cause
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as target_file:
                target_file.write(spec_text)
        except OSError:
            if target_path.exists():
                target_path.unlink()
            raise
        resolved_staged.unlink()
    return target_path
