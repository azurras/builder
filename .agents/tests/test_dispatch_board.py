import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from dispatch_board import (
    ACTIVE_STATUSES,
    SUMMARY_MAX_LENGTH,
    DispatchAssignment,
    assign_work,
    clear_finished_assignments,
    dispatch_ledger_path,
    load_dispatch_assignments,
    paths_overlap,
    update_assignment,
)
from project_registry_fixture import write_project_registry

BOARD_CLI = ROOT / ".agents/skills/chief-of-staff/scripts/chief_of_staff_board.py"


class DispatchBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name).resolve()
        self.root = self.workspace / "builder"
        self.root.mkdir()
        (self.root / ".git").mkdir()
        write_project_registry(self.root, active=("site-dev", "api-core"), retired=("old-app",))

    def test_paths_overlap_handles_prefixes_whole_tree_and_normalization(self):
        self.assertTrue(paths_overlap((), ("src/auth/login.py",)))
        self.assertTrue(paths_overlap(("src/auth/login.py",), ()))
        self.assertTrue(paths_overlap((".",), ("src/auth/login.py",)))
        self.assertTrue(paths_overlap(("*",), ("src/auth/login.py",)))
        self.assertTrue(paths_overlap(("./",), ("src/auth/login.py",)))
        self.assertTrue(paths_overlap(("src/auth",), ("src/auth/login.py",)))
        self.assertTrue(paths_overlap(("src/auth/login.py",), ("src/auth",)))
        self.assertTrue(paths_overlap(("./src/auth/",), ("src\\auth\\login.py",)))
        self.assertFalse(paths_overlap(("src/auth",), ("src/auth2/x.py",)))
        self.assertFalse(paths_overlap(("src/auth2/x.py",), ("src/auth",)))
        self.assertFalse(paths_overlap(("src/a.py",), ("src/b.py",)))

        with self.assertRaisesRegex(ValueError, r"\.\."):
            paths_overlap(("../outside.py",), ("src/a.py",))
        with self.assertRaisesRegex(ValueError, "relative"):
            paths_overlap(("/etc/passwd",), ("src/a.py",))

    def test_parent_child_tree_allows_distinct_worktrees_and_disjoint_owned_paths(self):
        mgr_wt = self.workspace / "wt-mgr"
        worker_wt_a = self.workspace / "wt-worker-a"
        worker_wt_b = self.workspace / "wt-worker-b"

        manager = assign_work(
            self.root,
            assignment_id="mgr-site",
            role="manager",
            project="site-dev",
            parent_id="chief-of-staff",
            worktree_path=str(mgr_wt),
            branch="feat/auth",
            summary="Coordinate site-dev auth work",
            now_iso="2026-12-26T18:00:00Z",
        )
        self.assertEqual("write", manager.access)
        self.assertEqual("chief-of-staff", manager.parent_id)

        worker_auth = assign_work(
            self.root,
            assignment_id="worker-auth",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            worktree_path=str(worker_wt_a),
            branch="feat/auth",
            owned_paths=("./src/auth/",),
            summary="Implement auth login",
            now_iso="2026-12-26T18:01:00Z",
        )
        self.assertEqual(("src/auth",), worker_auth.owned_paths)

        worker_auth2 = assign_work(
            self.root,
            assignment_id="worker-auth2",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            worktree_path=str(worker_wt_a),
            branch="feat/auth",
            owned_paths=("src/auth2/x.py",),
            summary="Update auth2 module",
            now_iso="2026-12-26T18:02:00Z",
        )
        self.assertEqual(("src/auth2/x.py",), worker_auth2.owned_paths)

        worker_other_branch = assign_work(
            self.root,
            assignment_id="worker-docs",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            worktree_path=str(worker_wt_b),
            branch="feat/docs",
            summary="Whole-tree docs branch",
            now_iso="2026-12-26T18:03:00Z",
        )
        self.assertEqual((), worker_other_branch.owned_paths)

        loaded = load_dispatch_assignments(self.root)
        self.assertEqual(
            ["mgr-site", "worker-auth", "worker-auth2", "worker-docs"],
            [item.assignment_id for item in loaded],
        )

    def test_rejects_duplicate_ids_and_overlapping_active_write_scopes(self):
        wt_one = self.workspace / "wt-1"
        wt_two = self.workspace / "wt-2"

        assign_work(
            self.root,
            assignment_id="worker-a",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            worktree_path=str(wt_one),
            branch="feat/auth",
            owned_paths=("src/auth",),
            now_iso="2026-12-26T18:00:00Z",
        )

        # Duplicate ID rejected.
        with self.assertRaisesRegex(ValueError, "Duplicate assignment id"):
            assign_work(
                self.root,
                assignment_id="worker-a",
                role="worker",
                project="api-core",
                worktree_path=str(wt_two),
                branch="feat/other",
                now_iso="2026-12-26T18:01:00Z",
            )

        # Same worktree + directory prefix overlap rejected.
        with self.assertRaisesRegex(ValueError, "shared worktree"):
            assign_work(
                self.root,
                assignment_id="worker-b",
                role="worker",
                project="site-dev",
                parent_id="mgr-site",
                worktree_path=str(wt_one),
                branch="feat/other-branch",
                owned_paths=("src/auth/login.py",),
                now_iso="2026-12-26T18:02:00Z",
            )

        # Same worktree + whole-tree ownership rejected.
        with self.assertRaisesRegex(ValueError, "shared worktree"):
            assign_work(
                self.root,
                assignment_id="worker-whole",
                role="worker",
                project="site-dev",
                parent_id="mgr-site",
                worktree_path=str(wt_one),
                branch="feat/another",
                owned_paths=("*",),
                now_iso="2026-12-26T18:03:00Z",
            )

        # Same (project, branch) across sibling workers in distinct worktrees with overlap rejected.
        with self.assertRaisesRegex(ValueError, "shared project/branch"):
            assign_work(
                self.root,
                assignment_id="worker-sibling",
                role="worker",
                project="site-dev",
                parent_id="mgr-site",
                worktree_path=str(wt_two),
                branch="feat/auth",
                owned_paths=("src/auth/session.py",),
                now_iso="2026-12-26T18:04:00Z",
            )

        # Non-overlapping prefix on same worktree and branch is allowed.
        non_overlapping = assign_work(
            self.root,
            assignment_id="worker-auth2",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            worktree_path=str(wt_one),
            branch="feat/auth",
            owned_paths=("src/auth2/x.py",),
            now_iso="2026-12-26T18:05:00Z",
        )
        self.assertEqual("worker-auth2", non_overlapping.assignment_id)

    def test_rejects_overlapping_project_writes_when_worktree_or_branch_omitted(self):
        # Omitted worktree and branch on same project with overlapping path must collide.
        assign_work(
            self.root,
            assignment_id="builder-w1",
            role="worker",
            project="builder",
            owned_paths=("AGENTS.md",),
            now_iso="2026-12-26T18:00:00Z",
        )
        with self.assertRaisesRegex(ValueError, "shared project"):
            assign_work(
                self.root,
                assignment_id="builder-w2",
                role="worker",
                project="builder",
                owned_paths=("AGENTS.md",),
                now_iso="2026-12-26T18:01:00Z",
            )

        # Mixed specified and omitted worktree/branch on same project with overlap must collide.
        wt_main = self.workspace / "builder-primary"
        assign_work(
            self.root,
            assignment_id="site-w1",
            role="worker",
            project="site-dev",
            worktree_path=str(wt_main),
            branch="main",
            owned_paths=("src/app.py",),
            now_iso="2026-12-26T18:02:00Z",
        )
        with self.assertRaisesRegex(ValueError, "shared project"):
            assign_work(
                self.root,
                assignment_id="site-w2",
                role="worker",
                project="site-dev",
                owned_paths=("src/app.py",),
                now_iso="2026-12-26T18:03:00Z",
            )

        # Valid disjoint-path control on same project without worktree/branch succeeds.
        disjoint = assign_work(
            self.root,
            assignment_id="builder-w-disjoint",
            role="worker",
            project="builder",
            owned_paths=("README.md",),
            now_iso="2026-12-26T18:04:00Z",
        )
        self.assertEqual("builder-w-disjoint", disjoint.assignment_id)

        # Updating a Manager's worktree and branch later succeeds and enforces collisions.
        wt_mgr = self.workspace / "wt-mgr-late"
        assign_work(
            self.root,
            assignment_id="mgr-late",
            role="manager",
            project="api-core",
            parent_id="chief-of-staff",
            now_iso="2026-12-26T18:05:00Z",
        )
        updated = update_assignment(
            self.root,
            "mgr-late",
            worktree_path=str(wt_mgr),
            branch="work/mgr-late",
            now_iso="2026-12-26T18:06:00Z",
        )
        self.assertEqual("work/mgr-late", updated.branch)
        self.assertTrue(updated.worktree_path.endswith("wt-mgr-late"))

    def test_concurrent_read_only_assignments_never_collide(self):
        wt_one = self.workspace / "wt-shared"
        writer = assign_work(
            self.root,
            assignment_id="worker-writer",
            role="worker",
            project="site-dev",
            worktree_path=str(wt_one),
            branch="feat/shared",
            now_iso="2026-12-26T18:00:00Z",
        )
        self.assertEqual("write", writer.access)

        reviewer = assign_work(
            self.root,
            assignment_id="rev-1",
            role="reviewer",
            project="site-dev",
            parent_id="worker-writer",
            worktree_path=str(wt_one),
            branch="feat/shared",
            now_iso="2026-12-26T18:01:00Z",
        )
        self.assertEqual("read-only", reviewer.access)

        researcher = assign_work(
            self.root,
            assignment_id="res-1",
            role="researcher",
            project="site-dev",
            worktree_path=str(wt_one),
            branch="feat/shared",
            now_iso="2026-12-26T18:02:00Z",
        )
        self.assertEqual("read-only", researcher.access)

        read_only_worker = assign_work(
            self.root,
            assignment_id="worker-ro",
            role="worker",
            access="read-only",
            project="site-dev",
            worktree_path=str(wt_one),
            branch="feat/shared",
            now_iso="2026-12-26T18:03:00Z",
        )
        self.assertEqual("read-only", read_only_worker.access)

    def test_validation_rejects_bad_inputs_and_malformed_ledger(self):
        with self.assertRaisesRegex(ValueError, "Invalid assignment id"):
            assign_work(self.root, assignment_id="Bad_ID!", role="worker", project="builder")
        with self.assertRaisesRegex(ValueError, "Invalid role"):
            assign_work(self.root, assignment_id="w-1", role="captain", project="builder")
        with self.assertRaisesRegex(ValueError, "Invalid access"):
            assign_work(self.root, assignment_id="w-1", role="worker", access="admin", project="builder")
        with self.assertRaisesRegex(ValueError, "Invalid status"):
            assign_work(self.root, assignment_id="w-1", role="worker", status="unknown", project="builder")
        with self.assertRaisesRegex(ValueError, "Unknown project"):
            assign_work(self.root, assignment_id="w-1", role="worker", project="ghost")
        with self.assertRaisesRegex(ValueError, "retired"):
            assign_work(self.root, assignment_id="w-1", role="worker", project="old-app")
        with self.assertRaisesRegex(ValueError, "exceeds 240"):
            assign_work(
                self.root,
                assignment_id="w-1",
                role="worker",
                project="builder",
                summary="x" * (SUMMARY_MAX_LENGTH + 1),
            )
        with self.assertRaisesRegex(ValueError, "own parent"):
            assign_work(
                self.root,
                assignment_id="w-1",
                role="worker",
                parent_id="w-1",
                project="builder",
            )
        with self.assertRaisesRegex(ValueError, "missing required field"):
            DispatchAssignment.from_dict({"assignment_id": "w-1"})

        ledger = dispatch_ledger_path(self.root)
        ledger.write_text("{not-json", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "not valid JSON"):
            load_dispatch_assignments(self.root)

        ledger.write_text(json.dumps({"version": 1, "assignments": [{"assignment_id": "BAD"}]}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, r"assignments\[0\] is invalid"):
            load_dispatch_assignments(self.root)

    def test_status_transitions_reactivation_guard_and_clear_finished(self):
        wt_one = self.workspace / "wt-lifecycle"
        assign_work(
            self.root,
            assignment_id="mgr-a",
            role="manager",
            project="site-dev",
            parent_id="chief-of-staff",
            worktree_path=str(wt_one),
            branch="feat/a",
            owned_paths=("src/a.py",),
            status="queued",
            now_iso="2026-12-26T18:00:00Z",
        )
        updated = update_assignment(
            self.root,
            "mgr-a",
            status="publish_ready",
            candidate_sha="a" * 40,
            pr_url="https://github.com/example/site/pull/42",
            spec_path="docs/specs/2026-12-26-18-00-site-dev-a.md",
            summary="Ready for hub publication",
            now_iso="2026-12-26T18:10:00Z",
        )
        self.assertEqual("publish_ready", updated.status)
        self.assertEqual("a" * 40, updated.candidate_sha)
        self.assertEqual("https://github.com/example/site/pull/42", updated.pr_url)
        self.assertEqual("2026-12-26T18:10:00Z", updated.updated_at)

        completed = update_assignment(
            self.root,
            "mgr-a",
            status="complete",
            now_iso="2026-12-26T18:15:00Z",
        )
        self.assertEqual("complete", completed.status)

        # Finished assignment no longer blocks a new active writer on the same scope.
        assign_work(
            self.root,
            assignment_id="mgr-b",
            role="manager",
            project="site-dev",
            parent_id="chief-of-staff",
            worktree_path=str(wt_one),
            branch="feat/a",
            owned_paths=("src/a.py",),
            status="active",
            now_iso="2026-12-26T18:16:00Z",
        )

        # Re-activating mgr-a while mgr-b holds the same write scope is rejected.
        with self.assertRaisesRegex(ValueError, "Write scope collision"):
            update_assignment(
                self.root,
                "mgr-a",
                status="active",
                now_iso="2026-12-26T18:17:00Z",
            )

        assign_work(
            self.root,
            assignment_id="worker-failed",
            role="worker",
            project="api-core",
            status="failed",
            now_iso="2026-12-26T18:18:00Z",
        )
        assign_work(
            self.root,
            assignment_id="worker-blocked",
            role="worker",
            project="api-core",
            status="blocked",
            now_iso="2026-12-26T18:19:00Z",
        )

        removed = clear_finished_assignments(self.root)
        self.assertEqual(["mgr-a", "worker-failed"], [item.assignment_id for item in removed])
        remaining = load_dispatch_assignments(self.root)
        self.assertEqual(["mgr-b", "worker-blocked"], [item.assignment_id for item in remaining])
        self.assertTrue(all(item.status in ACTIVE_STATUSES for item in remaining))

    def test_status_is_strictly_read_only_without_git_directory(self):
        no_git_root = self.workspace / "no-git"
        no_git_root.mkdir()
        self.assertEqual([], load_dispatch_assignments(no_git_root))
        self.assertFalse((no_git_root / ".git").exists())

        status_run = subprocess.run(
            [sys.executable, "-B", str(BOARD_CLI), "status", "--root", str(no_git_root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, status_run.returncode, status_run.stderr)
        self.assertEqual({"assignments": []}, json.loads(status_run.stdout))
        self.assertFalse((no_git_root / ".git").exists())

    def test_board_cli_end_to_end_commands(self):
        wt_path = self.workspace / "wt-cli"

        assign_run = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "--root", str(self.root),
                "assign",
                "--id", "mgr-cli",
                "--role", "manager",
                "--project", "site-dev",
                "--parent", "chief-of-staff",
                "--worktree", str(wt_path),
                "--branch", "feat/cli",
                "--own", "src/a.py", "src/b.py",
                "--summary", "CLI test manager",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, assign_run.returncode, assign_run.stderr)
        self.assertIn("Assigned mgr-cli", assign_run.stdout)

        # Overlapping write fails via CLI with non-zero exit code.
        collide_run = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "assign",
                "--root", str(self.root),
                "--id", "worker-collide",
                "--role", "worker",
                "--project", "site-dev",
                "--worktree", str(wt_path),
                "--branch", "feat/cli",
                "--own", "src/a.py",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, collide_run.returncode)
        self.assertIn("Write scope collision", collide_run.stderr)

        # Add a second project assignment and test update/complete/fail/status filters/clear-finished.
        assign_two = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "assign",
                "--root", str(self.root),
                "--id", "rev-api",
                "--role", "reviewer",
                "--project", "api-core",
                "--summary", "Review api-core diff",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, assign_two.returncode, assign_two.stderr)

        update_run = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "update",
                "--root", str(self.root),
                "--id", "mgr-cli",
                "--status", "publish_ready",
                "--candidate", "b" * 40,
                "--pr-url", "https://github.com/example/site/pull/9",
                "--spec", "docs/specs/2026-12-26-18-00-site-dev-cli.md",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, update_run.returncode, update_run.stderr)

        fail_run = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "fail",
                "--root", str(self.root),
                "--id", "rev-api",
                "--summary", "Blocked by lint failure",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, fail_run.returncode, fail_run.stderr)

        filtered_json = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "status",
                "--root", str(self.root),
                "--project", "site-dev",
                "--active-only",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, filtered_json.returncode, filtered_json.stderr)
        payload = json.loads(filtered_json.stdout)
        self.assertEqual(["mgr-cli"], [item["assignment_id"] for item in payload["assignments"]])
        self.assertEqual(["src/a.py", "src/b.py"], payload["assignments"][0]["owned_paths"])

        md_run = subprocess.run(
            [sys.executable, "-B", str(BOARD_CLI), "status", "--root", str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, md_run.returncode, md_run.stderr)
        self.assertIn("# Chief of Staff Dispatch Board", md_run.stdout)
        self.assertIn("`mgr-cli`", md_run.stdout)
        self.assertIn("`rev-api`", md_run.stdout)

        complete_run = subprocess.run(
            [
                sys.executable, "-B", str(BOARD_CLI),
                "complete",
                "--root", str(self.root),
                "--id", "mgr-cli",
                "--summary", "Merged and published",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, complete_run.returncode, complete_run.stderr)

        clear_run = subprocess.run(
            [sys.executable, "-B", str(BOARD_CLI), "clear-finished", "--root", str(self.root)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, clear_run.returncode, clear_run.stderr)
        self.assertIn("Cleared 2 finished assignment(s).", clear_run.stdout)
        self.assertEqual([], load_dispatch_assignments(self.root))


if __name__ == "__main__":
    unittest.main()
