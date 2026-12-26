from __future__ import annotations

import importlib.util
import contextlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents" / "lib"))

from hub_locks import acquire_file_lock, hub_publish_lock_path, read_lock_record
from spec_fixture import reviewed_spec
from unittest.mock import patch


SCRIPT = ROOT / ".agents" / "skills" / "publish-builder-changes" / "scripts" / "publish_builder_changes.py"


def load_module():
    spec = importlib.util.spec_from_file_location("publish_builder_changes", SCRIPT)
    if spec is None or spec.loader is None:
        raise AssertionError(f"Unable to load {SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PublishBuilderChangesTests(unittest.TestCase):
    def test_uses_builder_remote(self) -> None:
        module = load_module()

        self.assertEqual(module.EXPECTED_REMOTE, "https://github.com/azurras/builder.git")


class CommitPushBehaviorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "builder"
        self.remote = Path(self.temp.name).resolve() / "origin.git"
        self.root.mkdir()
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Builder Test")
        self.git("config", "user.email", "builder@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("config", "core.hooksPath", str(Path(self.temp.name) / "no-hooks"))
        subprocess.run(["git", "init", "--bare", str(self.remote)], check=True, capture_output=True)
        self.git("remote", "add", "origin", str(self.remote))
        (self.root / "baseline.md").write_text("baseline\n", encoding="utf-8")
        (self.root / "spokes.json").write_text('{"spokes":[]}', encoding="utf-8")
        self.git("add", "baseline.md", "spokes.json")
        self.git("commit", "-m", "Baseline")
        self.git("push", "-u", "origin", "main")
        self.module = load_module()

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, capture_output=True, text=True
        ).stdout.strip()

    def invoke(self, *args: str) -> int:
        output = io.StringIO()
        with (
            patch.object(self.module, "EXPECTED_REMOTE", str(self.remote)),
            patch("sys.argv", [str(SCRIPT), "--root", str(self.root), *args]),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            try:
                return self.module.main()
            except SystemExit as error:
                return int(error.code)
            finally:
                self.output = output.getvalue()

    def test_commits_only_selected_literal_file(self) -> None:
        for name in ("chosen[1].md", "chosen1.md", "unrelated.md"):
            (self.root / name).write_text(name, encoding="utf-8")
        result = self.invoke("--commit-only", "--message", "Selected", "--path", "chosen[1].md")
        self.assertEqual(result, 0, self.output)
        self.assertEqual(self.git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD"), "chosen[1].md")
        self.assertIn("?? unrelated.md", self.git("status", "--short"))
        self.assertIn("?? chosen1.md", self.git("status", "--short"))

    def test_refuses_unrelated_staged_changes_without_mutating_index(self) -> None:
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        (self.root / "unrelated.md").write_text("unrelated", encoding="utf-8")
        self.git("add", "unrelated.md")
        before = self.git("write-tree")
        self.assertNotEqual(self.invoke("--commit-only", "--message", "Selected", "--path", "chosen.md"), 0)
        self.assertEqual(self.git("write-tree"), before)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "Baseline")

    def test_deleted_directory_cannot_expand_selection_or_mutate_index(self) -> None:
        folder = self.root / "nested"
        folder.mkdir()
        (folder / "one.md").write_text("one", encoding="utf-8")
        (folder / "two.md").write_text("two", encoding="utf-8")
        self.git("add", "nested")
        self.git("commit", "-m", "Nested baseline")
        (folder / "one.md").unlink()
        (folder / "two.md").unlink()
        folder.rmdir()
        before = self.git("write-tree")
        self.assertNotEqual(self.invoke("--message", "Too broad", "--path", "nested"), 0)
        self.assertEqual(self.git("write-tree"), before)

    def test_requires_selection_and_rejects_broad_or_outside_paths(self) -> None:
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        self.assertNotEqual(self.invoke("--message", "Missing selection"), 0)
        for selected in (".", "../outside.md", str(self.root / "chosen.md"), ".git/config", "missing.md"):
            with self.subTest(selected=selected):
                self.assertNotEqual(self.invoke("--message", "Invalid", "--path", selected), 0)
                self.assertEqual(self.git("diff", "--cached", "--name-only"), "")

    def test_dry_run_preserves_index_head_and_remote(self) -> None:
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        before = (self.git("write-tree"), self.git("rev-parse", "HEAD"), self.git("ls-remote", "origin", "refs/heads/main"))
        self.assertEqual(self.invoke("--message", "Preview", "--path", "chosen.md", "--dry-run"), 0)
        self.assertEqual((self.git("write-tree"), self.git("rev-parse", "HEAD"), self.git("ls-remote", "origin", "refs/heads/main")), before)

    def test_refuses_subdirectory_root(self) -> None:
        (self.root / "nested").mkdir()
        (self.root / "nested" / "chosen.md").write_text("selected", encoding="utf-8")
        output = io.StringIO()
        with (
            patch.object(self.module, "EXPECTED_REMOTE", str(self.remote)),
            patch("sys.argv", [str(SCRIPT), "--root", str(self.root / "nested"), "--message", "Nested", "--path", "chosen.md", "--dry-run"]),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            self.assertNotEqual(self.module.main(), 0)
        self.assertIn("not the repository top level", output.getvalue())

    def test_refuses_linked_worktree(self) -> None:
        linked = Path(self.temp.name).resolve() / "linked"
        self.git("worktree", "add", "-b", "linked", str(linked))
        output = io.StringIO()
        with (
            patch.object(self.module, "EXPECTED_REMOTE", str(self.remote)),
            patch("sys.argv", [str(SCRIPT), "--root", str(linked), "--push-only", "--dry-run"]),
            contextlib.redirect_stdout(output),
            contextlib.redirect_stderr(output),
        ):
            self.assertNotEqual(self.module.main(), 0)
        self.assertIn("linked worktree", output.getvalue())

    def test_selected_deletion_is_committed(self) -> None:
        (self.root / "baseline.md").unlink()
        self.assertEqual(self.invoke("--commit-only", "--message", "Delete selected", "--path", "baseline.md"), 0)
        self.assertEqual(self.git("ls-tree", "--name-only", "HEAD"), "spokes.json")

    def test_staged_rename_is_committed(self) -> None:
        self.git("mv", "baseline.md", "renamed.md")
        result = self.invoke("--commit-only", "--message", "Rename selected", "--path", "baseline.md", "--path", "renamed.md")
        self.assertEqual(result, 0, self.output)
        self.assertEqual(self.git("diff-tree", "--no-commit-id", "--name-status", "--no-renames", "-r", "HEAD"), "D\tbaseline.md\nA\trenamed.md")
        self.assertEqual(self.git("status", "--short"), "")

    def test_staged_removal_is_committed(self) -> None:
        self.git("rm", "-q", "baseline.md")
        result = self.invoke("--commit-only", "--message", "Remove selected", "--path", "baseline.md")
        self.assertEqual(result, 0, self.output)
        self.assertEqual(self.git("ls-tree", "--name-only", "HEAD"), "spokes.json")

    def test_dry_run_with_staged_deletion_changes_nothing(self) -> None:
        self.git("mv", "baseline.md", "renamed.md")
        before = (self.git("write-tree"), self.git("rev-parse", "HEAD"), self.git("ls-remote", "origin", "refs/heads/main"))
        result = self.invoke("--message", "Preview rename", "--path", "baseline.md", "--path", "renamed.md", "--dry-run")
        self.assertEqual(result, 0, self.output)
        self.assertEqual((self.git("write-tree"), self.git("rev-parse", "HEAD"), self.git("ls-remote", "origin", "refs/heads/main")), before)

    def prepare_candidate(self):
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        self.assertEqual(self.invoke("--commit-only", "--message", "Local", "--path", "chosen.md"), 0)
        spec = "docs/specs/2026-12-20-09-00-builder-footer.md"
        path = self.root / spec
        path.parent.mkdir(parents=True)
        path.write_text(reviewed_spec(self.git("rev-parse", "HEAD"), project="builder", mode="native | Text only."), encoding="utf-8")
        return spec

    def test_verification_report_is_a_delivery_record(self):
        report_path = "docs/verification-reports/2026-12-20-09-00-builder-footer.md"
        target = self.root / report_path
        target.parent.mkdir(parents=True)
        target.write_text("# Footer: Verification Report\n", encoding="utf-8")
        self.assertEqual(self.invoke("--message", "Report", "--path", report_path), 0, self.output)
        self.assertEqual(self.git("rev-parse", "origin/main"), self.git("rev-parse", "HEAD"))

    def test_missing_spec_blocks_both_publication_routes(self):
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        self.assertNotEqual(self.invoke("--message", "Missing", "--path", "chosen.md"), 0)
        self.assertIn("completed Builder spec", self.output)
        self.assertNotEqual(self.invoke("--push-only"), 0)
        self.assertEqual(self.git("rev-parse", "origin/main"), self.git("rev-parse", "HEAD~1"))

    def test_stale_candidate_cannot_be_published(self):
        spec = self.prepare_candidate()
        (self.root / "chosen.md").write_text("later", encoding="utf-8")
        self.assertNotEqual(self.invoke("--message", "Stale", "--path", spec, "--path", "chosen.md"), 0)
        self.assertIn("differs from the verified candidate", self.output)

    def test_runtime_spec_requires_the_local_report_on_retry_too(self):
        spec = self.prepare_candidate()
        text = reviewed_spec(self.git("rev-parse", "HEAD"), project="builder")
        (self.root / spec).write_text(text, encoding="utf-8")
        self.assertNotEqual(self.invoke("--message", "Missing proof", "--path", spec), 0)
        self.assertIn("requires --report", self.output)
        self.assertNotEqual(self.invoke("--push-only"), 0)
        self.assertIn("requires --report", self.output)

    def test_publish_verified_change(self):
        spec = self.prepare_candidate()
        self.assertEqual(self.invoke("--message", "Verified", "--path", spec), 0, self.output)
        self.assertEqual(self.git("rev-parse", "origin/main"), self.git("rev-parse", "HEAD"))

    def test_push_only_recovers_committed_change_after_failed_push(self) -> None:
        subprocess.run(["git", "--git-dir", str(self.remote), "config", "receive.denyCurrentBranch", "refuse"], check=True)
        subprocess.run(["git", "--git-dir", str(self.remote), "config", "core.bare", "false"], check=True)
        subprocess.run(["git", "--git-dir", str(self.remote), "symbolic-ref", "HEAD", "refs/heads/main"], check=True)
        spec = self.prepare_candidate()
        self.assertNotEqual(self.invoke("--message", "Recoverable", "--path", spec), 0)
        committed = self.git("rev-parse", "HEAD")
        self.assertEqual(self.git("log", "-1", "--format=%s"), "Recoverable")
        self.assertEqual(self.git("status", "--short"), "")
        subprocess.run(["git", "--git-dir", str(self.remote), "config", "core.bare", "true"], check=True)
        (self.root / "unrelated.md").write_text("leave alone", encoding="utf-8")
        self.git("add", "unrelated.md")
        before_index = self.git("write-tree")
        self.assertEqual(self.invoke("--push-only"), 0)
        self.assertEqual(self.git("rev-parse", "HEAD"), committed)
        self.assertEqual(self.git("write-tree"), before_index)
        self.assertEqual(self.git("ls-remote", "origin", "refs/heads/main").split()[0], committed)

    def test_active_hub_publish_lock_blocks_publish_while_dry_run_remains_read_only(self) -> None:
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        before_tree = self.git("write-tree")
        before_head = self.git("rev-parse", "HEAD")
        lock_path = hub_publish_lock_path(self.root)

        with acquire_file_lock(lock_path, owner="active-manager", timeout_seconds=0.0) as held_record:
            blocked_commit = self.invoke("--commit-only", "--message", "Blocked", "--path", "chosen.md")
            self.assertNotEqual(blocked_commit, 0)
            self.assertIn("active-manager", self.output)
            self.assertEqual(self.git("write-tree"), before_tree)
            self.assertEqual(self.git("rev-parse", "HEAD"), before_head)

            blocked_push = self.invoke("--push-only")
            self.assertNotEqual(blocked_push, 0)
            self.assertIn("active-manager", self.output)

            dry_run = self.invoke("--message", "Preview", "--path", "chosen.md", "--dry-run")
            self.assertEqual(dry_run, 0, self.output)
            current_record = read_lock_record(lock_path)
            self.assertIsNotNone(current_record)
            self.assertEqual(current_record.token, held_record.token)
            self.assertEqual(current_record.owner, "active-manager")

        self.assertFalse(lock_path.exists())

    def test_dry_run_does_not_create_lock_directory_or_file(self) -> None:
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        lock_path = hub_publish_lock_path(self.root)
        self.assertFalse(lock_path.parent.exists())

        result = self.invoke("--message", "Preview", "--path", "chosen.md", "--dry-run")
        self.assertEqual(result, 0, self.output)
        self.assertFalse(lock_path.exists())
        self.assertFalse(lock_path.parent.exists())

    def test_failed_runs_release_hub_publish_lock(self) -> None:
        lock_path = hub_publish_lock_path(self.root)
        (self.root / "chosen.md").write_text("selected", encoding="utf-8")
        (self.root / "unrelated.md").write_text("unrelated", encoding="utf-8")
        self.git("add", "unrelated.md")

        self.assertNotEqual(self.invoke("--commit-only", "--message", "Blocked by index", "--path", "chosen.md"), 0)
        self.assertFalse(lock_path.exists())

        self.git("reset", "-q", "HEAD", "--", "unrelated.md")
        self.assertNotEqual(self.invoke("--message", "Missing spec", "--path", "chosen.md"), 0)
        self.assertFalse(lock_path.exists())

        with acquire_file_lock(lock_path, owner="next-owner", timeout_seconds=0.0) as next_record:
            self.assertEqual(next_record.owner, "next-owner")
        self.assertFalse(lock_path.exists())


if __name__ == "__main__":
    unittest.main()
