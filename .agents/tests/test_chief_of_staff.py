import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".agents/lib"))

from chief_of_staff import build_digest_data, render_digest_markdown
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

        after = {
            path.relative_to(self.builder): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in self.builder.rglob("*")
            if path.is_file()
        }
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
