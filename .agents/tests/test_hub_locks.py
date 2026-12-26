import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from hub_locks import (
    HubLockError,
    _reclaim_stale_lock,
    acquire_file_lock,
    hub_publish_lock_path,
    list_staged_specs,
    promote_staged_spec,
    read_lock_record,
    staging_directory_of,
)
from project_registry_fixture import write_project_registry
from spec_fixture import reviewed_spec


class HubLocksTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "builder"
        self.root.mkdir()
        (self.root / ".git").mkdir()
        write_project_registry(self.root, active=("sample-app",))

    def test_acquire_and_release_lock_and_reject_concurrent_owner(self):
        lock_path = hub_publish_lock_path(self.root)
        with acquire_file_lock(lock_path, owner="manager-a", timeout_seconds=0.0) as record:
            self.assertEqual("manager-a", record.owner)
            self.assertTrue(lock_path.is_file())
            with self.assertRaisesRegex(HubLockError, "manager-a"):
                with acquire_file_lock(lock_path, owner="manager-b", timeout_seconds=0.0):
                    pass
        self.assertFalse(lock_path.exists())

    def test_reclaims_stale_lock_and_token_guard_prevents_stale_release(self):
        lock_path = hub_publish_lock_path(self.root)
        now = [1000.0]

        def clock() -> float:
            return now[0]

        with acquire_file_lock(
            lock_path,
            owner="slow-owner",
            timeout_seconds=0.0,
            stale_after_seconds=10.0,
            clock=clock,
        ):
            now[0] = 1020.0
            with acquire_file_lock(
                lock_path,
                owner="new-owner",
                timeout_seconds=0.0,
                stale_after_seconds=10.0,
                clock=clock,
            ) as new_record:
                self.assertEqual("new-owner", new_record.owner)
                # Simulate slow-owner exiting while new-owner still holds the lock:
                # verify lock stays intact when exiting inner context normally.
                self.assertEqual(new_record.token, read_lock_record(lock_path).token)
            # Re-acquire lock under another owner while slow-owner is still in its context,
            # then let slow-owner exit and verify the active lock is NOT deleted.
            lock_path.write_text(
                json.dumps({"owner": "holder-c", "pid": 99999, "token": "keep-me", "acquired_at": 1025.0}),
                encoding="utf-8",
            )
        remaining = read_lock_record(lock_path)
        self.assertIsNotNone(remaining)
        self.assertEqual("keep-me", remaining.token)

    def test_promote_staged_spec_validates_locks_and_refuses_overwrite_or_escape(self):
        staging_dir = staging_directory_of(self.root)
        staging_dir.mkdir(parents=True)
        staged_name = "2026-12-26-11-36-sample-app-parallel-test.md"
        staged_file = staging_dir / staged_name
        spec_text = reviewed_spec("a" * 40, project="sample-app", mode="native | Docs only.")
        staged_file.write_text(spec_text, encoding="utf-8")

        self.assertEqual([staged_file], list_staged_specs(self.root))

        # Outside staging path must fail.
        outside = self.root / staged_name
        outside.write_text(spec_text, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must live directly inside"):
            promote_staged_spec(self.root, outside)

        # Held hub lock blocks promotion.
        with acquire_file_lock(hub_publish_lock_path(self.root), owner="busy-publisher"):
            with self.assertRaisesRegex(HubLockError, "busy-publisher"):
                promote_staged_spec(self.root, staged_file, owner="manager-a", timeout_seconds=0.0)

        # Valid promotion moves staged spec into docs/specs/.
        promoted = promote_staged_spec(self.root, staged_file, owner="manager-a")
        self.assertEqual(self.root / "docs" / "specs" / staged_name, promoted)
        self.assertTrue(promoted.is_file())
        self.assertFalse(staged_file.exists())
        self.assertEqual([], list_staged_specs(self.root))

        # Refuses overwrite if destination already exists.
        staged_file.write_text(spec_text, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
            promote_staged_spec(self.root, staged_file, owner="manager-a")
        self.assertTrue(staged_file.is_file())

    def test_delayed_stale_reclaim_cannot_displace_freshly_acquired_lock(self):
        lock_path = hub_publish_lock_path(self.root)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        now = [500.0]

        def clock() -> float:
            return now[0]

        # Contender A acquires a fresh lock after a stale lock with token "stale-tok" was already replaced.
        with acquire_file_lock(
            lock_path,
            owner="contender-a",
            timeout_seconds=0.0,
            stale_after_seconds=300.0,
            clock=clock,
        ) as fresh_record:
            # Delayed Contender B attempts to reclaim using the stale token it previously observed.
            reclaimed = _reclaim_stale_lock(
                lock_path,
                expected_token="stale-tok",
                stale_after_seconds=300.0,
                clock=clock,
            )
            self.assertFalse(reclaimed)
            # Contender A's fresh lock remains intact and still blocks Contender B.
            current = read_lock_record(lock_path)
            self.assertIsNotNone(current)
            self.assertEqual(fresh_record.token, current.token)
            with self.assertRaisesRegex(HubLockError, "contender-a"):
                with acquire_file_lock(
                    lock_path,
                    owner="contender-b",
                    timeout_seconds=0.0,
                    stale_after_seconds=300.0,
                    clock=clock,
                ):
                    pass

        # A genuine matching stale token IS reclaimed cleanly.
        lock_path.write_text(
            json.dumps({"owner": "crashed", "pid": 12345, "token": "stale-tok", "acquired_at": 100.0}),
            encoding="utf-8",
        )
        self.assertTrue(
            _reclaim_stale_lock(
                lock_path,
                expected_token="stale-tok",
                stale_after_seconds=300.0,
                clock=clock,
            )
        )
        self.assertFalse(lock_path.exists())

    def test_list_staged_specs_is_read_only_without_git_directory(self):
        non_git = Path(self.temp.name).resolve() / "no-git"
        non_git.mkdir()
        self.assertEqual([], list_staged_specs(non_git))
        self.assertFalse((non_git / ".git").exists())


if __name__ == "__main__":
    unittest.main()
