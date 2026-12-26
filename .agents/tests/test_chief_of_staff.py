import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from chief_of_staff import build_digest_data, render_digest_markdown
from dispatch_board import assign_work, dispatch_ledger_path
from hub_locks import staging_directory_of
from spec_fixture import reviewed_spec
from spoke_worktrees import create_worker_worktree

DIGEST_CLI = ROOT / ".agents/skills/chief-of-staff/scripts/chief_of_staff_digest.py"
REPOSITORY = "https://github.com/example/site.dev.git"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout.strip()


class ChiefOfStaffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name).resolve()
        self.builder = self.workspace / "builder"
        self.builder.mkdir()
        self.spoke = self.workspace / "site.dev"
        self.spoke.mkdir()
        for args in (
            ("init", "-b", "main"),
            ("config", "user.name", "Fixture"),
            ("config", "user.email", "fixture@example.invalid"),
            ("config", "commit.gpgsign", "false"),
            ("remote", "add", "origin", REPOSITORY),
        ):
            git(self.spoke, *args)
        (self.spoke / "README.md").write_text("site\n", encoding="utf-8")
        git(self.spoke, "add", "README.md")
        git(self.spoke, "commit", "-m", "Base")
        git(self.spoke, "update-ref", "refs/remotes/origin/main", "main")

        self.corrupt_spoke = self.workspace / "corrupt.dev"
        self.corrupt_spoke.mkdir()
        (self.corrupt_spoke / "README.md").write_text("not a git repo\n", encoding="utf-8")

        (self.builder / "spokes.json").write_text(
            json.dumps({
                "spokes": [
                    {
                        "slug": "site-dev",
                        "name": "site.dev",
                        "repository": REPOSITORY,
                        "defaultBranch": "main",
                        "description": "Live spoke.",
                    },
                    {
                        "slug": "missing-spoke",
                        "name": "missing-spoke",
                        "repository": "https://github.com/example/missing.git",
                        "defaultBranch": "main",
                        "description": "Missing spoke.",
                    },
                    {
                        "slug": "corrupt-spoke",
                        "name": "corrupt.dev",
                        "repository": "https://github.com/example/corrupt.git",
                        "defaultBranch": "main",
                        "description": "Corrupt spoke.",
                    },
                ],
                "projects": [],
            }),
            encoding="utf-8",
        )
        (self.builder / "spokes.local.json").write_text(
            json.dumps({"site-dev": str(self.spoke), "corrupt-spoke": str(self.corrupt_spoke)}),
            encoding="utf-8",
        )

        specs_dir = self.builder / "docs/specs"
        specs_dir.mkdir(parents=True)
        base = reviewed_spec("a" * 40, project="builder", mode="native | Docs only.")
        for filename, status in (
            ("2026-12-20-10-00-builder-draft.md", "draft"),
            ("2026-12-20-10-01-builder-blocked.md", "blocked"),
            ("2026-12-20-10-02-builder-verified.md", "verified"),
            ("2026-12-20-10-03-builder-reviewed.md", "reviewed"),
            ("2026-12-20-10-04-builder-done.md", "complete"),
        ):
            content = base.replace("- **Status:** `complete`", f"- **Status:** `{status}`")
            (specs_dir / filename).write_text(content, encoding="utf-8")

    def test_digest_prioritizes_active_specs_and_handles_missing_and_corrupt_spokes(self):
        create_worker_worktree(self.spoke, "worker-one", "main")
        data = build_digest_data(self.builder)

        statuses = [item["status"] for item in data["active_queue"]]
        self.assertEqual(["blocked", "verified", "reviewed", "draft"], statuses)
        self.assertEqual(1, data["completed_count"])

        by_slug = {row["slug"]: row for row in data["spokes"]}
        self.assertEqual("present", by_slug["site-dev"]["state"])
        self.assertEqual(1, len(by_slug["site-dev"]["worktrees"]))
        self.assertEqual("worker-one", by_slug["site-dev"]["worktrees"][0]["name"])
        self.assertEqual("missing", by_slug["missing-spoke"]["state"])
        self.assertEqual("error", by_slug["corrupt-spoke"]["state"])
        self.assertTrue(by_slug["corrupt-spoke"]["error"])

        rendered = render_digest_markdown(data)
        self.assertIn("# Chief of Staff Daily Digest", rendered)
        self.assertIn("worker-one (work/worker-one)", rendered)
        self.assertIn("missing locally", rendered)
        self.assertIn("inspection error", rendered)

    def test_digest_cli_is_read_only_and_supports_markdown_and_json(self):
        before = {
            path.relative_to(self.builder): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.builder.rglob("*")
            if path.is_file()
        }
        md_run = subprocess.run(
            [sys.executable, "-B", str(DIGEST_CLI), "--root", str(self.builder)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, md_run.returncode, md_run.stderr)
        self.assertIn("# Chief of Staff Daily Digest", md_run.stdout)

        json_run = subprocess.run(
            [sys.executable, "-B", str(DIGEST_CLI), "--root", str(self.builder), "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(0, json_run.returncode, json_run.stderr)
        payload = json.loads(json_run.stdout)
        self.assertEqual(4, len(payload["active_queue"]))
        self.assertEqual(1, payload["completed_count"])
        self.assertEqual([], payload["active_assignments"])
        self.assertEqual([], payload["publish_queue"])
        self.assertEqual([], payload["staged_specs"])
        self.assertEqual("", payload["dispatch_error"])
        self.assertFalse((self.builder / ".git").exists())

        after = {
            path.relative_to(self.builder): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.builder.rglob("*")
            if path.is_file()
        }
        self.assertEqual(before, after)

    def test_digest_renders_dispatch_board_publish_queue_and_staged_specs_read_only(self):
        (self.builder / ".git").mkdir()
        assign_work(
            self.builder,
            assignment_id="mgr-site",
            role="manager",
            project="site-dev",
            parent_id="chief-of-staff",
            branch="feat/landing",
            status="active",
            summary="Coordinate landing page update",
            now_iso="2026-12-26T18:00:00Z",
        )
        assign_work(
            self.builder,
            assignment_id="mgr-ready",
            role="manager",
            project="builder",
            parent_id="chief-of-staff",
            spec_path="docs/specs/2026-12-26-18-00-builder-ready.md",
            candidate_sha="c" * 40,
            pr_url="https://github.com/example/builder/pull/12",
            status="publish_ready",
            summary="Waiting for serialized hub publication",
            now_iso="2026-12-26T18:05:00Z",
        )
        assign_work(
            self.builder,
            assignment_id="worker-done",
            role="worker",
            project="site-dev",
            parent_id="mgr-site",
            status="complete",
            summary="Finished task",
            now_iso="2026-12-26T18:06:00Z",
        )

        staging_dir = staging_directory_of(self.builder)
        staging_dir.mkdir(parents=True)
        (staging_dir / "2026-12-26-18-01-site-dev-staged.md").write_text("# Staged\n", encoding="utf-8")
        (staging_dir / "2026-12-26-18-02-builder-staged.md").write_text("# Staged 2\n", encoding="utf-8")

        before = {
            path.relative_to(self.builder): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.builder.rglob("*")
            if path.is_file()
        }

        md_run = subprocess.run(
            [sys.executable, "-B", str(DIGEST_CLI), "--root", str(self.builder)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, md_run.returncode, md_run.stderr)
        self.assertIn("## Active Dispatch Board", md_run.stdout)
        self.assertIn("`mgr-site`", md_run.stdout)
        self.assertIn("`mgr-ready`", md_run.stdout)
        self.assertNotIn("`worker-done`", md_run.stdout)
        self.assertIn("## Hub Publish Queue", md_run.stdout)
        self.assertIn("docs/specs/2026-12-26-18-00-builder-ready.md", md_run.stdout)
        self.assertIn("cccccccccccc", md_run.stdout)
        self.assertIn("## Staged Specs", md_run.stdout)
        self.assertIn("`2026-12-26-18-01-site-dev-staged.md`", md_run.stdout)
        self.assertIn("`2026-12-26-18-02-builder-staged.md`", md_run.stdout)

        json_run = subprocess.run(
            [sys.executable, "-B", str(DIGEST_CLI), "--root", str(self.builder), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, json_run.returncode, json_run.stderr)
        payload = json.loads(json_run.stdout)
        self.assertEqual(["mgr-site", "mgr-ready"], [item["assignment_id"] for item in payload["active_assignments"]])
        self.assertEqual(["mgr-ready"], [item["assignment_id"] for item in payload["publish_queue"]])
        self.assertEqual(
            [
                "2026-12-26-18-01-site-dev-staged.md",
                "2026-12-26-18-02-builder-staged.md",
            ],
            payload["staged_specs"],
        )
        self.assertEqual("", payload["dispatch_error"])

        after = {
            path.relative_to(self.builder): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.builder.rglob("*")
            if path.is_file()
        }
        self.assertEqual(before, after)

    def test_digest_surfaces_malformed_dispatch_ledger_without_crashing(self):
        (self.builder / ".git").mkdir()
        dispatch_ledger_path(self.builder).write_text("{invalid-json", encoding="utf-8")

        data = build_digest_data(self.builder)
        self.assertEqual([], data["active_assignments"])
        self.assertEqual([], data["publish_queue"])
        self.assertIn("not valid JSON", data["dispatch_error"])

        rendered = render_digest_markdown(data)
        self.assertIn("## Active Dispatch Board", rendered)
        self.assertIn("Dispatch ledger error:", rendered)

    def test_policy_docs_codify_chief_routing_recursive_roles_and_pipelining(self):
        agents_md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Default top-level delivery, multi-project, and multi-task requests to [chief-of-staff]", agents_md)
        self.assertIn("chief_of_staff_board.py", agents_md)
        self.assertIn(".git/builder-staging/", agents_md)
        self.assertIn("hub-publish.lock", agents_md)

        chief_skill = (ROOT / ".agents/skills/chief-of-staff/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/roles-and-parallelism.md", chief_skill)
        self.assertIn("chief_of_staff_board.py", chief_skill)
        self.assertIn("Project Manager", chief_skill)

        roles_doc = (ROOT / ".agents/skills/chief-of-staff/references/roles-and-parallelism.md").read_text(
            encoding="utf-8"
        )
        for required_clause in (
            "## Recursive Role Matrix",
            "## Host Nesting Depth-1 Fallback",
            "## Compact Return Schema",
            "## Intra-Project Manager Fan-Out Pattern",
            "## CI and Review Pipelining",
            "wait_for_github.py queue",
            ".git/builder-locks/hub-publish.lock",
        ):
            self.assertIn(required_clause, roles_doc)

        deliver_skill = (ROOT / ".agents/skills/deliver-change/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("new_spec.py --staged", deliver_skill)
        self.assertIn("new_spec.py --promote", deliver_skill)
        self.assertIn("compact review packet", deliver_skill)
        self.assertIn("wait_for_github.py queue", deliver_skill)

        coordination = (ROOT / ".agents/skills/deliver-change/references/coordination.md").read_text(encoding="utf-8")
        self.assertIn("## Intra-Project Fan-Out and Pipelining", coordination)
        self.assertIn("remove-worktree", coordination)

        publish_builder = (ROOT / ".agents/skills/publish-builder-changes/SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".git/builder-locks/hub-publish.lock", publish_builder)
        self.assertIn("new_spec.py --staged", publish_builder)

        publish_spoke = (ROOT / ".agents/skills/publish-spoke-changes/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("manage_spoke_repositories.py remove-worktree", publish_spoke)
        self.assertIn("wait_for_github.py queue", publish_spoke)


if __name__ == "__main__":
    unittest.main()
